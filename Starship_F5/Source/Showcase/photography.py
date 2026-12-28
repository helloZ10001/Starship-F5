"""Shoot original moving-camera material in the existing Blender scenes.
Only the private copy of the camera in this Blender process is animated.
The project stays untouched. See the adjacent shot list for the edit.
"""
from pathlib import Path
import argparse,bpy,sys,json,struct,math
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(src),str(src/'Starbase')]
from geometry import V,D,Z,radial,mark
from mathutils import Quaternion
from bpy_extras.object_utils import world_to_camera_view
import studio
def ease(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t

# Scene number, count, first frame, width/height.
PLAN={'K01':(9,150,167,16/9),'T01':(14,150,1,16/9),'T02':(15,75,30,16/9),
      'T03':(13,240,1,39/32),'T04':(13,120,121,16/9)}
for j in range(12):PLAN['H%02d'%(j+1)]=(16+j//4,75,1+75*(j%4),16/9)

def photograph(sc,code,count,start,ratio):
    if code.startswith('H'):
        sc.frame_set(start)
        assert sc.camera.name.startswith(code)
        return sc.camera,{}
    if code=='K01':
        # The shifting lens frees space for the dimensions beside the model.
        sc.frame_set(start)
        ob=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith('0   /   Animation'))
        ob.data.shift_x=-.122*ratio
        sc.camera=ob
        return ob,{}
    import yard
    data=bpy.data.cameras.new(code+'   /   Lens')
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36.
    data.clip_start=.05
    data.clip_end=44500.
    cam=bpy.data.objects.new(code+'   /   Tracking',data)
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.rotation_mode='QUATERNION'
    if code in ('T02','T03'):
        rig=next(o for o in sc.objects if o.name.startswith('B12   /   Approach'))
        hoist=next(o for o in sc.objects if o.name.startswith('C   /   Traveling carriage'))
    if code=='T03':
        arm=next(o for o in sc.objects if o.name.startswith('Arm R   /   Yaw'))
    last=None
    tracks={}
    for f in range(start-1,start+count+1):
        t=(f-start)/(count-1.)
        sc.frame_set(f)
        bpy.context.view_layer.update()
        u=mix(t,ease(t),.46)
        dx=0.
        if code=='T01':
            # Full stack at the blue hour. Unplug while the camera rises.
            a=-40.-28.*u
            b=-12.3+17.5*u
            w=302.-39.*u
            dist=312.-59.*u
            roll=0.
            aim=V((0,12.33,71.4+5.*u))
            dx=-.11+.031*u
        if code=='T02':
            # Follow three illuminated bells on the descending booster.
            a=128.-27.*u
            b=-51.+8.*u
            w=20.6+4.1*u
            dist=34.17+4.6*u
            aim=rig.matrix_world.translation.copy()
            aim.z-=.98
            roll=24.-15.*u
        if code=='T03':
            # Second camera is frame-synchronous with orbit.py. Begin high
            # enough to see both arms. End on the moving starboard shoe.
            rail=hoist.matrix_world.translation.z
            shoe=rig.matrix_world.translation.z+yard.CONTACT
            gap=shoe-rail
            g=ease((f-8.)/99.)
            b=mix(25.,1.4,ease((f-17.)/93.))+4.*ease((f-153.)/87.)
            a=56.+8.7*u+3.9*g
            # Aim with the arm first, then close the distance more slowly.
            # Keep both faces in frame even at the end of the yaw travel.
            zoom=ease((f-9.)/115.)
            w=27.1*(1-zoom)+2.73+.27*ease((f-146.)/97.)
            dist=32.5*(1-zoom)+5.23+.43*ease((f-146.)/97.)
            roll=-3.4*(1.-g)
            aim=V((mix(1.8,4.869,g),mix(2.5,-.03,g),rail+.354+gap*mix(.295,.423,g)))
            tracks[f]={'gap':round(max(0.,gap),6),'rail':round(rail,6)}
        if code=='T04':
            # R02 at sunrise, with both the lifting rails and their reflection.
            a=86.9+9.06*u
            b=2.3-4.1*u
            dist=315.+56.*u
            w=278.+49.*u
            roll=0.
            aim=V((0,11.92,77.91-10.*u))
        ray=radial(a*D)*math.cos(b*D)+Z*math.sin(b*D)
        q=ray.to_track_quat('Z','Y')@Quaternion(Z,roll*D)
        if last:q.make_compatible(last)
        last=q.copy()
        cam.rotation_quaternion=q
        cam.location=aim+q@V((dx*w,0,dist))
        data.lens=36*dist/w
        for k in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=k,frame=f)
        data.keyframe_insert(data_path='lens',frame=f)
        if code=='T03':
            bpy.context.view_layer.update()
            def project(v):
                pixel=world_to_camera_view(sc,cam,v)
                assert pixel.z>0
                return [round(pixel.x,7),round(1.-pixel.y,7)]
            # Contact face follows the yaw swivel until it is under the shoe.
            pad=arm.matrix_world@V((yard.XEYE-yard.HX,-yard.HY,0.))
            foot=V((yard.XEYE,0,shoe))
            tracks[f].update(plate=project(pad),pin=project(foot+Z*.18))
            assert abs(pad.z-rail)<.00007,(f,rail,pad.z)
            if f>=132:assert (foot-pad).length<.0001,(f,foot,pad)
            for pt in [pad,foot,pad+V((.12,.18,-.145)),foot+V((.123,.127,.49))]:
                x,y=project(pt)
                assert .15<x<.85 and .158<y<.84,(f,pt,x,y)
    for block in (cam,data):
        for layer in block.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
                        fc.update()
    return cam,tracks

def configure(sc,code,opts,ratio):
    r=sc.render
    assert r.engine=='CYCLES'
    r.resolution_percentage=100
    r.resolution_x=opts.width
    r.resolution_y=round(opts.width/ratio)
    r.fps=30
    r.fps_base=1
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_motion_blur=opts.shutter>0.
    r.motion_blur_shutter=opts.shutter
    r.use_persistent_data=not opts.release
    r.image_settings.file_format='PNG'
    r.image_settings.color_depth='8'
    r.image_settings.color_mode='RGB'
    r.image_settings.compression=14
    c=sc.cycles
    c.samples=opts.samples
    c.use_denoising=True
    c.denoising_use_gpu=not opts.cpu and not opts.host_denoise
    c.use_adaptive_sampling=opts.samples>10
    c.adaptive_min_samples=min(7,opts.samples)
    c.adaptive_threshold=opts.noise
    c.max_bounces=4 if code=='K01' else 3
    c.diffuse_bounces=2 if code=='K01' else 1
    c.glossy_bounces=2
    c.volume_bounces=0
    c.volume_step_rate=opts.step
    c.volume_max_steps=opts.volume_steps
    c.use_animated_seed=False

def complete(file,sc):
    if not file.is_file() or file.stat().st_size<48:return False
    with file.open('rb') as inp:
        inp.seek(16)
        if struct.unpack('>II',inp.read(8))!=(sc.render.resolution_x,sc.render.resolution_y):raise ValueError('Size mismatch '+str(file))
        inp.seek(-12,2)
        return inp.read()==b'\0\0\0\0IEND\xaeB\x60\x82'

def roll(opts):
    for code in opts.pick:
        scene,count,start,ratio=PLAN[code]
        sc=next(s for s in bpy.data.scenes if s.name.startswith('%02d '%scene))
        if sc!=bpy.context.scene:bpy.context.scene.render.use_persistent_data=False
        bpy.context.window.scene=sc
        if not opts.check:studio.device(opts.cpu)
        configure(sc,code,opts,ratio)
        directory=opts.out/code
        directory.mkdir(parents=True,exist_ok=True)
        cam,markers=photograph(sc,code,count,start,ratio)
        r=sc.render
        mark('SCENE %s   %s   %s   %d x %d'%(code,cam.name,sc.name,r.resolution_x,r.resolution_y))
        if markers:
            rows={i:markers[i] for i in range(1,241)}
            assert rows[130]['gap']>1.e-5 and rows[132]['gap']<.00005
            (directory/'contacts.json').write_text(json.dumps(rows),encoding='utf-8')
        if opts.check:
            for n in range(count):
                sc.frame_set(start+n)
                assert sc.camera==cam and cam.data.lens>0
            mark('CHECKED '+str(count)+' frames of '+code)
            continue
        for n in opts.frames or range(opts.start,min(count,opts.stop)+1):
            assert 1<=n<=count
            file=directory/('%04d.png'%n)
            if not opts.force and complete(file,sc):continue
            sc.frame_set(start+n-1)
            bpy.context.view_layer.update()
            assert sc.camera==cam
            tmp=file.with_name('next-'+file.name)
            r.filepath=str(tmp.resolve())
            bpy.ops.render.render(write_still=True)
            assert complete(tmp,sc)
            tmp.replace(file)
            mark('FRAME   %s   %04d / %04d   scene %d'%(code,n,count,sc.frame_current))
        mark('CUT FINISHED '+code)

if __name__=='__main__':
    assert bpy.app.background
    p=argparse.ArgumentParser()
    def flag(name):p.add_argument('--'+name,action='store_true')
    for name in ('release','force','cpu','host-denoise','check'):flag(name)
    p.add_argument('--pick',nargs='+',choices=PLAN.keys(),required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--stop',type=int,default=240)
    p.add_argument('--frames',nargs='+',type=int)
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=42)
    p.add_argument('--noise',type=float,default=.012)
    p.add_argument('--step',type=float,default=2.15)
    p.add_argument('--volume-steps',type=int,default=72)
    p.add_argument('--shutter',type=float,default=.27)
    roll(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
