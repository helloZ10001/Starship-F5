"""Filmed assemblies, via the carriers in Exploded_F5.blend.
This script uses Blender in background mode. It never saves the open file.
The data files record projection points for captions in the editing timeline.
"""
from pathlib import Path
import argparse,json,sys,math
sys.dont_write_bytecode=True
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector,Quaternion,Matrix
source=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(source))
import studio
from geometry import D,mark,Z

def smooth(t):
    t=max(0.,min(1.,t))
    return (3.-2.*t)*t*t

def stage(sc,code,study,count):
    # Keep original translation animation for all physical objects. Move
    # independently around their local origin as the assemblies come together.
    r=sc.render
    r.resolution_percentage=100
    r.resolution_x=3840;r.resolution_y=2160
    orig=sc.camera
    rotation=orig.rotation_euler.to_quaternion()
    cam=orig.copy();cam.data=orig.data.copy()
    cam.animation_data_clear();cam.data.animation_data_clear()
    cam.name=code+'   /   Film'
    sc.collection.objects.link(cam)
    cam.rotation_mode='QUATERNION'
    sc.camera=cam
    prev=None
    for f in range(1,301):
        x,y,z,width=study['framing'][min(f,301-f)-1]
        u=(f-143.)/157.
        t=smooth(u)
        depart=smooth((u-.59)/.42)
        hold=smooth((u-.13)/.67)
        # 16:9 negative space at left. Near the end the camera has rotated far
        # enough for the return pipes to be visible in front of the powerhead.
        scale=1.343;rotation_z=-4.+35.*t;tilt=3.1-12.*t;roll=-3.+10.5*hold
        shift=.102-.012*t;lift=0
        if code=='E01':
            rotation_z=-6.+42.*t+10.*u
            shift=.095+.005*t
            scale=1.368+.136*hold-.016*depart
            tilt=3.75-12.75*t
            lift=-.004-.019*depart
        elif code=='E02':
            rotation_z=6.-36.*t
            shift=-.103+.009*t
            scale=1.307+.04*hold
        elif code=='E05':
            rotation_z=-3.+24.*t;tilt=3.-8.*t
            scale=1.339+.191*hold;shift=.094;roll=1.-7.*t;lift=.019*hold
        elif code=='E04':
            rotation_z=-6.+25.*t;tilt=1.-9.*t
            scale=1.31+.074*hold;shift=.081;roll=1.-8.*t
        dist=width*scale
        q=Quaternion(Z,rotation_z*D)@rotation@Quaternion((1,0,0),tilt*D)@Quaternion(Z,roll*D)
        if prev:q.make_compatible(prev)
        cam.rotation_quaternion=q
        cam.location=Vector((x,y,z))+q@Vector((-shift*dist,lift*dist,135.))
        cam.data.ortho_scale=dist
        cam.keyframe_insert(data_path='location',frame=f)
        cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
        cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
        prev=q
    for block in (cam,cam.data):
        for layer in block.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
                        fc.update()
    return cam

def projection(sc,cam):
    points={}
    for ob in sc.objects:
        if ob.type=='EMPTY' and ob.get('carrier'):
            center=world_to_camera_view(sc,cam,ob.matrix_world.translation)
            points[ob.name[:47]]=[round(center.x,7),round(1-center.y,7),int(ob['layer'])]
    return points

def film(a):
    a.out.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path(bpy.data.filepath).with_name('Studies.json').read_text(encoding='utf-8'))
    study=next(s for s in data['studies'] if s['code']==a.id)
    sc=next(s for s in bpy.data.scenes if s.name.startswith(a.id))
    bpy.context.window.scene=sc
    studio.device(a.cpu)
    cy=sc.cycles
    cy.samples=a.samples;cy.use_denoising=True;cy.denoising_use_gpu=not a.cpu and not a.host_denoise
    cy.use_animated_seed=False
    cy.use_adaptive_sampling=a.samples>=12
    cy.adaptive_min_samples=min(a.samples,8);cy.adaptive_threshold=a.noise
    cy.max_bounces=4;cy.glossy_bounces=3;cy.diffuse_bounces=1
    cy.sample_clamp_indirect=5.5
    cam=stage(sc,a.id,study,a.count)
    r=sc.render
    r.resolution_x=a.width;r.resolution_y=a.width*9//16
    r.use_motion_blur=a.shutter>0;r.motion_blur_shutter=a.shutter
    r.use_persistent_data=not a.release
    r.image_settings.file_format='PNG';r.image_settings.compression=14
    r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
    mark('ASSEMBLY    '+a.id+'   '+str(a.width)+'   '+str(a.count)+'f')
    for i in a.frames or range(a.start,min(a.stop,a.count)+1):
        assert 1<=i<=a.count
        file=a.out/('%04d.png'%i)
        tmp=file.with_name('next-'+file.name)
        sidecar=file.with_suffix('.json')
        if file.exists() and sidecar.exists() and not a.replace:continue
        t=(i-1)/(a.count-1)
        u=143+156.6*(t+.035*math.sin(t*math.pi))
        sc.frame_set(int(u),subframe=u%1.)
        bpy.context.view_layer.update()
        assert sc.camera==cam
        tracks=dict(n=i,id=a.id,frame=u,parts=projection(sc,cam))
        r.filepath=str(tmp.resolve())
        bpy.ops.render.render(write_still=True)
        assert tmp.stat().st_size>3000
        sidecar.write_text(json.dumps(tracks,ensure_ascii=False),encoding='utf-8')
        tmp.replace(file)
        mark('FRAME %04d / %04d   from %.4f'%(i,a.count,u))
    mark('FINISHED '+a.id)

if __name__=='__main__':
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('--id',choices=['E01','E02','E04','E05'],required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--count',type=int,default=210)
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--stop',type=int,default=10000)
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--samples',type=int,default=52)
    p.add_argument('--noise',type=float,default=.009)
    p.add_argument('--shutter',type=float,default=.27)
    p.add_argument('--release',action='store_true')
    p.add_argument('--host-denoise',action='store_true')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--replace',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert a.width%16==0 and a.count>1
    film(a)
