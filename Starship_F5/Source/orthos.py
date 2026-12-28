"""Render transparent orthographic views in a fresh background session.
Usage with the Blender file loaded: -P Source/orthos.py -- --dir work
"""
import sys,math,argparse
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
from geometry import mark,V
import render,studio,section,showroom,thermal_sample
from plate_plan import SPECS

def make(args):
    if not bpy.app.background:raise RuntimeError('Use a background session')
    main=bpy.context.scene
    if main.objects.get('S30') is None:raise ValueError('Open the main model first')
    studio.device(args.cpu)
    folder=args.dir.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    for code in args.views:
        i,f,z,a,e,r,w,px,py,k=SPECS[code]
        scene=main
        if i==37:scene=bpy.data.scenes[section.SCENE]
        if i==25:scene=bpy.data.scenes[showroom.SCENE]
        if i in (29,30):scene=bpy.data.scenes[thermal_sample.SCENE]
        bpy.context.window.scene=scene
        scene.cycles.device=main.cycles.device
        scene.cycles.use_denoising=True
        scene.cycles.adaptive_threshold=.007
        scene.cycles.adaptive_min_samples=min(args.samples,12)
        if hasattr(scene.cycles,'denoising_use_gpu'):
            scene.cycles.denoising_use_gpu=not args.cpu and not args.host_denoise
        scene.render.image_settings.color_mode='RGBA'
        scene.render.image_settings.color_depth='8'
        scene.render.film_transparent=True
        scene.render.use_persistent_data=False
        if scene==main:render.isolate(i)
        if i==25:showroom.isolate(scene,i)
        if i in (29,30):thermal_sample.isolate(scene,i)
        cam=studio.camera(scene.collection,code,(0,0,z),(a,e),w,px,py,r,0,f)
        if abs(e)==90:cam.rotation_euler=(math.pi if e<0 else 0,0,0)
        if i==30:
            # Face the underside square-on, following the actual centre tile.
            scene.frame_set(f)
            v=next(o for o in scene.objects if o.get('component')=='coupon')
            direction=v.matrix_world.to_quaternion() @ V((0,0,-1))
            cam.location=v.matrix_world.translation+direction*220
            cam.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
        target=folder/(code+'.png')
        mark(f'{code}   1/{k}   span {w} m')
        studio.render(scene,cam,str(target),args.scale,args.samples)
    mark('Orthographic plates finished.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--views',nargs='+',choices=list(SPECS),default=list(SPECS))
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--host-denoise',action='store_true')
    p.add_argument('--samples',type=int,default=112)
    p.add_argument('--scale',type=float,default=1)
    make(p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))

