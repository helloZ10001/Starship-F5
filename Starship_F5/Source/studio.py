"""Embedded reflection stage, cameras and reproducible local Cycles renders."""
import bpy, os, sys, math
from geometry import *
from finishes import tone

def configure(scene):
    r=scene.render
    r.engine='CYCLES'
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=21
    r.film_transparent=False;r.use_file_extension=True
    r.resolution_percentage=100;r.fps=30
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_persistent_data=False
    sc=scene.cycles
    sc.samples=72;sc.preview_samples=16;sc.max_bounces=5
    sc.diffuse_bounces=2;sc.glossy_bounces=3;sc.transmission_bounces=2
    sc.transparent_max_bounces=4;sc.use_denoising=True
    sc.use_adaptive_sampling=True;sc.adaptive_threshold=.012
    sc.sample_clamp_indirect=6.5
    if hasattr(sc,'use_animated_seed'):sc.use_animated_seed=False
    if hasattr(sc,'pixel_filter_type'):sc.pixel_filter_type='BLACKMAN_HARRIS'
    sc.filter_width=1.22
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.12
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    scene.unit_settings.scale_length=1.
    scene.frame_start=1;scene.frame_end=240
    scene.render.filepath='//Views/Render.png'

def device(force_cpu=False):
    sc=bpy.context.scene
    sc.cycles.device='CPU'
    if not force_cpu:
        try:
            p=bpy.context.preferences.addons['cycles'].preferences
            for typ in ('OPTIX','CUDA','METAL','HIP','ONEAPI'):
                try:
                    p.compute_device_type=typ;p.refresh_devices()
                    if not [x for x in p.devices if x.type==typ]:continue
                    for d in p.devices:d.use=(d.type==typ)
                    sc.cycles.device='GPU'
                    mark('Render '+typ+' '+str([v.name for v in p.devices if v.use]))
                    return
                except (RuntimeError,TypeError,ValueError):pass
        except Exception as ex:print(ex)
    mark('Render CPU')

def world(scene):
    w=bpy.data.worlds.new('Orbital studio  /  reflection panorama')
    scene.world=w;w.use_nodes=True
    tree=w.node_tree;nodes=tree.nodes;nodes.clear()
    link=tree.links.new
    def node(id,x,y,label=''):
        b=nodes.new('ShaderNode'+id);b.location=x,y;b.label=label
        return b
    def mathop(op,a,b,x,y):
        n=node('Math',x,y);n.operation=op
        link(a,n.inputs[0])
        if isinstance(b,(int,float)):n.inputs[1].default_value=b
        else:link(b,n.inputs[1])
        return n.outputs[0]
    def ramp(src,stops,x,y,label,mode='EASE'):
        t=node('ValToRGB',x,y,label)
        t.color_ramp.interpolation=mode
        e=t.color_ramp.elements;e.remove(e[1])
        for j,(p,col) in enumerate(stops):
            a=e.new(p) if j else e[0];a.position=p
            a.color=tone(col) if isinstance(col,str) else col+(1,)
        link(src,t.inputs[0]);return t.outputs[0]
    coord=node('TexCoord',-1550,350)
    sep=node('SeparateXYZ',-1330,530);link(coord.outputs['Generated'],sep.inputs[0])
    angle=mathop('ARCTAN2',sep.outputs[0],sep.outputs[1],-1130,610)
    u=mathop('ADD',mathop('DIVIDE',angle,TAU,-949,610),.5,-767,610)
    v=mathop('ADD',mathop('MULTIPLY',sep.outputs[2],.5,-1090,146),.5,-899,146)
    a=(.04,.056,.091);b=(.142,.186,.25);c=(.62,.73,.94)
    warm=(2.68,2.39,1.98);key=(3.85,4.03,4.36)
    bands=ramp(u,[(0,b),(.035,c),(.060,(1.55,1.7,1.99)),(.086,a),(.137,a),(.156,warm),(.212,(1.19,1.11,1.03)),(.232,b),(.274,a),(.312,(.42,.56,.81)),(.341,a),(.38,b),(.403,key),(.461,c),(.484,a),(.54,b),(.592,(.37,.47,.62)),(.635,a),(.661,(1.7,2.32,3.2)),(.705,a),(.773,b),(.791,(.8,.83,.87)),(.842,a),(.892,b),(.918,(2.3,2.22,2.17)),(.946,a),(1,b)],-485,610,'Long softboxes • azimuth')
    vert=ramp(v,[(0,(.31,.35,.41)),(.28,(.48,.48,.49)),(.50,(1.,1.,1.)),(.74,(.75,.79,.88)),(.95,(.43,.48,.58)),(1,(.53,.61,.65))],-485,235,'Vertical falloff')
    product=node('MixRGB',-120,505,'Studio reflections');product.blend_type='MULTIPLY'
    product.inputs[0].default_value=1.;link(bands,product.inputs[1]);link(vert,product.inputs[2])
    bg=node('Background',125,491);link(product.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.69
    vec=node('VectorMath',-1230,-220);vec.operation='SUBTRACT'
    link(coord.outputs['Window'],vec.inputs[0]);vec.inputs[1].default_value=(.42,.57,0.)
    mul=node('VectorMath',-1010,-220);mul.operation='MULTIPLY';mul.inputs[1].default_value=(1.10,.91,0)
    link(vec.outputs[0],mul.inputs[0])
    length=node('VectorMath',-793,-220);length.operation='LENGTH';link(mul.outputs[0],length.inputs[0])
    sky=ramp(length.outputs[1],[(0,'34465d'),(.28,'24364b'),(.57,'101c2a'),(.86,'070d18')],-482,-215,'Camera background')
    back=node('Background',70,-126,'Backdrop');link(sky,back.inputs[0]);back.inputs[1].default_value=.86
    path=node('LightPath',90,798)
    mix=node('MixShader',402,309);link(path.outputs['Is Camera Ray'],mix.inputs[0]);link(bg.outputs[0],mix.inputs[1]);link(back.outputs[0],mix.inputs[2])
    end=node('OutputWorld',626,309);link(mix.outputs[0],end.inputs[0])
    return w

def lights(sc,c):
    def area(name,loc,aim,w,h,power,color):
        lamp=bpy.data.lights.new(name,'AREA')
        lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.energy=power;lamp.color=color
        ob=object_at(name,lamp,c,loc=loc)
        ob.rotation_euler=(V(loc)-V(aim)).to_track_quat('Z','Y').to_euler()
        return ob
    def sun(name,d,power,col,ang):
        la=bpy.data.lights.new(name,'SUN');la.energy=power;la.color=col;la.angle=ang*D
        ob=object_at(name,la,c,loc=(20,-25,125))
        ob.rotation_euler=V(d).to_track_quat('Z','Y').to_euler()
    sun('K • sun',(-.64,-.78,.88),2.27,(1.0,.924,.807),6.75)
    sun('S • sky',(.38,.6,.27),1.27,(.73,.847,1.),10)
    area('A • pearl',(-21,16,75),(0,0,66),8.5,152,48940,(1,.90,.804))
    area('B • north',(22,-17,69),(0,0,64),6.6,151,38750,(.62,.801,1.))
    area('C • tank strip',(-10,-34,71),(0,0,71),3.5,156,25040,(.76,.85,1.))
    area('D • kicker',(14,9,-9),(0,0,2),10,22,6980,(.99,.80,.63))
    area('E • floor',(-6,-5,-13),(0,0,2),9,9,3170,(.67,.82,1.))
    area('F • crown',(9,8,147),(0,0,116),16,17,7420,(.91,.965,1.))
    inspect=area('G • skirt inspection',(3,-4,74),(0,0,86.5),7,7,1490,(.86,.91,1.))
    inspect.data.shape='DISK'
    inspect.hide_render=True
def camera(c,name,at,direction,span,width,height,roll=0,distance=0,frame=1):
    """Horizontal span in metres at the target. Zero distance gives orthographic projection."""
    a,e=direction
    ray=radial(a*D)*cos(e*D)+Z*sin(e*D)
    Q=ray.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(roll*D,3,'Z')
    ca=bpy.data.cameras.new(name)
    ca.clip_start=.15;ca.clip_end=2000
    ca.sensor_width=36.;ca.sensor_fit='HORIZONTAL'
    if distance>0:ca.type='PERSP';ca.lens=36*distance/span
    else:ca.type='ORTHO';ca.ortho_scale=span
    ca.passepartout_alpha=1
    ob=object_at(name,ca,c,loc=V(at)+ray*(distance if distance>0 else 220),rot=Q.to_euler())
    ob['width']=width;ob['height']=height;ob['frame']=frame
    return ob

def setup_shot(scene,camera,scale=1,samples=None):
    scene.frame_set(int(camera['frame']))
    scene.camera=camera
    r=scene.render;r.resolution_x=round(camera['width']*scale);r.resolution_y=round(camera['height']*scale)
    r.resolution_percentage=100
    if samples:scene.cycles.samples=samples
    bpy.context.view_layer.update()

def render(scene,camera,filepath,scale=1,samples=12):
    setup_shot(scene,camera,scale,samples)
    scene.render.filepath=os.path.abspath(filepath)
    mark('RENDER   '+camera.name+'    '+filepath)
    bpy.ops.render.render(write_still=True)
    mark('SAVED   '+filepath)

