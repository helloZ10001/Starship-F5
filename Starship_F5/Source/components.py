"""Export individual, static, detailed GLBs without touching the original .blend.
Use Blender in the background with the master file loaded first.
"""
import sys,argparse,json,struct
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
from geometry import mark
import section,showroom,sharing

PARTS={'S30':'S30_Ship','B12':'B12_SuperHeavy','HSR':'HSR_Interstage',
       'ENG':'Raptor_pair','CUT':'Longitudinal_section'}

def pbr():
    # Only the temporary background session changes. Cycles procedural networks
    # are represented by their base colour, metalness and roughness for glTF.
    for m in bpy.data.materials:
        if m.users<1:continue
        color,metal,rough=m.diffuse_color[:],m.metallic,m.roughness
        m.use_nodes=True
        t=m.node_tree
        t.nodes.clear()
        bs=t.nodes.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Base Color'].default_value=color
        bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=rough
        out=t.nodes.new('ShaderNodeOutputMaterial')
        t.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
        m.use_backface_culling=False

def export_part(main,part,dest):
    scene=main if part in ('S30','B12','HSR') else bpy.data.scenes[showroom.SCENE if part=='ENG' else section.SCENE]
    bpy.context.window.scene=scene
    scene.frame_set(1)
    roots=[main.objects.get(part)] if scene==main else [ob for ob in scene.objects if ob.type=='EMPTY' and not ob.parent]
    if not roots or not all(roots):raise RuntimeError('Could not find '+part)
    for obj in scene.objects:obj.select_set(False)
    if scene==main:
        # Use the original separation plane as local datum. In the original
        # stack the offsets are 71 m for S30, 69 m for HSR, 0 m for B12.
        stage=roots[0]
        stage.animation_data_clear();stage.parent=None
        stage.location=(0,0,0)
    chosen=set()
    if scene==main:
        for parent in roots:chosen.update([parent,*parent.children_recursive])
    else:chosen.update(ob for ob in scene.objects if ob.type=='MESH' or (ob.type=='EMPTY' and ob.children))
    for obj in chosen:
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.update()
    count=sum(1 for ob in chosen if ob.type=='MESH')
    if count<1:raise ValueError(part)
    name=PARTS[part]+'.glb'
    filename=dest/name
    mark('Component '+name+' • meshes '+str(count))
    opts=dict(filepath=str(filename),export_format='GLB',export_extras=True,
            export_yup=True,export_apply=True,export_texcoords=False,export_cameras=False,
            export_lights=False,export_normals=True,export_materials='EXPORT',export_animations=False,
            use_active_scene=True,use_selection=True,export_skins=False,export_morph=False,
            export_shared_accessors=True,check_existing=False)
    if 'FINISHED' not in bpy.ops.export_scene.gltf(**opts):raise RuntimeError('Export failed '+name)
    sharing.repack(filename)
    with filename.open('rb') as fp:
        head=fp.read(20)
        assert head[:4]==b'glTF' and struct.unpack_from('<I',head,8)[0]==filename.stat().st_size
        header=json.loads(fp.read(struct.unpack_from('<I',head,12)[0]))
    assert not header.get('animations') and not header.get('cameras')
    emitted=[ob for ob in header['nodes'] if 'mesh' in ob]
    assert len(emitted)==count,(part,count,len(emitted))
    assert len(header['materials'])>=2
    indices=[sum(header['accessors'][p['indices']]['count'] for p in mesh['primitives']) for mesh in header['meshes']]
    n=sum(indices[o['mesh']] for o in emitted)//3
    mark(f'Checked {name} | {len(emitted)} mesh nodes | {n:,} triangles | {filename.stat().st_size:,} bytes')

def main(args):
    if not bpy.app.background:raise RuntimeError('Use a background process')
    main=bpy.context.scene
    if not main.objects.get('S30'):raise RuntimeError('Start with the master .blend open in scene 05')
    args.dir.mkdir(exist_ok=True,parents=True)
    pbr()
    for part in args.parts:export_part(main,part,args.dir)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,default=HERE.parent/'Components')
    p.add_argument('--parts',type=str,nargs='+',choices=list(PARTS),default=['ENG','HSR','CUT','B12','S30'])
    main(p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))

