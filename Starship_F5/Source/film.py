"""Moving camera study of the Flight 5 model. Render only in background mode.
Each frame is a fresh Cycles render of the actual 3D scene, including subframe
animation, under the same studio lighting as the stills. See also encode.py.
"""
import sys, argparse, math
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
import studio,showroom,thermal_sample,section
from geometry import Z, D, V, Matrix, sin, cos, radial, mark, lerp
from render import isolate
from film_plan import PLAN, FPS, NFRAMES

def position(cam,pose):
    x,y,z,a,e,w,r,d=pose
    ray=radial(a*D)*cos(e*D)+Z*sin(e*D)
    cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=(ray.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(r*D,3,'Z')).to_quaternion()
    cam.location=V((x,y,z))+ray*(d or 220)
    if d:
        cam.data.type='PERSP';cam.data.lens=36*d/w
    else:
        cam.data.type='ORTHO';cam.data.ortho_scale=w

def ease(t,k):
    return lerp(t,t*t*(3-2*t),k)

def frames(which=None,proof=0):
    offset=1
    for cut,(title,length,mask,f0,f1,p,q,easing) in enumerate(PLAN,1):
        n=round(length*FPS)
        if not which or cut in which:
            if proof==1:cells=[n//2]
            elif proof:cells=[round((n-1)*i/(proof-1)) for i in range(proof)]
            else:cells=range(n)
            for k in cells:
                u=k/(n-1)
                t=ease(u,easing)
                pose=tuple(lerp(a,b,t) for a,b in zip(p,q))
                yield (offset+k,cut,title,mask,lerp(f0,f1,u),pose)
        offset+=n

def follow(sc,main,f,mask,pose):
    whole=math.floor(f)
    sc.frame_set(whole,subframe=f-whole)
    if mask==9:
        # The ship accelerates before the ring starts to move. Keep the
        # lower edge of the ship and the crown of the booster in the shot.
        dz=main.objects['S30'].matrix_world.translation.z-71
        pose=(0,0,69.94+dz*.51,pose[3],pose[4],25.1+dz*1.107,pose[6],41+dz*1.31)
    if mask==30:
        tile=next(o for o in sc.objects if o.get('component')=='coupon')
        target=tile.matrix_world @ V((0,0,.022))
        pose=tuple(target)+pose[3:]
    return pose

def prepare_camera(sc,main,cam,f,mask,pose,cut,index,shutter):
    """Sample a real 3D shutter, never blending frames across a cut.
    The camera path has its own time base. The vehicle and its controls use
    their native Blender frame numbers, and may be static for a moving shot.
    """
    sc.render.use_motion_blur=shutter>0
    if shutter<=0:
        position(cam,follow(sc,main,f,mask,pose))
        return
    title,length,_,f0,f1,start,end,weight=PLAN[cut-1]
    n=round(length*FPS)
    local=index-1-sum(round(row[1]*FPS) for row in PLAN[:cut-1])
    dt=(f1-f0)/(n-1) if f0!=f1 else 1.
    sc.render.motion_blur_shutter=abs(dt)*shutter
    # Re-use the temporary camera, discarding only its own previous actions.
    for ob in [cam,cam.data]:
        if ob.animation_data:
            old=ob.animation_data.action
            ob.animation_data_clear()
            if old and old.users==0:bpy.data.actions.remove(old)
    key=None
    for step in (-shutter*.5,shutter*.5,0.):
        t=ease((local+step)/(n-1),weight)
        sample=f+dt*step
        at=tuple(lerp(a,b,t) for a,b in zip(start,end))
        position(cam,follow(sc,main,sample,mask,at))
        q=cam.rotation_quaternion.copy()
        if key and q.dot(key)<0:
            q.negate();cam.rotation_quaternion=q
        key=q
        for path in ('location','rotation_quaternion'):
            cam.keyframe_insert(data_path=path,frame=sample)
        cam.data.keyframe_insert(data_path='lens' if at[-1] else 'ortho_scale',frame=sample)
    sc.frame_set(math.floor(f),subframe=f-math.floor(f))

def shoot(args):
    if not bpy.app.background:raise RuntimeError("Use Blender in background mode.")
    main=bpy.context.scene
    if not main.objects.get("S30"):raise RuntimeError("Open the saved master in the main scene first.")
    b=bpy.data.scenes
    scenes=[main,b[showroom.SCENE],b[thermal_sample.SCENE],b[section.SCENE]]
    cams={}
    studio.device(args.cpu)
    for sc in scenes:
        camdata=bpy.data.cameras.new('Motion study')
        camdata.clip_start=.01;camdata.clip_end=2000
        camdata.sensor_width=36.;camdata.sensor_fit='HORIZONTAL'
        cams[sc]=bpy.data.objects.new('Motion study',camdata)
        sc.collection.objects.link(cams[sc])
        sc.camera=cams[sc]
        sc.cycles.device=main.cycles.device
        sc.cycles.samples=args.samples;sc.cycles.adaptive_threshold=args.noise
        sc.cycles.use_denoising=True
        sc.cycles.adaptive_min_samples=min(args.samples,6)
        if hasattr(sc.cycles,'denoising_use_gpu'):
            sc.cycles.denoising_use_gpu=not args.cpu
        if sc==main:
            mark('Denoising '+sc.cycles.denoiser+'   GPU '+str(getattr(sc.cycles,'denoising_use_gpu',False)))
        if hasattr(sc.cycles,'use_animated_seed'):sc.cycles.use_animated_seed=False
        sc.render.use_persistent_data=not args.release
        sc.render.resolution_x=args.width;sc.render.resolution_y=round(args.width*9/16)
        sc.render.image_settings.compression=12
        sc.render.resolution_percentage=100;sc.render.fps=FPS
        sc.render.image_settings.file_format='PNG'
        sc.render.image_settings.color_depth='8'
        sc.render.image_settings.color_mode='RGB'
    out=args.dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    last=None
    for index,cut,title,mask,f,pose in frames(args.cuts,args.proof):
        if index<args.start or index>args.end or (args.frames and index not in args.frames):continue
        dest=out/('%05d.png'%index)
        if not args.force and dest.exists():
            with dest.open('rb') as fh:
                fh.seek(16)
                if int.from_bytes(fh.read(4),'big')!=args.width:
                    raise RuntimeError('Other resolution at '+str(dest))
                fh.seek(-8,2)
                if fh.read(4)==b'IEND':continue
        if cut!=last:
            mark(f'CUT {cut:02d}   {title}')
            stage=1 if 25<=mask<=28 or mask in (46,47) else 2 if 29<=mask<=32 else 3 if 37<=mask<=40 else 0
            sc=scenes[stage]
            if bpy.context.scene!=sc:
                bpy.context.scene.render.use_persistent_data=False
                bpy.context.window.scene=sc
            # Reusing the device context on the isolated ring and turning
            # coupon can retain an incorrect reflection state. Build these
            # two cut contexts from the scene for every frame.
            sc.render.use_persistent_data=not args.release and mask not in (30,48)
            if not stage:isolate(mask)
            elif stage==1:showroom.isolate(sc,mask)
            elif stage==2:thermal_sample.isolate(sc,mask)
            last=cut
        prepare_camera(sc,main,cams[sc],f,mask,pose,cut,index,args.shutter)
        sc.camera=cams[sc]
        bpy.context.view_layer.update()
        sc.render.filepath=str(out/('render%05d.png'%index))
        bpy.ops.render.render(write_still=True)
        Path(sc.render.filepath).replace(dest)
        mark('FRAME %05d / %05d   cut %02d   scene frame %.3f'%(index,NFRAMES,cut,f))
    mark('Sequence finished.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=56)
    p.add_argument('--noise',type=float,default=.009)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--shutter',type=float,default=0.,help='Exposure as a fraction of one output frame')
    p.add_argument('--force',action='store_true',help='Render over existing frames')
    p.add_argument('--release',action='store_true',help='Disable persistent data')
    p.add_argument('--cuts',nargs='+',type=int,help='Render only these shots, numbered from 1')
    p.add_argument('--frames',nargs='+',type=int,help='Render only these output frames')
    p.add_argument('--proof',type=int,default=0,help='Render this many evenly spaced frames per shot')
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--end',type=int,default=NFRAMES)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.width%32 or args.width<128:p.error('Choose a width divisible by 32.')
    shoot(args)
