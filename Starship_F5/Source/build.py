"""blender -b --factory-startup -P build.py -- [--web] [--out DIRECTORY]
Regenerates a fresh file. Only run as a background job in a NEW Blender session.
"""
from pathlib import Path
import sys,os,argparse,json,time
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
import geometry as g
from geometry import *
import finishes,ship,booster,interstage,staging,studio,raptors,showroom,thermal_sample,interior,section

def check(root,include_eval=False):
    bpy.context.view_layer.update()
    parts=[k for k in root.children_recursive if k.type=='MESH']
    all_objs=root.children_recursive
    graph=bpy.context.evaluated_depsgraph_get()
    info=dict(mesh_objects=len(parts),unique_meshes=len(set(o.data for o in parts)),
       materials=len({m for o in parts for m in o.data.materials}),
       vertices=0,faces=0,triangles=0,render_triangles=0,
       tps=sum(o.get('tile_count',0) for o in parts),
       vac=sum(o.get('bell')=='Vacuum' for o in all_objs),
       sea=sum(o.get('bell')=='Sea level' for o in all_objs),
       flaps=sum(o.get('component')=='flap' for o in all_objs),
       grid_fins=sum(o.get('component')=='grid' for o in all_objs))
    extrema=[]
    for ob in parts:
        m=ob.data
        assert len(m.vertices) and len(m.polygons),ob.name
        info['vertices']+=len(m.vertices);info['faces']+=len(m.polygons)
        info['triangles']+=len(m.loop_triangles)
        info['render_triangles']+=len(ob.evaluated_get(graph).data.loop_triangles) if include_eval else len(m.loop_triangles)
        xyz=np.empty((len(m.vertices),3),dtype=np.float32)
        m.vertices.foreach_get('co',xyz.ravel())
        transform=np.array(ob.matrix_world,dtype=np.float32)
        xyz=xyz@transform[:3,:3].T+transform[:3,3]
        assert np.all(np.isfinite(xyz)),ob.name
        extrema.extend([xyz.min(axis=0),xyz.max(axis=0)])
    box=np.array(extrema)
    info['min_m']=box.min(axis=0).round(5).astype(float).tolist()
    info['max_m']=box.max(axis=0).round(5).astype(float).tolist()
    info['extent_m']=[round(float(x),5) for x in (box.max(axis=0)-box.min(axis=0))]
    assert abs(info['extent_m'][2]-121)<.02,info
    assert [info[k] for k in ['sea','vac','flaps','grid_fins']]==[36,3,4,4],info
    print(json.dumps(info,indent=2),flush=True)
    return info

def build(out,web=False,static=False,work=False):
    out.mkdir(parents=True,exist_ok=True)
    if not bpy.app.background:
        raise RuntimeError('Run as a background process with --factory-startup to protect the current file')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'use_save_preview'):bpy.context.preferences.filepaths.use_save_preview=False
    sc=bpy.context.scene
    sc.name='05   •   Starship   /   S30 + B12'
    g.WEB=web
    finishes.make()
    studio.configure(sc)
    rig=collection('00  /  Flight 5    总装',color=5)
    parent=anchor('Starship  /  Flight 05',rig,size=2.3)
    parent['component']='assembly'
    controls=[]
    def stage(name,title,offset,color,role):
        c=collection(name+'  /  '+title,color=color)
        node=anchor(name,c,parent,loc=(0,0,offset),size=1.73)
        node['component']=role
        node['datum_m']=float(offset)
        return c,node
    scoll,s=stage('S30','Starship    星舰飞船',71.,4,'ship')
    hcoll,h=stage('HSR','Vented interstage    热分离环',69.,3,'ring')
    bcoll,b=stage('B12','Super Heavy    超级重型助推器',0,5,'booster')
    ship.build(scoll,s,controls)
    raptors.engines(collection('S6  /  Raptor    飞船动力舱',scoll,2),s,True)
    interstage.build(hcoll,h)
    booster.build(bcoll,b,controls)
    raptors.engines(collection('B7  /  Raptor    助推器动力舱',bcoll,2),b,False)
    interior.build(scoll,s,bcoll,b)
    for mesh in bpy.data.meshes:
        if mesh.validate(verbose=False):raise ValueError('Mesh required repair: '+mesh.name)
    meta=check(parent,not web)
    if web:
        import select_tile
        select_tile.attach(sc)
        if not static:staging.animate(sc,s,h,controls)
        fn=out/'Starship_F5.glb'
        gltfopts=dict(filepath=str(fn),export_format='GLB',export_extras=True,
            export_yup=True,export_apply=False,export_texcoords=False,export_cameras=False,
            export_lights=False,export_normals=True,export_attributes=True,export_materials='EXPORT',export_animations=not static,
            export_animation_mode='SCENE',export_anim_scene_split_object=False,export_frame_range=True,export_optimize_animation_size=True,
            export_skins=False,export_morph=False,export_shared_accessors=True,check_existing=False)
        bpy.ops.export_scene.gltf(**gltfopts)
        mark('GLB  '+str(fn))
        # This independent, metre-scale sample stays out of the vehicle GLB.
        preview=bpy.data.scenes.new(thermal_sample.SCENE)
        preview.render.fps=30;preview.frame_end=300
        thermal_sample.create(preview,web=True)
        bpy.context.window.scene=preview
        gltfopts['filepath']=str(out/'TPS_detail.glb')
        gltfopts['use_active_scene']=True
        gltfopts['export_animations']=not static
        bpy.ops.export_scene.gltf(**gltfopts)
        mark('GLB  '+gltfopts['filepath'])
        bpy.context.window.scene=sc
        if work:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Web-check.blend'),compress=True)
    else:
        studio.world(sc)
        helpers=collection('90  /  Studio    摄影棚',color=6)
        lights=collection('91  /  Lights    灯光',helpers)
        cams=collection('92  /  Cameras    相机',helpers)
        studio.lights(sc,lights)
        shots=staging.cameras(cams)
        if not static:staging.animate(sc,s,h,controls)
        staging.note(sc,meta['tps'])
        studio.setup_shot(sc,shots[0])
        staging.workspace(sc,shots[0])
        sc.render.filepath='//Views/Render.png'
        sc.cycles.device='GPU'
        showroom.showroom(sc)
        thermal_sample.sample(sc)
        section.section(sc)
        fn=out/'Starship_F5.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(fn),compress=True,relative_remap=False)
        mark('BLEND  '+str(fn))
    (out/('WebStats.json' if web else 'ModelStats.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return meta

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--web',action='store_true',help='build the lighter GLB instead')
    args.add_argument('--out',type=Path,default=HERE.parent)
    args.add_argument('--work',action='store_true',help='also save a temporary Blender copy of the GLB scene')
    opt=args.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(opt.out.resolve(),opt.web,work=opt.work)
