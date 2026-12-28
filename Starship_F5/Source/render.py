"""Local Cycles render. No add-ons or internet connection are needed.
blender -b Starship_F5.blend -P Source/render.py -- 01 03 07 12 --scale .35
"""
from pathlib import Path
import sys,os,argparse
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
import studio,staging,showroom,thermal_sample,section
SHOTS=sorted(staging.SHOTS+showroom.SHOTS+thermal_sample.SHOTS+staging.DETAIL+section.SHOTS,
             key=lambda row:int(row[0][:2]))
from geometry import mark

def isolate(prefix):
    off=set()
    light=bpy.data.objects.get('G • skirt inspection')
    if light:light.hide_render=prefix not in [10,21]
    if prefix in [3,4,5,6,10,16,21,24,33,34,35,41,42]:off={'B12','HSR'}
    if prefix==48:off={'S30','B12'}
    if prefix in [8,11,12,13,14,15,17,18]:off={'S30'}
    if prefix in [11,12,13,14,15,17,18,22,23,43,44,45]:off={'S30','HSR'}
    for col in bpy.context.scene.collection.children:
        if col.name[:3] in ['S30','HSR','B12']:col.hide_render=col.name[:3] in off

def shots(args):
    if not bpy.app.background:raise RuntimeError('Use a background Blender session')
    main=bpy.context.scene
    scene=main
    if not bpy.data.objects.get('S30'):raise ValueError('Load the master .blend first')
    studio.device(args.cpu)
    folder=args.dir.resolve();folder.mkdir(exist_ok=True,parents=True)
    for scene in bpy.data.scenes:
        scene.cycles.device=main.cycles.device
        scene.cycles.adaptive_threshold=args.noise
        scene.cycles.use_denoising=not args.raw
        if hasattr(scene.cycles,'denoising_use_gpu'):
            scene.cycles.denoising_use_gpu=not args.cpu and not args.host_denoise
        scene.cycles.adaptive_min_samples=min(args.samples,12)
        scene.render.image_settings.color_depth='16' if args.depth16 else '8'
        scene.render.film_transparent=args.transparent
        if args.transparent:scene.render.image_settings.color_mode='RGBA'
    for idx in (args.shots or [1]):
        pair=25<=idx<=28 or idx in (46,47)
        sample=29<=idx<=32
        scene=bpy.data.scenes[showroom.SCENE] if pair else bpy.data.scenes[thermal_sample.SCENE] if sample else bpy.data.scenes[section.SCENE] if 37<=idx<=40 else main
        if scene!=bpy.context.scene:bpy.context.window.scene=scene
        props=SHOTS[idx-1]
        camera=bpy.data.objects.get(props[0])
        if args.refresh or camera is None:
            camera=studio.camera(scene.collection,*props)
        filepath=folder/(props[0]+args.suffix+'.png')
        if pair:showroom.isolate(scene,idx)
        elif sample:thermal_sample.isolate(scene,idx)
        else:isolate(idx)
        studio.render(scene,camera,str(filepath),args.scale,args.samples)
    mark('All views saved.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('shots',nargs='*',type=int,help='Camera numbers, default 01')
    parser.add_argument('--dir',type=Path,default=HERE.parent/'Views')
    parser.add_argument('--scale',type=float,default=1)
    parser.add_argument('--samples',type=int,default=64)
    parser.add_argument('--noise',type=float,default=.011)
    parser.add_argument('--raw',action='store_true')
    parser.add_argument('--transparent',action='store_true')
    parser.add_argument('--refresh',action='store_true')
    parser.add_argument('--cpu',action='store_true')
    parser.add_argument('--depth16',action='store_true')
    parser.add_argument('--host-denoise',action='store_true',help='Denoise on CPU when GPU memory is limited')
    parser.add_argument('--suffix',default='')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if any(i<1 or i>len(SHOTS) for i in args.shots):parser.error('Choose a number in the camera list.')
    shots(args)
