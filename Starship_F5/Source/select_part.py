"""Look up a P number or Blender object in the main Flight 5 scene.
Interactive: open this file as text, press Alt+P. For the rest of the session
you can also search for "F5" via F3. No handler, file write or auto registration.
Batch: blender -b Starship_F5.blend -P select_part.py -- Parts_index.csv
"""
from pathlib import Path
import csv, re, sys
import bpy

def index_file():
    if not bpy.data.filepath:
        raise ValueError('请先打开星舰主工程')
    return Path(bpy.data.filepath).parent/'Parts_index.csv'

def records(path):
    with Path(path).open('r',encoding='utf-8-sig',newline='') as f:
        it=csv.reader(f)
        header=next(it,None)
        if not header or len(header)<14 or header[4]!='Blender 对象名称':
            raise ValueError('部件表与工程版本不一致')
        data=list(it)
    if not data or any(len(r)!=len(header) or not re.fullmatch('P[0-9]{3,}',r[0]) for r in data):
        raise ValueError('部件表格式错误')
    return data

def lookup(scene,query,path=None):
    if not scene.name.startswith('05'):
        raise ValueError('请先切换到 05 星舰总装场景')
    query=query.strip()
    m=re.fullmatch(r'(?i)P?[\s\-]?([0-9]{1,6})',query)
    if m:query='P%03d'%int(m[1])
    row=next((r for r in records(path or index_file()) if query in (r[0],r[4])),None)
    if not row:raise ValueError('找不到编号或对象名，请核对 Parts_index.csv')
    ob=scene.objects.get(row[4])
    if ob is None or ob.type!='MESH':
        raise ValueError('场景中的对象已更名或移除')
    return ob,row

def focus(context,ob):
    if not ob.visible_get() or ob.hide_select:
        raise ValueError('请先退出局部视图或解除目标部件的隐藏与选择限制')
    for obj in list(context.selected_objects):obj.select_set(False)
    ob.select_set(True)
    context.view_layer.objects.active=ob
    if bpy.app.background or not context.screen:return
    areas=[a for a in context.screen.areas if a.type=='VIEW_3D']
    if not areas:return
    area=context.area if context.area in areas else max(areas,key=lambda a:a.width*a.height)
    region=next((r for r in area.regions if r.type=='WINDOW'),None)
    if not region:return
    with context.temp_override(area=area,region=region):
        space=area.spaces.active
        space.overlay.show_overlays=True
        space.region_3d.view_perspective='ORTHO'
        if bpy.ops.view3d.view_selected.poll():bpy.ops.view3d.view_selected(use_all_regions=False)

class OBJECT_OT_starship_f5_part(bpy.types.Operator):
    bl_idname='object.starship_f5_part'
    bl_label='F5  /  星舰高清部件定位'
    bl_description='通过高清分件目录中的 P 编号选中 Blender 场景里的对应网格对象'
    bl_options={'REGISTER','UNDO'}
    query:bpy.props.StringProperty(name='编号或完整对象名',default='P273')
    def invoke(self,context,event):
        return context.window_manager.invoke_props_dialog(self,width=395)
    def execute(self,context):
        if context.mode!='OBJECT':
            self.report({'WARNING'},'请先切换至物体模式')
            return {'CANCELLED'}
        try:
            ob,row=lookup(context.scene,self.query)
            focus(context,ob)
            self.report({'INFO'},'   /   '.join(row[:4]))
        except (OSError,ValueError,RuntimeError) as exc:
            self.report({'WARNING'},str(exc));return {'CANCELLED'}
        return {'FINISHED'}

def register():
    cls=OBJECT_OT_starship_f5_part
    old=getattr(bpy.types,cls.__name__,None)
    if old and getattr(old,'bl_idname','')==cls.bl_idname:bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)

def audit(file):
    """Compare the web catalogue with the evaluated Blender meshes, in metres."""
    import numpy as np
    ctx=bpy.context
    assert ctx.scene.name.startswith('05')
    ctx.scene.frame_set(1)
    ctx.view_layer.update()
    graph=ctx.evaluated_depsgraph_get()
    data=records(file)
    assert {r[4] for r in data}=={o.name for o in ctx.scene.objects if o.type=='MESH'}
    assert len(data)==len(set(r[4] for r in data))
    assert all(r[0]=='P%03d'%i for i,r in enumerate(data,1))
    total=0;largest=0
    for r in data:
        ob=ctx.scene.objects[r[4]]
        assert ob.parent.name==r[5],(r[4],ob.parent.name,r[5])
        ev=ob.evaluated_get(graph)
        count=len(ev.data.loop_triangles)
        assert int(r[6])==count,(r[4],r[6],count)
        total+=count
        verts=np.empty((len(ev.data.vertices),3),dtype=np.float32)
        ev.data.vertices.foreach_get('co',verts.ravel())
        mw=np.array(ev.matrix_world,dtype=np.float64)
        world=verts@mw[:3,:3].T+mw[:3,3]
        bounds=np.hstack([world.min(axis=0),world.max(axis=0)])
        diff=abs(np.array(r[7:13],dtype=np.float64)-bounds).max()
        assert diff<.00003,(r[4],diff,r[7:13],bounds.tolist())
        largest=max(largest,diff)
    register()
    for identifier in ('1','p-273','P651',data[-2][4]):
        ob,row=lookup(ctx.scene,identifier,file)
        focus(ctx,ob)
        assert ctx.view_layer.objects.active==ob and ob.select_get()
        print('Selected',row[:5])
    register()
    print('PASS | %d Blender objects | %d triangles | largest AABB delta: %.9f m'%(len(data),total,largest))

if __name__=='__main__':
    if bpy.app.background:
        audit(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else index_file())
    else:
        register()
        bpy.ops.object.starship_f5_part('INVOKE_DEFAULT')

