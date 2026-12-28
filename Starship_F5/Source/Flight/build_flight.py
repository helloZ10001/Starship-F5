"""Create a self-contained, metric companion scene collection from the F5 model."""
from pathlib import Path
import sys,math,json,argparse,csv
import bpy
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent)]
from geometry import mark,collection,object_at,anchor,D
import studio,shots,earth,air
from shots import W,H,END,STAGES,PLAN

def master():
    """Read the assembly without modifying the original or loading its UI."""
    sc=bpy.context.scene
    with (ROOT/'Parts_index.csv').open(encoding='utf-8-sig',newline='') as f:
        parts={r[4]:r for r in list(csv.reader(f))[1:]}
    assert len(parts)==651
    with bpy.data.libraries.load(str(ROOT/'Starship_F5.blend'),link=False) as (src,dst):
        dst.collections=[k for k in src.collections if k.startswith(('S30  /','B12  /','HSR  /'))]
    assert len(dst.collections)==3
    for c in dst.collections:sc.collection.children.link(c)
    sc.frame_set(1)
    bpy.context.view_layer.update()
    for name,r in parts.items():
        ob=sc.objects[name]
        assert ob.type=='MESH' and ob.parent and not ob.constraints
        ob['P_id']=r[0];ob['P_title']=r[3];ob['P_stage']=r[1]
    assert len([o for o in sc.objects if o.type=='MESH'])==651
    return sc

def duplicate(ref,k,group):
    """Keep shared data blocks, part IDs and every level of the native hierarchy."""
    stages={};mapping={};controls=[];engines=[]
    pref=str(k+16)+'  '
    def tree(col,parent):
        c=collection(pref+col.name,parent)
        c.color_tag=col.color_tag
        for old in col.objects:
            assert old not in mapping,(old.name,col.name)
            ob=old.copy();ob.animation_data_clear()
            ob.name=pref+(ob['P_id']+'  ' if ob.get('P_id') else '')+old.name
            ob.hide_render=False
            c.objects.link(ob)
            mapping[old]=ob
            if old.name in ('S30','B12','HSR'):stages[old.name]=ob
            if ob.get('component')=='flap':controls.append(ob)
            if ob.get('component')=='engine':engines.append(ob)
        for sub in col.children:tree(sub,c)
    for col in ref.collection.children:
        if col.name.startswith(('S30  /',) if k else ('S30  /','HSR  /','B12  /')):tree(col,group)
    for a,b in mapping.items():
        mat=a.matrix_basis.copy()
        b.parent=mapping.get(a.parent)
        b.matrix_basis=mat
    assert len(controls)==4 and len(engines)==(39 if not k else 6)
    assert len([x for x in mapping if x.type=='MESH'])==sum(1 for o in ref.objects if o.type=='MESH' and (not k or o['P_stage']=='S30'))
    assert all(ob.parent is not None for ob in mapping.values() if ob not in stages.values())
    if k==0:
        stack=anchor(pref+'B12 + HSR   /   下级',group,size=2)
        stages['BS']=stack
        for name,z in [('B12',-71.),('HSR',-2.)]:
            stages[name].parent=stack;stages[name].location.z=z
    shots.animate(k,stages,controls)
    return stages,controls,engines

def lighting(sc,k,c):
    """Key and glancing highlights extend the generated environment into the metal."""
    alt,el,az,power,seed,tint,bounce=air.STAGES[k]
    sun=bpy.data.lights.new('Sun   /   日光','SUN')
    sun.energy=power*(.83 if k!=2 else .68)
    sun.angle=(.69 if k!=2 else 1.35)*D;sun.color=tint
    ob=object_at(sun.name,sun,c,loc=(15,27,46))
    ob.rotation_euler=Vector(air.sun(k)).to_track_quat('Z','Y').to_euler()
    def strip(title,pos,size,watts,rgb,tilt=0):
        l=bpy.data.lights.new(title,'AREA')
        l.shape='RECTANGLE';l.size,l.size_y=size
        l.energy=watts;l.color=rgb
        ob=object_at(title,l,c,loc=pos)
        # Long axis follows the vehicle. Glints change naturally with the roll.
        normal=Vector(pos).normalized()
        axis=Vector((math.cos(tilt*D),0.,math.sin(tilt*D)))
        up=normal.cross(axis).normalized();axis=up.cross(normal)
        ob.rotation_euler=Matrix((axis,up,normal)).transposed().to_euler()
    width=(193.,75.,84.)[k]
    pitch=(21.,6.,33.)[k]
    strip('Earthshine   /   地照',(12.,-34.,-28.),(width,24.),width*144*bounce,(.487,.714,1.),pitch)
    strip('Glint   /   冷边',(-14.,-21.,28.),(width,5.8),width*(89. if k<2 else 48.),(.8,.895,1.),pitch)
    strip('Rim   /   金属轮廓',(-14.,18.,23.),(width,8.4),width*(172 if k!=2 else 65),tint,pitch)
    if k==1:strip('Ceramic   /   陶瓷边光',(29.,-22.,-12.),(32.,15.),13226.,(.707,.814,1.),pitch)
    if k==1:
        lamp=bpy.data.lights.new('Retro   /   喷管衬光','AREA')
        lamp.shape='DISK';lamp.size=11;lamp.energy=6607;lamp.color=(.84,.875,1.)
        ob=object_at(lamp.name,lamp,c,loc=(-45.,-7.,-7.))
        ob.rotation_euler=Vector((-20.,-6.,-6.)).to_track_quat('Z','Y').to_euler()
    strip('Fill   /   舱底',(-48.,-23.,9.),(29.,22.),(1454. if k!=1 else 2935.),(.783,.832,1.),pitch)

def record(sc,cam):
    return dict(code=cam['plate'][:3],stem=cam['plate'],scene=sc.name,frame=cam['frame'],first=cam['first'],
                last=cam['last'],title=cam['title'],camera=cam.name,lens=round(cam.data.lens,5))

def scene(ref,k,lut,plain=False):
    title='%02d    /    '%(16+k)+STAGES[k]
    mark(title)
    sc=bpy.data.scenes.new(title)
    bpy.context.window.scene=sc
    sc['stage']=16+k;sc['Flight F5']=True
    studio.configure(sc)
    sc.frame_end=END
    sc.render.resolution_x=W;sc.render.resolution_y=H
    sc.view_settings.exposure=(-.13,-.145,.01)[k]
    sc['base_ev']=sc.view_settings.exposure
    sc.cycles.samples=128
    sc.cycles.adaptive_threshold=.008
    sc.cycles.max_bounces=4
    sc.cycles.glossy_bounces=3
    sc.cycles.transparent_max_bounces=24
    sc.cycles.volume_bounces=0
    sc.cycles.sample_clamp_indirect=4.8
    sc.cycles.preview_samples=24
    sc.cycles.use_preview_denoising=True
    sc.cycles.preview_denoising_use_gpu=False
    sc.cycles.preview_denoising_start_sample=2
    sc.cycles.volume_preview_step_rate=2.15
    sc.render.preview_pixel_size='2'
    sc.cycles.device='GPU'
    sc.render.filepath='//Animation/%d_####'%(k+16)
    def C(s,n):return collection('%d    '%(16+k)+s,sc.collection,n)
    stages,controls,engines=duplicate(ref,k,C('Model   /   飞行器',4))
    cams=shots.cameras(sc,k,C('Cameras   /   镜头',2))
    lighting(sc,k,C('Highlights   /   灯光',3))
    earth.environment(sc,k,lut)
    if not plain:
        import effects
        effects.build(sc,k,stages,controls,engines,C)
        for c in sc.collection.children:
            if any('flight_fx' in ob for ob in c.objects):c['optical_layer']=True
    hero=cams[(shots.FIRST[k]-1)%4]
    sc.frame_set(hero['frame'])
    sc.camera=hero
    bpy.context.view_layer.update()
    mark(title+'   %d objects'%len(sc.objects))
    return sc,[record(sc,c) for c in cams]

def display_colours():
    # Viewport-only values. Path tracing reads each node graph.
    for m in bpy.data.materials:
        if not m.node_tree or not m.node_tree.nodes or m.name.startswith('Guides'):continue
        r,g,b,a=m.diffuse_color
        metal=m.metallic
        gain=1.26+metal*.42
        m.diffuse_color=tuple(min(.91,v*gain+.011) for v in (r,g,b))+(a,)
        m.metallic*=.80

def editor(scene):
    display_colours()
    title='01  飞行导航.py'
    text=bpy.data.texts.new('00  START HERE    /    飞行场景')
    text.write("""FLIGHT 5     /     S30 + B12     •     3 TAKES     •     12 CAMERAS
右上方场景选择器切换 16 热分离、17 弧光之上、18 再入辉光。
每段 300 帧，30 fps。1、76、151、226 帧切换机位。
38、113、188、263 帧对应各场景的四张原图。
数字小键盘 0 进入相机，空格播放，F12 渲染当前帧。
实体视图用于编辑模型。选择「渲染」着色才能看到地球与辉光。
脚本工作区可选用 01 飞行导航.py，Alt + P 注册会话内面板。
关闭脚本自动运行也可直接浏览、播放、修改和渲染。
网格数据在各场景间共用。仅编辑副本前请先转成单用户。
姿态、轨迹、色彩和发光层为艺术演示，帧数与试飞时刻无对应关系。
""")
    text.cursor_set(0,character=0)
    script=HERE/'panel.py'
    if script.exists():
        body=script.read_text(encoding='utf-8')
        compile(body,title,'exec')
        text=bpy.data.texts.new(title)
        text.write(body)
        text.use_fake_user=True
        text.use_module=False
        text.cursor_set(0,character=0)
    for ob in scene.objects:ob.select_set(False)
    bpy.context.view_layer.objects.active=None
    for screen in bpy.data.screens:
        for area in screen.areas:
            space=area.spaces.active
            if area.type=='TEXT_EDITOR':
                space.text=text
                space.show_word_wrap=True
                space.show_line_numbers=True
                space.top=0
            if area.type!='VIEW_3D':continue
            space.overlay.show_overlays=False
            space.show_region_ui=False
            space.clip_start=.006
            space.clip_end=3000
            space.lens=50
            sh=space.shading
            sh.type='SOLID'
            sh.light='STUDIO'
            sh.studio_light='studio.sl'
            sh.color_type='MATERIAL'
            sh.background_type='VIEWPORT'
            sh.background_color=(.008,.018,.033)
            sh.show_object_outline=False
            sh.show_specular_highlight=True
            sh.show_cavity=True
            sh.cavity_type='BOTH'
            sh.curvature_ridge_factor=1.16
            sh.curvature_valley_factor=1.38
            sh.show_shadows=True
            sh.shadow_intensity=.25
            space.camera=scene.camera
            space.use_local_camera=False
            reg=space.region_3d
            i=int(scene.camera['plate'][1:3])-1
            point,q,dist=shots.aim(i,scene.frame_current)
            aim=[*point,dist]
            reg.view_rotation=q
            reg.view_location=Vector(aim[:3])
            reg.view_distance=aim[3]*.94
            reg.view_perspective='CAMERA'
            reg.view_camera_offset=(0.,0.)
            reg.view_camera_zoom=17.

def build(opt):
    assert bpy.app.background,'Use a dedicated background process'
    out=opt.out.resolve()
    dst=out/'Flight_F5.blend'
    if dst.exists() or (out/'Timeline.json').exists():raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pref=bpy.context.preferences
    pref.use_preferences_save=False;pref.filepaths.save_version=0;pref.filepaths.file_preview_type='NONE'
    src=master()
    scenes=[];views=[]
    for k in opt.stages:
        sc,v=scene(src,k,opt.lut,opt.plain)
        scenes.append(sc)
        views+=v
    bpy.context.window.scene=scenes[0]
    bpy.data.scenes.remove(src)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    linked=[(x.name,x.library.name) for x in bpy.data.user_map() if x.library]
    assert not linked and len(scenes)==len(opt.stages),linked[:5]
    assert all(x.packed_file for x in bpy.data.images if x.name.startswith('F'))
    editor(scenes[0])
    assert bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)=={'FINISHED'}
    data=dict(shots=views,fps=30,frames_per_scene=END,width=W,height=H,units='m')
    (out/'Timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    mark('Saved '+str(dst))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'Flight')
    p.add_argument('--lut',type=Path,required=True)
    p.add_argument('--plain',action='store_true')
    p.add_argument('--stages',nargs='+',type=int,choices=[0,1,2],default=[0,1,2])
    build(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
