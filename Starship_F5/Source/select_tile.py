"""Optional, local tile locator for the original 05 scene. Run once in
Blender's Text Editor to show the number dialog, then use F3 > TPS.
IDs describe this model only. Topology edits to TPS objects can change them.
The same module exports _TPS_ID vertex attributes to the portable GLB.
"""
import sys,csv
from pathlib import Path
import bpy,bmesh
import numpy as np
from mathutils import Vector

def groups(sc):
    order={'Body':0,'Nose':1,'Flaps':2}
    tiles=[o for o in sc.objects if o.type=='MESH' and o.get('tile_count',0)>0]
    tiles.sort(key=lambda o:(order[o['zone']],o.name))
    current=1
    for ob in tiles:
        last=current+int(ob['tile_count'])-1
        yield ob,current,last
        current=last+1

def numbers(ob,first):
    """Connected components ordered by their first vertex. The model joins
    pieces only at object level, without welding adjacent ceramic islands.
    """
    data=ob.data
    edges=np.empty((len(data.edges),2),np.int32)
    data.edges.foreach_get('vertices',edges.ravel())
    n=len(data.vertices)
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for i,j in edges.tolist():
        u,v=root(i),root(j)
        if u!=v:parent[v]=u
    parts={}
    labels=np.asarray([parts.setdefault(root(i),len(parts)+first) for i in range(n)],dtype=np.int32)
    if len(parts)!=ob['tile_count']:raise ValueError('TPS topology changed: '+ob.name)
    return labels

def attach(sc):
    for ob,start,stop in groups(sc):
        data=ob.data
        ids=numbers(ob,start).astype(np.float32)
        a=data.attributes.new('_tps_id',type='FLOAT',domain='POINT')
        a.data.foreach_set('value',ids)
        data.update()

def save_csv(sc,path):
    assert sc.frame_current==1
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(('模型编号','分区','Blender 对象','对象内编号','X (m)','Y (m)','Z (m)','顶点数'))
        for ob,start,stop in groups(sc):
            ids=numbers(ob,start)
            xyz=np.empty((len(ids),3),np.float32)
            ob.data.vertices.foreach_get('co',xyz.ravel())
            mat=np.asarray(ob.matrix_world,dtype=np.float64)
            pos=xyz@mat[:3,:3].T+mat[:3,3]
            lo=np.full((stop-start+1,3),np.inf)
            hi=np.full_like(lo,-np.inf)
            np.minimum.at(lo,ids-start,pos);np.maximum.at(hi,ids-start,pos)
            counts=np.bincount(ids-start)
            zone={'Body':'筒段','Nose':'鼻锥','Flaps':'翼面与翼根'}[ob['zone']]
            for i,p in enumerate((lo+hi)*.5):
                out.writerow((start+i,zone,ob.name,i+1,*[f'{x:.5f}' for x in p],int(counts[i])))
    print('Saved',stop,'model tile numbers to',path,flush=True)

def find(sc,identifier):
    for ob,start,stop in groups(sc):
        if start<=identifier<=stop:return ob,numbers(ob,start)==identifier
    raise ValueError('请在 05 总装场景输入原始模型的防热瓦编号。')

def focus(context,ob,mask):
    if ob.name not in context.view_layer.objects or not ob.visible_get():
        raise ValueError('请先恢复目标分区的可见性。')
    if context.mode!='OBJECT':raise ValueError('请在物体模式下使用。')
    for old in context.selected_objects:old.select_set(False)
    ob.select_set(True);context.view_layer.objects.active=ob
    bpy.ops.object.mode_set(mode='EDIT')
    mesh=bmesh.from_edit_mesh(ob.data)
    mesh.verts.ensure_lookup_table()
    mesh.select_mode={'VERT'}
    context.tool_settings.mesh_select_mode=(True,False,False)
    for face in mesh.faces:face.select_set(False)
    for edge in mesh.edges:edge.select_set(False)
    for v in mesh.verts:v.select=False
    for i in np.flatnonzero(mask):
        v=mesh.verts[int(i)];v.hide_set(False);v.select_set(True)
    mesh.select_flush_mode()
    chosen=[f for f in mesh.faces if f.select]
    assert chosen and sum(1 for v in mesh.verts if v.select)==int(mask.sum())
    # The material IDs identify the outward coating. Use its area-weighted
    # normal to look squarely at the selected tile even when the flaps move.
    top=[f for f in chosen if ob.data.materials[f.material_index].name[:2] in ('21','23','47')]
    normal=sum((f.normal*f.calc_area() for f in top),Vector((0,0,0)))
    if normal.length<1e-7:normal=max(chosen,key=lambda f:f.calc_area()).normal.copy()
    normal=(ob.matrix_world.to_3x3().inverted().transposed()@normal).normalized()
    if 'Nose cap' in ob.name:normal=Vector((0,0,1))
    bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    if not context.screen or bpy.app.background:return
    areas=[a for a in context.screen.areas if a.type=='VIEW_3D']
    if not areas:return
    area=max(areas,key=lambda a:a.width*a.height)
    region=next(r for r in area.regions if r.type=='WINDOW')
    with context.temp_override(area=area,region=region):
        space=area.spaces.active
        space.overlay.show_overlays=True
        region3d=space.region_3d
        region3d.view_perspective='ORTHO'
        region3d.view_rotation=normal.to_track_quat('Z','Y')
        bpy.ops.view3d.view_selected(use_all_regions=False)

class OBJECT_OT_s30_locate_tps(bpy.types.Operator):
    bl_idname='object.s30_locate_tps'
    bl_label='TPS  /  定位星舰防热瓦'
    bl_description='按此模型的编号在 05 场景选择一整片防热瓦'
    bl_options={'REGISTER','UNDO'}
    identifier:bpy.props.IntProperty(name='模型编号',default=1,min=1,max=18350)
    def invoke(self,context,event):
        return context.window_manager.invoke_props_dialog(self,width=330)
    def execute(self,context):
        if context.mode not in ('OBJECT','EDIT_MESH'):
            self.report({'WARNING'},'请回到物体模式')
            return {'CANCELLED'}
        try:
            if context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
            ob,mask=find(context.scene,self.identifier)
            focus(context,ob,mask)
            self.report({'INFO'},'TPS %05d   '%self.identifier+ob.name)
        except ValueError as ex:
            self.report({'WARNING'},str(ex));return {'CANCELLED'}
        return {'FINISHED'}

def register():
    cls=OBJECT_OT_s30_locate_tps
    old=getattr(bpy.types,cls.__name__,None)
    if old and getattr(old,'bl_idname','')==cls.bl_idname:bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)

if __name__=='__main__':
    if bpy.app.background:
        if '--' not in sys.argv:raise ValueError('Give the path of a CSV file after --')
        s=bpy.context.scene
        if not s.name.startswith('05'):raise ValueError('Open scene 05')
        s.frame_set(1)
        save_csv(s,sys.argv[sys.argv.index('--')+1])
    else:
        register()
        bpy.ops.object.s30_locate_tps('INVOKE_DEFAULT')

