"""Film the last few metres of the B12 return in a single vertical shot.
Use the moving camera if it exists, or add one in memory. The hardware and optical
effects belong to scene 15. Camera controls change no source file on disk.
"""
from pathlib import Path
import sys,struct,argparse
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *
import studio
from bpy_extras.object_utils import world_to_camera_view

COUNT=240
LENS=59.
SCREEN_W=36.

def pose(frame):
    t=(frame-1)/(COUNT-1)
    q=t*.65+.35*t*t*(3-2*t)
    aim=P(0,13.35+1.12*q,96-20*q)
    azimuth=(89.72+4.61*q)*D
    elevation=(14.9-19.64*q)*D
    ray=radial(azimuth)*cos(elevation)+Z*sin(elevation)
    dist=114.+54.*q
    return aim+ray*dist,ray.to_track_quat('Z','Y')

MOVIE='Orbit   /   返场跟拍'
def camera(sc):
    stored=sc.objects.get(MOVIE)
    if stored is not None:
        assert stored.type=='CAMERA' and stored.get('F5 film')=='B12'
        assert stored.animation_data and stored.animation_data.action
        assert stored.data.sensor_fit=='HORIZONTAL' and abs(stored.data.lens-LENS)<.00001
        sc.camera=stored
        return stored
    data=bpy.data.cameras.new('B12 return   /   59 mm')
    cam=bpy.data.objects.new(MOVIE,data)
    cameras=next((c for c in sc.collection.children if c.name.startswith('03   /')),sc.collection)
    cameras.objects.link(cam)
    cam['F5 film']='B12'
    data.passepartout_alpha=1.
    data.lens=LENS
    data.clip_start=.2
    data.clip_end=44500.
    data.sensor_width=SCREEN_W
    data.sensor_fit='HORIZONTAL'
    cam.rotation_mode='QUATERNION'
    prev=None
    # Additional keys before and after the range ensure the shutter
    # interval includes continued camera motion at both ends.
    for f in range(0,COUNT+2):
        p,rotation=pose(f)
        if prev is not None and prev.dot(rotation)<0:rotation.negate()
        prev=rotation.copy()
        cam.location=p
        cam.rotation_quaternion=rotation
        cam.keyframe_insert(data_path='location',frame=f,group='Sweep')
        cam.keyframe_insert(data_path='rotation_quaternion',frame=f,group='Sweep')
    cam['about']='8 s / 30 fps | shot on scene 15 | 9:16'
    sc.camera=cam
    return cam

def configure(sc,args):
    r=sc.render
    r.fps=30;r.fps_base=1.
    r.resolution_x=args.width
    r.resolution_y=args.width*16//9
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.use_motion_blur=args.shutter>0.
    r.motion_blur_shutter=args.shutter
    r.use_persistent_data=not args.release
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.compression=16
    c=sc.cycles
    c.samples=args.samples
    c.use_animated_seed=False
    c.use_denoising=True
    c.denoising_use_gpu=not args.cpu and not args.host_denoise
    c.max_bounces=3
    c.diffuse_bounces=1
    c.glossy_bounces=2
    c.volume_bounces=0
    c.volume_step_rate=args.step
    c.volume_max_steps=args.volume_steps
    c.adaptive_threshold=args.noise
    c.adaptive_min_samples=min(c.samples,12)
    c.use_adaptive_sampling=args.noise>0 and args.samples>=8
    sc.frame_start=1
    sc.frame_end=COUNT

def service_proxy(sc):
    """Vertices of the parked upper disconnect, plus a cylindrical hull
    proxy at comparable heights. Only used for the framing test.
    """
    clouds=[]
    ids={'U%02d'%j for j in (*range(1,11),14,15)}
    for ob in sc.objects:
        if ob.type!='MESH' or ob.name[:3] not in ids:continue
        p=np.empty((len(ob.data.vertices),3),np.float32)
        ob.data.vertices.foreach_get('co',p.ravel())
        m=np.array(ob.matrix_world)
        clouds.append(p@m[:3,:3].T+m[:3,3])
    assert len(clouds)>=10
    disconnect=np.concatenate(clouds)
    angle=np.arange(720)*TAU/720
    r=4.66
    shell=np.concatenate([np.column_stack((r*np.cos(angle),r*np.sin(angle),np.full_like(angle,z)))
                          for z in (disconnect[:,2].min()-2.,disconnect[:,2].max()+2.)])
    return disconnect,shell

def check(sc,cam):
    # Framing is measured in the projected frame at the actual poses,
    # independently of the parameterized camera path.
    rig=next(o for o in sc.objects if o.name.startswith('B12   /   Approach'))
    bounds=np.empty((COUNT,4))
    sc.frame_set(1)
    bpy.context.view_layer.update()
    disconnect,shell=service_proxy(sc)
    separation=[]
    for i in range(COUNT):
        sc.frame_set(i+1)
        bpy.context.view_layer.update()
        loc=rig.matrix_world.translation.copy()
        pos,look=pose(i+1)
        assert (pos-cam.matrix_world.translation).length<.0002
        assert abs(look.dot(cam.matrix_world.to_quaternion()))>.99999
        corners=[loc+P(a,b,z) for a in (-8.4,8.4) for b in (-8.4,8.4) for z in (0,70.)]
        pins=[P(x,y,z) for x in (-EDGE,EDGE) for y in (TG-EDGE,TG+EDGE) for z in (ROOF,MAST)]
        projected=np.array([world_to_camera_view(sc,cam,p) for p in corners+pins])
        assert np.min(projected[:,2])>0
        left,bottom=np.min(projected[:,:2],axis=0)
        right,top=np.max(projected[:,:2],axis=0)
        bounds[i]=left,bottom,right,top
        m=np.array(cam.matrix_world.inverted())
        def screen_x(cloud):
            x=np.einsum('ij,j->i',cloud,m[0,:3])+m[0,3]
            z=np.einsum('ij,j->i',cloud,m[2,:3])+m[2,3]
            return .5-(x/z)*(LENS/SCREEN_W)
        separation.append(screen_x(disconnect).min()-screen_x(shell).max())
    print('Minimum projected disconnect gap at 1080 px width:',round(1080*min(separation),2),flush=True)
    assert min(separation)>.009
    mn=bounds[:,:2].min(axis=0)
    mx=bounds[:,2:].max(axis=0)
    print('Projected hull and mast extents:',mn.round(4),mx.round(4),flush=True)
    assert np.all(mn>.016) and np.all(mx<.984)
    print('Framing PASS at all 240 frames',flush=True)

def complete(path,w,h):
    if not path.is_file() or path.stat().st_size<64:return False
    with path.open('rb') as f:
        sig=f.read(24)
        if not sig.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError(path)
        if struct.unpack('>II',sig[16:24])!=(w,h):raise ValueError('Different frame size '+str(path))
        f.seek(-12,2)
        return f.read(12)==b'\0\0\0\0IEND\xaeB\x60\x82'

def main(args):
    if not bpy.app.background:raise RuntimeError('Use a dedicated Blender background session')
    sc=next(s for s in bpy.data.scenes if s.name[:2]=='15')
    bpy.context.window.scene=sc
    if not args.check:studio.device(args.cpu)
    configure(sc,args)
    cam=camera(sc)
    if args.check:
        check(sc,cam)
        return
    out=args.dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if args.save_as:
        dst=args.save_as.resolve()
        if dst.exists() or dst.suffix.lower()!='.blend':raise ValueError('Pick a new .blend path')
        sc.frame_set(80)
        sc.render.filepath='//ReturnFrames/'
        bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,copy=True,relative_remap=False)
        if args.camera_only:return
    for f in range(args.start,args.end+1):
        if args.frames and f not in args.frames:continue
        dest=out/('%05d.png'%f)
        if not args.force and complete(dest,sc.render.resolution_x,sc.render.resolution_y):continue
        sc.frame_set(f)
        bpy.context.view_layer.update()
        temp=out/('render%05d.png'%f)
        sc.render.filepath=str(temp)
        bpy.ops.render.render(write_still=True)
        assert complete(temp,sc.render.resolution_x,sc.render.resolution_y)
        temp.replace(dest)
        mark('FRAME %05d / %05d   B12 return'%(f,COUNT))
    mark('Vertical shot finished')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path)
    p.add_argument('--width',type=int,default=1080)
    p.add_argument('--samples',type=int,default=64)
    p.add_argument('--noise',type=float,default=.009)
    p.add_argument('--step',type=float,default=1.86)
    p.add_argument('--volume-steps',type=int,default=78)
    p.add_argument('--shutter',type=float,default=.29)
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--end',type=int,default=COUNT)
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--save-as',type=Path)
    for name in ('release','force','cpu','host-denoise','check','camera-only'):
        p.add_argument('--'+name,action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.width<144 or args.width%18:p.error('Choose an even width divisible by 9.')
    if not 1<=args.start<=args.end<=COUNT:p.error('Invalid frame range.')
    if not args.dir and not args.check:p.error('Supply --dir for frame renders.')
    if args.camera_only and not args.save_as:p.error('Supply --save-as for a camera copy.')
    main(args)
