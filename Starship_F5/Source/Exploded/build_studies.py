"""Create eight editable inspection scenes from the verified native assembly.

Generate with a new background Blender process. The input remains unchanged.
Geometry, carriers, world transforms and projection data are checked against
Parts_index.csv. Study paths are for display, not real service procedures.
"""
from pathlib import Path
import sys,csv,json,math,argparse
import bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent)]
from plan import STUDIES,amount,interval,HOLD,END
from geometry import collection,object_at,anchor,radial,D,Z,mark
import studio,guides

W,H=3840,2880

def names():
    with (ROOT/'Parts_index.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f))[1:]
    assert len(rows)==651
    return {int(r[0][1:]):dict(name=r[4],title=r[3],tri=int(r[6]),
              bound=[float(x) for x in r[7:13]]) for r in rows}

def bring_master(scene):
    path=ROOT/'Starship_F5.blend'
    assert path.exists()
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.collections=[k for k in src.collections if k.startswith(('S30  /','B12  /','HSR  /'))]
    assert len(dst.collections)==3
    for c in dst.collections:scene.collection.children.link(c)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    assert len([o for o in scene.objects if o.type=='MESH'])==651
    return scene

def collect(reference,definitions):
    """Get evaluated coordinates of each mesh once, then reuse instances."""
    deps=bpy.context.evaluated_depsgraph_get()
    tables={}
    picked={}
    indices=sorted({i for d in STUDIES for g in d['groups'] for i in g['ids']})
    for i in indices:
        row=definitions[i]
        src=reference.objects[row['name']]
        assert src.type=='MESH' and src.data.users>0
        assert not src.constraints and not src.animation_data
        key=src.data.name,tuple((m.type,getattr(m,'width',None),getattr(m,'segments',None)) for m in src.modifiers)
        if key not in tables:
            m=src.evaluated_get(deps).data
            coords=np.empty((len(m.vertices),3),'f')
            m.vertices.foreach_get('co',coords.ravel())
            assert len(m.loop_triangles)==row['tri'],(i,row['tri'],len(m.loop_triangles))
            tables[key]=coords
        mat=np.array(src.matrix_world,dtype='f')
        assert np.linalg.det(mat[:3,:3])>.999
        coord=tables[key]
        world=np.einsum('ij,kj->ki',mat[:3,:3],coord)+mat[:3,3]
        bounds=np.r_[world.min(axis=0),world.max(axis=0)]
        assert np.max(np.abs(bounds-np.array(row['bound'])))<.0012,(i,bounds,row['bound'])
        picked[i]=(src,src.matrix_world.copy(),coord,src.parent.matrix_world.translation.copy())
    mark('%d source objects • %d distinct meshes'%(len(indices),len(tables)))
    return picked

def curves(ob):
    action=ob.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:yield from bag.fcurves

def animate(root,pivot,delta,delay):
    root.location=pivot
    if delta.length<.000001:return
    a,b=interval(delay)
    frames=[1,a,b,301-b,301-a,END]
    for f in frames:
        root.location=pivot+delta*amount(f,delay)
        root.keyframe_insert(data_path='location',frame=f,group='Inspection')
    for c in curves(root):
        keys=c.keyframe_points
        for j,k in enumerate(keys):
            x,y=k.co
            prev=keys[j-1].co.x if j>0 else x-3
            following=keys[j+1].co.x if j+1<len(keys) else x+3
            k.interpolation='BEZIER'
            k.handle_left_type='FREE'
            k.handle_right_type='FREE'
            k.handle_left=(x-(x-prev)/3,y)
            k.handle_right=(x+(following-x)/3,y)
        c.update()

def axes(study):
    a,e,r=[v*D for v in study['angle']]
    eye=radial(a)*math.cos(e)+Z*math.sin(e)
    return eye.to_track_quat('Z','Y')@Quaternion(Z,r)

def make_motion(camera,bounds,view_quat):
    # Combine exact projected part extents. A symmetric 15-frame kernel softens
    # the hand-off when the identity of the outermost part changes.
    basis=np.array(view_quat.to_matrix(),dtype=np.float64)
    positions=[]
    g0=np.array([b[0] for b in bounds])
    g1=np.array([b[1] for b in bounds])
    delta=np.array([b[2] for b in bounds])@basis
    delays=np.array([b[3] for b in bounds])
    for f in range(1,HOLD+1):
        movement=np.array([amount(f,j) for j in range(4)])[delays,None]*delta
        lo=(g0+movement).min(axis=0)
        hi=(g1+movement).max(axis=0)
        aim=(lo+hi)*.5
        span=hi-lo
        positions.append([*aim,max(span[0],span[1]*W/H)*1.15])
    pos=np.asarray(positions)
    kernel=np.array([*range(1,9),*range(7,0,-1)],dtype='d')
    kernel/=kernel.sum()
    for i in range(4):pos[:,i]=np.convolve(np.pad(pos[:,i],(7,7),'edge'),kernel,'valid')
    pos[:,:3]=pos[:,:3]@basis.T
    v=Vector((0,0,1))
    for f in range(1,END+1):
        aim=pos[min(f,301-f)-1]
        camera.location=Vector(aim[:3])+view_quat@v*135.
        camera.data.ortho_scale=aim[3]
        camera.keyframe_insert(data_path='location',frame=f,group='Framing')
        camera.data.keyframe_insert(data_path='ortho_scale',frame=f,group='Framing')
    for ob in (camera,camera.data):
        for c in curves(ob):
            for key in c.keyframe_points:key.interpolation='LINEAR'
            c.update()
    return pos.round(6).tolist()

def booth(collection0,view_quat,frame):
    target=Vector(frame[:3])
    span=frame[3]
    def box(title,point,size,energy,tint):
        lamp=bpy.data.lights.new(title,'AREA')
        lamp.shape='RECTANGLE'
        lamp.size,lamp.size_y=size[0]*span,size[1]*span
        lamp.energy=energy*span**2
        lamp.color=tint
        loc=target+(view_quat@Vector(point))*span
        ob=object_at(title,lamp,collection0,loc=loc)
        ob.rotation_euler=(loc-target).to_track_quat('Z','Y').to_euler()
        ob.hide_viewport=True
    box('Key • ivory',(-.68,.77,.81),(.44,.98),22.8,(1.,.925,.83))
    box('Soft strip • frost',(.82,-.12,.5),(.18,1.05),11.7,(.64,.793,1.))
    box('Rim • silver',(.24,.86,-.83),(.67,.39),27.2,(.78,.88,1.))
    box('Edge • brass',(-.52,-.72,-.38),(.59,.32),10.3,(1.,.70,.475))
    box('Front veil',(.24,.08,1.08),(.73,.59),4.3,(.78,.86,1.))

def placed(src,new_name,c,parent,world,pivot,base,index,row):
    ob=src.copy()
    ob.name=new_name
    c.objects.link(ob)
    ob.parent=parent
    ob.matrix_parent_inverse.identity()
    ob.matrix_basis=Matrix.Translation(-pivot-base)@world
    ob['part_id']='P%03d'%index
    ob['source_name']=row['name']
    ob['label']=row['title']
    ob.hide_render=False
    ob.hide_viewport=False
    return ob

def generate(d,reference,picked,rows):
    code=d['code']
    sc=bpy.data.scenes.new(code+'    /    '+d['title'])
    studio.configure(sc)
    sc.use_fake_user=True
    sc.frame_end=END
    sc['model']=d['title']
    sc['about']=d['focus']
    sc['frame guide']='1  assembled   |   75  partial   |   150  open   |   300  assembled'
    sc['scope']='An illustrative exploded view. Offsets show grouping, not service procedures.'
    sc.view_settings.exposure=-.55
    sc.render.filepath='//Views/'+d['stem']+'.png'
    sc.cycles.device='GPU'
    sc.world=reference.world
    if d['n'] in (3,4,5,6,7,8):
        sc.world=reference.world.copy()
        sc.world.name=code+'  /  Graphite studio'
        back=next(n for n in sc.world.node_tree.nodes if n.label=='Backdrop')
        back.inputs[1].default_value=1.96
        sc.view_settings.exposure=-.26 if d['n'] in (5,6,7) else -.48
    bpy.context.window.scene=sc
    code=d['code']
    base=Vector(d['base'])
    q=axes(d)
    basis=np.array(q.to_matrix(),dtype='f')
    bounds=[]
    count=tri=0
    seen=set()
    for j,g in enumerate(d['groups'],1):
        name=code+'  /  %02d   '%j+g['title']
        c=collection(name,sc.collection,1+(j+2)%8)
        branches={}
        for i in g['ids']:
            assert i not in seen,(code,i)
            seen.add(i)
            parent=picked[i][0].parent
            tag=parent.name if g['fan'] else ''
            branches.setdefault(tag,[]).append(i)
        g['carriers']=[]
        for suffix,ids in branches.items():
            lo=np.array([rows[i]['bound'][:3] for i in ids]).min(axis=0)
            hi=np.array([rows[i]['bound'][3:] for i in ids]).max(axis=0)
            pivot=Vector((lo+hi)*.5)-base
            move=Vector(g['move'])
            if g['fan']:
                pivot=picked[ids[0]][3]-base
                unit=Vector((pivot.x,pivot.y,0))
                assert unit.length>.6
                move+=unit.normalized()*g['fan']
            label=name+('   |   '+suffix if suffix else '')
            root=anchor(label,c,loc=pivot,size=.087 if code in ('E01','E02') else .24)
            root['carrier']=True
            root['layer']=j
            root['initial']=[float(x) for x in pivot]
            root['display_offset']=[float(x) for x in move]
            root['delay']=g['delay']
            root['parts']=' '.join('P%03d'%i for i in ids)
            animate(root,pivot,move,g['delay'])
            for i in ids:
                src,world,coords,axis=picked[i]
                title=code+'  /  P%03d   '%i+rows[i]['title']
                ob=placed(src,title,c,root,world,pivot,base,i,rows[i])
                tm=np.array(Matrix.Translation(-base)@world,dtype='f')
                xyz=np.einsum('ij,kj->ki',tm[:3,:3],coords)+tm[:3,3]
                extent=np.einsum('ji,kj->ki',basis,xyz)
                bounds.append([extent.min(axis=0),extent.max(axis=0),list(move),g['delay']])
                tri+=rows[i]['tri']
                count+=1
            g['carriers'].append(dict(name=root.name,ids=ids,pivot=list(pivot),delta=list(move)))
    d['objects']=count
    d['triangles']=tri
    c=collection(code+'  /  90   摄影棚',sc.collection,6)
    camera=studio.camera(c,code+'  /  Inspection',(0,0,0),d['angle'][:2],12,W,H,d['angle'][2])
    camera.data.clip_start=.021
    camera.data.clip_end=3000.
    camera.data.passepartout_alpha=.88
    camera.rotation_euler=q.to_euler()
    camera.hide_viewport=True
    camera['frame']=HOLD
    sc.camera=camera
    sc.render.resolution_x=W
    sc.render.resolution_y=H
    d['framing']=make_motion(camera,bounds,q)
    d['basis']=list(q)
    booth(c,q,d['framing'][-1])
    guides.draw(sc,d)
    if d['n'] in (5,6):
        fr=d['framing'][-1]
        aim=Vector(fr[:3])
        span=fr[3]
        eye=q@Z
        ray=Vector((-eye.x,eye.y,-eye.z))
        data=bpy.data.lights.new(code+'  /  Ceramic wash','AREA')
        data.shape='RECTANGLE'
        data.size=.38*span
        data.size_y=.68*span
        data.energy=1.33*span**2
        data.color=(.81,.89,1.)
        lamp=object_at(code+'  /  Wing softbox',data,c,loc=aim+ray*span*.87)
        lamp.rotation_euler=ray.to_track_quat('Z','Y').to_euler()
        lamp.hide_viewport=True
    for f,s in ((1,'ASSEMBLY   合拢'),(30,'OPEN   分解'),(75,'LAYERS   层次'),(150,'STUDY   展开'),
                (180,'RETURN   复位中'),(300,'ASSEMBLY   合拢')):
        sc.timeline_markers.new(s,frame=f)
    sc.frame_set(HOLD)
    bpy.context.view_layer.update()
    sc['triangles']=tri
    sc['part_count']=count
    sc['base_offset']=list(base)
    assert sum(bool(o.get('part_id')) for o in sc.objects if o.type=='MESH')==count
    mark('%s  /  %d meshes   %d tris   span %.3f to %.3f'%(code,count,tri,d['framing'][0][-1],d['framing'][-1][-1]))
    return sc

def display_colours():
    # Viewport-only values. Path tracing reads each node graph.
    for m in bpy.data.materials:
        if not m.node_tree or not m.node_tree.nodes or m.name.startswith('Guides'):continue
        r,g,b,a=m.diffuse_color
        metal=m.metallic
        gain=1.26+metal*.42
        m.diffuse_color=tuple(min(.91,v*gain+.011) for v in (r,g,b))+(a,)
        m.metallic*=.80

def editor(scene,index):
    display_colours()
    q=axes(index)
    space_title='01  拆解导航.py'
    text=bpy.data.texts.new('00  START HERE    /    拆解模型')
    text.write("""FLIGHT 5   /   PART STUDIES     ·     S30 + B12
八组同步的可编辑拆解模型    •    1 单位 = 1 米    •    30 fps

场景选择器可切换 E01 – E08。按数字小键盘 0 进入或退出自动取景。
1 合拢    •    75 半展开    •    150 展开    •    300 合拢
空格播放，F12 渲染当前帧。打开叠加层可查看选择轮廓和空物体。
各集合内的大号层级为空物体，位置曲线控制拆解。每个 P 编号与总装一致。
相同类型的零部件共用网格。单独编辑副本时请先将其转成单用户。
在「脚本」工作区，把鼠标移至内置导航脚本，按 Alt + P 可选用会话内的中文面板。
部件排列、动作顺序和位移仅供分层观察。不可见细节为示意。

E01  海平面型猛禽     E02  真空型猛禽
E03  飞船动力舱       E04  助推器动力舱
E05  左前襟翼         E06  左后襟翼
E07  栅格舵与驱动平台 E08  热分离环
""")
    text.cursor_set(0,character=0)
    script=HERE/'panel.py'
    if script.exists():
        body=script.read_text(encoding='utf-8')
        compile(body,space_title,'exec')
        text=bpy.data.texts.new(space_title)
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
            aim=index['framing'][-1]
            reg.view_rotation=q
            reg.view_location=Vector(aim[:3])
            reg.view_distance=aim[3]*.94
            reg.view_perspective='CAMERA'
            reg.view_camera_offset=(0.,0.)
            reg.view_camera_zoom=6.

def main(out):
    assert bpy.app.background,'Open a dedicated background Blender process'
    out=out.resolve()
    dst=out/'Exploded_F5.blend'
    if dst.exists() or (out/'Studies.json').exists():raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pref=bpy.context.preferences
    pref.use_preferences_save=False
    pref.filepaths.save_version=0
    pref.filepaths.file_preview_type='NONE'
    ref=bring_master(bpy.context.scene)
    studio.world(ref)
    rows=names()
    picked=collect(ref,rows)
    scenes=[generate(d,ref,picked,rows) for d in STUDIES]
    bpy.context.window.scene=scenes[0]
    bpy.data.scenes.remove(ref)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    # Blender can retain the just-appended source in its temporary library
    # list until save/reload. No linked data may remain in the new project.
    linked=[(x.name,x.library.name) for x in bpy.data.user_map() if x.library]
    assert not linked and len(bpy.data.scenes)==8,linked[:5]
    editor(scenes[0],STUDIES[0])
    assert bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)=={'FINISHED'}
    data=dict(studies=STUDIES,fps=30,frames=END,width=W,height=H,hold=HOLD,units='m',
              distinct_objects=len(picked),distinct_meshes=len(bpy.data.meshes))
    (out/'Studies.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    mark('Saved '+str(dst))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'Exploded')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    main(args.out)
