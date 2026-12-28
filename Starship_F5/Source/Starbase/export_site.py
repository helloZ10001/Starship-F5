"""Two compact, animated exports for use outside Blender and in site.html."""
from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *


import argparse
from build_site import build
import select_tile

def slab(sc):
    c=next(t for t in sc.collection.children if t.name.startswith('02   /'))
    table=next(t for t in c.objects if t.name.startswith('GSE'))
    b=Mesh('concrete')
    def bounds(w,d,r,z):
        return [P(x,y+14.,z) for x,y in [(-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r),(w-r,d),
                                         (-w+r,d),(-w,d-r),(-w,-d+r)]]
    b.loft([bounds(24.16,36.16,7.86,-1.218),bounds(24.16,36.16,7.86,-1.021),
        bounds(24.,36.,7.766,-.952),bounds(24.,36.,7.766,-.625)],'pan')
    b.loft([bounds(24.,36.,7.766,-.625),bounds(24.,36.,7.766,-.533)],'railYellow')
    b.loft([bounds(24.,36.,7.766,-.534),bounds(24.,36.,7.766,-.227),
         bounds(23.917,35.917,7.771,-.166)],'armTop')
    b.loft([bounds(23.83,35.83,7.79,-.18),bounds(23.81,35.81,7.791,.022)],'concrete')
    for k in (-1,1):
        b.box((k*21.728,12.,.027),(.109,42.361,.019),'post')
        for y in (-11.093,36.237):
            b.box((k*21.728,y,.033),(.503,3.372,.024),'wash')
            for j in range(10):b.box((k*21.728,y+.343*j-1.536,.056),(.479,.053,.033),'rail')
    b.finish('P00   Display base',c,table)

def simplify():
    # Preserve PBR constants for the standard glTF profile.
    for i,(key,m) in enumerate(M.items()):
        if not m.name.startswith('GSE'):continue
        m.name='%03d  /  '%(100+i)+m.name
        t=m.node_tree
        for n in list(t.nodes):
            if n.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED'):t.nodes.remove(n)
        b=t.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value=m.diffuse_color
        b.inputs['Metallic'].default_value=m.metallic
        b.inputs['Roughness'].default_value=m.roughness
        b.inputs['Emission Strength'].default_value=min(1.,b.inputs['Emission Strength'].default_value)

def export(sc,out,name):
    bpy.context.window.scene=sc
    sc.frame_set(1 if name=='Launch' else 159)
    bpy.context.view_layer.update()
    filepath=out/(name+'.glb')
    mark('Start   '+name)
    opts=dict(filepath=str(filepath.resolve()),export_format='GLB',export_extras=True,
                export_yup=True,export_apply=False,export_texcoords=False,export_cameras=False,
                export_lights=False,export_normals=True,export_attributes=True,export_materials='EXPORT',
                use_active_scene=True,export_animations=True,export_animation_mode='SCENE',
                export_anim_scene_split_object=False,export_frame_range=True,export_optimize_animation_size=True,
                export_optimize_animation_keep_anim_object=False,export_force_sampling=True,
                export_frame_step=1,export_anim_slide_to_zero=True,export_current_frame=True,
                export_skins=False,export_morph=False,export_shared_accessors=True,check_existing=False)
    bpy.ops.export_scene.gltf(**opts)
    mark('Exported   '+str(filepath))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=TOP/'Starbase')
    p.add_argument('--one',choices=['Launch','Recovery'])
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    args.out.mkdir(parents=True,exist_ok=True)
    sc,rec,h=build(None,True,True,True)
    slab(sc);simplify()
    select_tile.attach(sc)
    for s,name in ((sc,'Launch'),(rec,'Recovery')):
        if args.one is None or name==args.one:export(s,args.out,name)
