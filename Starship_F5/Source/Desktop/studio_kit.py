"""Product photography and reversible assembly sequence built from the actual STLs.
Blender 5.2 in a separate --factory-startup background process. No embedded code.
"""
from pathlib import Path
from math import sin,cos,pi,radians,hypot
import sys,json,argparse,os
import bpy
import numpy as np
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from meshes import read_stl
from paint import finish
ROOT=HERE.parents[1]/'Desktop_1-200'
D=pi/180
S=.001
AZ=17.
def mm(v):
    return Vector(v)*S
def rgb(h):
    u=[int(h[i:i+2],16)/255. for i in (0,2,4)]
    return tuple(t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4 for t in u)+(1.,)
def collection(scene,n):
    c=bpy.data.collections.new(n)
    scene.collection.children.link(c)
    return c
def linked(c,n,d):
    o=bpy.data.objects.new(n,d)
    c.objects.link(o)
    return o
def shader(name,h,metal,rough,grain=0.,scale=9500):
    m=bpy.data.materials.new(name)
    col=rgb(h)
    m.diffuse_color=col;m.metallic=metal;m.roughness=rough
    nn=m.node_tree.nodes;conn=m.node_tree.links.new
    b=nn.get('Principled BSDF')
    b.inputs['Base Color'].default_value=col
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=.10 if metal<.7 else .05
    b.inputs['Coat Roughness'].default_value=.19
    if grain:
        tx=nn.new('ShaderNodeTexCoord');tx.location=(-1070,-35)
        n=nn.new('ShaderNodeTexNoise');n.location=(-810,-25)
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.2;n.inputs['Roughness'].default_value=.53
        conn(tx.outputs['Object'],n.inputs['Vector'])
        r=nn.new('ShaderNodeMapRange');r.location=(-477,69)
        r.inputs['To Min'].default_value=rough-.07
        r.inputs['To Max'].default_value=rough+.07
        conn(n.outputs['Fac'],r.inputs['Value']);conn(r.outputs[0],b.inputs['Roughness'])
        z=nn.new('ShaderNodeBump');z.location=(-462,-244)
        z.inputs['Distance'].default_value=.04/scale;z.inputs['Strength'].default_value=grain
        conn(n.outputs['Fac'],z.inputs['Height']);conn(z.outputs[0],b.inputs['Normal'])
    return m
def palette():
    return [
        shader('01   Satin alloy','b4bfc5',.79,.29,.22),
        shader('02   Weld bands','87929b',.84,.265,.18),
        shader('03   Carbon','1b2025',.14,.47,.38),
        shader('04   Raised ceramic','343941',.12,.44,.42),
        shader('05   Nozzle bells','735545',.72,.27,.16),
        shader('06   Blackened alloy','484f58',.69,.30,.32),
        shader('07   Brushed nickel','e1e3df',.82,.23,.18),
        shader('08   Midnight enamel','1a2936',.38,.36,.21),
        shader('09   Graphite plinth','36485a',.59,.325,.25),
        shader('10   Champagne inlay','efc57b',.70,.28,.16),
        shader('11   Alignment key','db954c',.46,.32,.24),
        shader('12   Glass grey','73838d',.40,.30,.20),
        shader('13   Thumbnail white','bdc5c4',.20,.45,.22)]
def from_stl(name,file,materials,num):
    p,f=read_stl(file,False)
    mat=finish(num,p,f)
    mesh=bpy.data.meshes.new('1-200   /   '+name)
    mesh.vertices.add(len(p));mesh.vertices.foreach_set('co',(p*S).ravel())
    mesh.loops.add(f.size);mesh.loops.foreach_set('vertex_index',f.ravel())
    mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i4')*3)
    mesh.update(calc_edges=True)
    mesh.set_sharp_from_angle(angle=19.*D)
    used=np.unique(mat)
    for i in used:mesh.materials.append(materials[int(i)])
    indices=np.searchsorted(used,mat).astype('i4')
    mesh.polygons.foreach_set('material_index',indices)
    assert len(mesh.polygons)==len(f)
    return mesh

def configure(sc):
    r=sc.render;r.engine='CYCLES';r.fps=30;r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    r.image_settings.compression=27;r.use_persistent_data=True
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-1.68
    cyc=sc.cycles
    cyc.device='CPU'
    cyc.samples=94;cyc.use_adaptive_sampling=True;cyc.adaptive_threshold=.009
    cyc.use_denoising=True;cyc.denoising_use_gpu=False
    cyc.max_bounces=5;cyc.diffuse_bounces=2;cyc.glossy_bounces=3
    cyc.sample_clamp_indirect=6.;cyc.filter_width=1.2
    sc.world=bpy.data.worlds.new('Atelier   /   Cloud')
    b=sc.world.node_tree.nodes.get('Background')
    b.inputs[0].default_value=rgb('dce1e8');b.inputs[1].default_value=.37
    sc.frame_start=1;sc.frame_end=320
    r.filepath='//Photo.png'
def area(c,name,pos,aim,size,energy,col='ffffff'):
    data=bpy.data.lights.new(name,'AREA');data.shape='RECTANGLE'
    data.size=size[0]*S;data.size_y=size[1]*S
    data.energy=energy;data.color=rgb(col)[:3]
    ob=linked(c,name,data);ob.location=mm(pos)
    ob.rotation_euler=(mm(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
def photo(c,name,aim,az,el,distance,height,ortho=False,dof=0):
    data=bpy.data.cameras.new(name)
    data.clip_start=.001;data.clip_end=12.
    data.sensor_fit='VERTICAL';data.sensor_height=32.
    if ortho:
        data.type='ORTHO';data.ortho_scale=height*S
    data.lens=32.*distance/height
    if dof:
        data.dof.use_dof=True;data.dof.aperture_fstop=dof;data.dof.focus_distance=distance*S
    ob=linked(c,name,data)
    pose(ob,aim,az,el,distance)
    return ob
def pose(o,aim,az,el,distance):
    p=mm(aim)
    a=az*D;e=el*D
    eye=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    o.location=p+eye*distance*S
    o.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
def stage(sc,rig):
    floor=shader('Backdrop   /   Eggshell','e3e2de',0.,.78,.11,4700)
    sec=[(-3140.,3700.)]
    for a in np.linspace(pi/2,0,45):
        sec.append((-2080.-1060*sin(a),1060*(1.-cos(a))))
    sec.append((860,0))
    for a in np.linspace(0,pi/2,36)[1:]:
        sec.append((860+750*sin(a),750*(1.-cos(a))))
    sec.append((1610,3700))
    pts=[(x*S,y*S,z*S) for y,z in sec for x in (-4800,4800)]
    mesh=bpy.data.meshes.new('Cyclorama')
    mesh.from_pydata(pts,[],[(i,i+1,i+3,i+2) for i in range(0,len(pts)-2,2)])
    mesh.update();mesh.materials.append(floor)
    for p in mesh.polygons:p.use_smooth=True
    o=linked(rig,'Atelier   /   Cyclorama',mesh)
    o.display_type='WIRE'
    area(rig,'Key   /   Tall window',(-610,-590,796),(0,0,355),(385,1150),18.5,'fff3de')
    area(rig,'Bounce   /   Silk',(640,-350,425),(0,0,310),(156,962),9.2,'e4eeff')
    area(rig,'Edge   /   Side',(380,621,813),(0,0,420),(580,770),26.4,'f5fbff')
    area(rig,'Edge   /   Thin',(-381,320,508),(0,0,330),(86,760),6.7,'fff0d3')
    area(rig,'Ceiling   /   Diffusion',(-135,-84,1222),(20,0,180),(1053,633),19.9,'fff9f2')
    area(rig,'Sweep   /   Backdrop',(-541,676,1001),(128,1550,300),(940,810),32.7,'faf9f5')
    area(rig,'Sweep   /   Reverse',(-350,-1700,1491),(-480,-3030,512),(1620,1380),113.,'f6f8fc')
    area(rig,'Strip   /   Lens',(-87,-710,170),(0,0,170),(402,86),3.7,'f4f8ff')

def vector(key,idx,m,t):
    lateral,z1,z2,d=t
    x=0;y=0;z=0.
    if key==6:
        x,y=m[:2,0]*43.*lateral
        z=57.*z1
    if key in (7,8,9,10):
        sg=1 if key in (8,10) else -1
        dx,dy,dz=m[:3,0]*sg*38.*lateral
        x+=dx;y+=dy;z+=dz
    if key==1:z+=26.*z1
    if key==2:z+=57.*z1
    if key==3:z+=89.*z1
    ship=key in (4,5,7,8,9,10)
    if ship:z+=126.*z1-430.*d
    if key in (5,9,10):z+=49.*z1
    # Translate the two columns parallel to the camera's horizontal axis.
    column=(112 if ship else -105)*z2
    return mm((x+column*cos(AZ*D),y+column*sin(AZ*D),z))
STEPS=[(1,(0,0,0,0)),(10,(0,0,0,0)),(39,(1,0,0,0)),(72,(1,1,0,0)),
       (107,(1,1,1,0)),(152,(1,1,1,1)),(160,(1,1,1,1))]
def arrange(c,items,geometry,keys):
    for j,(name,mat) in enumerate(items):
        m=np.array(mat)
        k=keys[name]
        label=name if k!=6 else name+'   /   '+str([60,120,240,300][j-5])
        ob=linked(c,label,geometry[name])
        base=mm(m[:3,3])
        ob.rotation_euler=Matrix(m[:3,:3]).to_euler()
        ob['STL']=name+'.stl'
        ob['Part']=k
        for frame,t in STEPS:
            ob.location=base+vector(k,j,m,t)
            for f in [frame,321-frame]:ob.keyframe_insert(data_path='location',frame=f)
def tracks(scene,cam):
    for f,v in [(1,(32,6,312,740)),(10,(32,6,312,740)),(39,(23,10,317,796)),
                (72,(AZ,12,397,929)),(107,(AZ,12,397,929)),(152,(AZ,12,227,555)),(160,(AZ,12,227,555))]:
        pose(cam,(0,0,v[2]),v[0],v[1],v[3]*2.7)
        for n in [f,321-f]:
            for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=n)
    for f,s in [(1,'Assembled'),(39,'8 surfaces'),(72,'Five sections'),(107,'Two stages'),(160,'Layout'),(320,'Assembled')]:
        scene.timeline_markers.new(s,frame=f)

def scene_sample(meta,geometry,keys):
    sc=bpy.data.scenes.new('10   /   Fit check')
    configure(sc)
    group=collection(sc,'Test   /   Coupon and two tabs')
    rig=collection(sc,'Test   /   Product photography')
    stage(sc,rig)
    for j,(name,mat) in enumerate(meta['positions']['Fit']):
        k=keys[name];m=np.array(mat);o=linked(group,name,geometry[name])
        o.rotation_euler=Matrix(m[:3,:3]).to_euler()
        offset=mm([(0,0,0),(0,0,20),(15,0,20),(21,0,20)][j])
        for f,w in [(1,1),(20,1),(60,.0),(90,.0),(130,1)]:
            o.location=mm(m[:3,3])+offset*w;o.keyframe_insert(data_path='location',frame=f)
    # The two side samples are kept level with their slots while the upper block moves.
    cam=photo(rig,'Fit   /   Slots',(12.,-1.,17),57.,17,248.,55.)
    sc.camera=cam;sc.frame_end=130;sc.frame_set(1)
    sc.render.resolution_x=3200;sc.render.resolution_y=2400
    return sc,cam
def scene_bases(meta,geometry):
    sc=bpy.data.scenes.new('11   /   Bases')
    configure(sc)
    group=collection(sc,'Bases   /   Undersides')
    rig=collection(sc,'Bases   /   Lighting')
    stage(sc,rig)
    for name,x in [('01_B12_lower',-30.68),('04_S30_aft',30.68)]:
        o=linked(group,name,geometry[name])
        o.rotation_euler=(0,pi,0)
        o.location=mm((x,0,240.))
    cam=photo(rig,'Base   /   Comparison',(0.,0.,232.),3.,58.,387.,73.8)
    sc.camera=cam;sc.render.resolution_x=3800;sc.render.resolution_y=2100
    return sc,cam

def view_defaults(active):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.shading.show_specular_highlight=True
            sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.08,.094,.11)
            sp.clip_start=.0004;sp.clip_end=8.;sp.lens=52.
            rv=sp.region_3d
            rv.view_rotation=active.rotation_euler.to_quaternion()
            rv.view_distance=1.24;rv.view_location=mm((0,0,310));rv.view_perspective='ORTHO'
def setup(root):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.name='09   /   Scale 1-200'
    configure(scene)
    model=collection(scene,'Kit   /   14 pieces')
    rig=collection(scene,'Atelier   /   Lighting')
    cameras=collection(scene,'Atelier   /   Cameras')
    stage(scene,rig)
    pal=palette();data={};meta=json.loads((root/'Layout.json').read_bytes())
    numbers={n:i+1 for i,n in enumerate(meta['parts'])}
    for n,file in meta['parts'].items():
        data[n]=from_stl(n,root/file,pal,numbers[n])
    arrange(model,meta['positions']['Assembly_1-200.3mf'],data,numbers)
    cam=photo(cameras,'0   /   Animation',(0,0,312),32.,6,1998.,740.)
    tracks(scene,cam)
    scene.render.resolution_x=3600;scene.render.resolution_y=3600
    scene.camera=cam;scene.frame_set(1)
    shots={
      'Assembled':(scene,photo(cameras,'1   /   Complete',(0,0,304),37.,5.,1670,744.),1,2160,3840),
      'Exploded':(scene,photo(cameras,'2   /   Parts',(0,0,224.),AZ,13.,1720.,557.,True),160,3600,3600),
      'Stand':(scene,photo(cameras,'3   /   Foot',(0,-8,24.),21.,24.,437.,140.),1,3600,2400),
      'Hinges':(scene,photo(cameras,'4   /   Surfaces',(5.,0.,371.),36.,26.,462.,133.),1,3600,2400),
      'Nose':(scene,photo(cameras,'5   /   Wing',(0,-2,568.),-26.,16.,470.,140.),1,3200,3200),
      'Joint':(scene,photo(cameras,'6   /   Split',(0,0,445.),-27.,28.,456.,174.),72,3200,3200)}
    shots['Reverse']=(scene,photo(cameras,'7   /   Leeward',(0,0,304),147.,7.,1610,741.),1,2160,3840)
    test,tc=scene_sample(meta,data,numbers)
    shots['Fit']=(test,tc,1,3200,2400)
    under,uc=scene_bases(meta,data)
    shots['Bases']=(under,uc,1,3800,2100)
    scene.frame_set(1)
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    view_defaults(cam)
    return scene,shots
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--kit',type=Path,default=ROOT)
    p.add_argument('--out',type=Path)
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--samples',type=int,default=94)
    p.add_argument('--noise',type=float,default=.009)
    p.add_argument('--save',action='store_true')
    p.add_argument('--render',nargs='+',default=[])
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    out=(opt.out or opt.kit).resolve()
    out.mkdir(exist_ok=True,parents=True)
    scene,shots=setup(opt.kit.resolve())
    if opt.save:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Assembly_1-200.blend'),compress=True)
    for n in opt.render:
        sc,cam,f,w,h=shots[n]
        bpy.context.window.scene=sc
        sc.frame_set(f);sc.camera=cam
        sc.cycles.samples=opt.samples;sc.cycles.adaptive_threshold=opt.noise
        sc.render.resolution_x=round(w*opt.scale);sc.render.resolution_y=round(h*opt.scale)
        sc.render.filepath=str(out/(n+'.png'))
        bpy.ops.render.render(write_still=True,scene=sc.name)
        print('Rendered',n,flush=True)
if __name__=='__main__':main()
