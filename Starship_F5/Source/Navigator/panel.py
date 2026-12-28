"""星舰导航 | Blender 5.2 • Starship_F5.blend

把鼠标放在此文本内，按 Alt + P 启用中文导航。
从本工程内置的脚本运行后，自动返回「布局」工作区。
在右侧「星舰」中搜索 P274、T12345 或部件名。
若侧栏已关闭，在三维视图内按 N。选择「查看全貌」回到整箭。
脚本仅用于本次 Blender 会话。无需开启自动执行。

Open this file in Blender's Text Editor, run with Alt+P, and find 星舰 in
the 3D View sidebar (N). This tool is optional. It registers only for the
current Blender session, does not install files, and has no load handlers.
It does not start a render or save your .blend. Camera setup is explicit.
To unload, run unregister() from this script's context, or restart Blender.

When rebuilding, edit Source/Navigator/panel.py, then run assemble_panel.py.
"""
import re
import bpy
import bmesh
from mathutils import Vector
from bpy.props import IntProperty,StringProperty,EnumProperty,BoolProperty,PointerProperty

# EMBED_CATALOGUE

OBJECTS={r[3]:r for r in PARTS}
GROUP_MEMBERS=tuple(tuple(r for r in PARTS if r[1]==i) for i in range(len(GROUPS)))
TILE_GROUPS={r[0]:r for r in ZONES}
STEP=6
TAB='星舰'
TITLES={5:'总装',6:'猛禽',7:'防热',8:'纵剖'}
DEFAULTS={5:1,6:25,7:29,8:37}
STAGES=[('ALL','全部','总装中全部对象'),('S30','S30','星舰飞船'),
        ('HSR','HSR','热分离环'),('B12','B12','超级重型助推器')]
POSES={5:((1,'合装'),(74,'抬升'),(120,'拆分'),(166,'偏转'),(284,'复位')),
       7:((1,'分层'),(76,'合装'),(167,'展开'),(220,'背面'))}

class NavigationError(ValueError):
    pass

def need(ok,text):
    if not ok:raise NavigationError(text)

def settings(ctx):return ctx.window_manager.s30f5_guide

def match_text(value):
    return re.sub(r'[\s·•_./°—–-]+','',value.casefold())

def search_key(r):
    stage,title=GROUPS[r[1]]
    alias={'S30':'飞船 星舰 ship','B12':'助推器 超级重型 superheavy booster','HSR':'分离环 interstage'}[stage]
    words=' '.join((r[0],r[2],r[3],stage,title,alias))
    return match_text(words)

KEYS={r[0]:search_key(r) for r in PARTS}

def number(q):
    m=re.fullmatch(r'([pt])[\s-]*(\d{1,6})',q.strip().casefold())
    return (m[1],int(m[2])) if m else (None,0)

def results(s):
    q=s.query.strip()
    kind,n=number(q)
    by_id=kind=='p'
    group=s.group if not q else -1
    stage=s.stage if not by_id else 'ALL'
    if group>=0:return list(GROUP_MEMBERS[group])
    tokens=[match_text(t) for t in q.split()]
    if by_id:return [PARTS[n-1]] if 1<=n<=len(PARTS) else []
    return [r for r in PARTS if (stage=='ALL' or GROUPS[r[1]][0]==stage)
            and all(v in KEYS[r[0]] for v in tokens)]

def bands(s):
    return [i for i,v in enumerate(GROUPS) if s.stage=='ALL' or v[0]==s.stage]

def scene_num(sc):
    k=sc.name[:2]
    return int(k) if k in ('05','06','07','08') else 0

def scene_for(key):
    first=SHOTS[DEFAULTS[key]-1][1]
    sc=next((a for a in bpy.data.scenes if scene_num(a)==key and first in a.objects),None)
    need(sc is not None,'请先打开原版 Starship_F5.blend，找不到对应场景。')
    return sc

def object_mode(ctx):
    if ctx.mode=='EDIT_MESH' and ctx.edit_object and ctx.edit_object.name in TILE_GROUPS:
        bpy.ops.object.mode_set(mode='OBJECT')
    need(ctx.mode=='OBJECT','请先切换至物体模式。')

def exit_local(ctx):
    area=ctx.area
    if not (area and area.type=='VIEW_3D' and ctx.space_data.local_view):return
    region=next(r for r in area.regions if r.type=='WINDOW')
    with ctx.temp_override(area=area,region=region):
        result=bpy.ops.view3d.localview(frame_selected=False)
        need('FINISHED' in result,'请用数字小键盘 / 退出局部视图。')

def switch(ctx,key):
    sc=scene_for(key)
    object_mode(ctx)
    exit_local(ctx)
    if ctx.scene!=sc:ctx.window.scene=sc
    ctx.view_layer.update()
    return sc

def view(ctx):
    need(ctx.area and ctx.area.type=='VIEW_3D','请在三维视图中使用此命令。')
    space=ctx.area.spaces.active
    need(space.region_3d is not None and not space.region_quadviews,'请退出四视图后重试。')
    return space,space.region_3d

def region_window(ctx):
    return next(r for r in ctx.area.regions if r.type=='WINDOW')

def enter_local(ctx):
    space,_=view(ctx)
    need(not space.local_view,'已经处于局部视图中。')
    with ctx.temp_override(area=ctx.area,region=region_window(ctx)):
        need(bpy.ops.view3d.localview.poll(),'局部视图不可用。')
        result=bpy.ops.view3d.localview(frame_selected=False)
        need('FINISHED' in result and space.local_view is not None,'当前无法进入局部视图。')

def set_selection(ctx,objects):
    need(bool(objects) and all(o and o.type=='MESH' for o in objects),'部分对象不存在或已经改名。')
    for o in objects:
        need(o.name in ctx.view_layer.objects and o.visible_get(view_layer=ctx.view_layer,viewport=ctx.space_data)
             and not o.hide_select,'请先解除以下对象的隐藏或选择限制：'+o.name)
    for ob in tuple(ctx.selected_objects):ob.select_set(False)
    for ob in objects:ob.select_set(True)
    ctx.view_layer.objects.active=objects[0]
    ctx.space_data.overlay.show_overlays=True

def frame_bounds(ctx,corners,rotation=None):
    space,rv=view(ctx)
    rv.view_perspective='ORTHO'
    if rotation is not None:rv.view_rotation=rotation
    inv=rv.view_rotation.inverted()
    points=[inv@c for c in corners]
    lo=Vector(tuple(min(p[k] for p in points) for k in range(3)))
    hi=Vector(tuple(max(p[k] for p in points) for k in range(3)))
    centre=(lo+hi)*.5
    size=hi-lo
    win=region_window(ctx)
    side=sum(r.width for r in ctx.area.regions if r.type=='UI' and space.show_region_ui)
    # Keep a margin for the side panel and navigation gizmo when UI
    # regions overlap the window. Blender uses the larger region dimension.
    margin=side if win.width>ctx.area.width-side*.55 else 0
    usable=max(win.width*.45,win.width-margin)
    span=max(size.x*max(win.width,win.height)/max(usable,1),
             size.y*max(win.width,win.height)/max(win.height,1),.018)
    length=span*1.33
    if margin:centre.x+=.47*margin*length/max(win.width,win.height)
    rv.view_location=rv.view_rotation@centre
    rv.view_distance=max(.025,length*space.lens/72.)
    ctx.area.tag_redraw()

def fit(ctx,objects,aim=True):
    corners=[o.matrix_world@Vector(c) for o in objects for c in o.bound_box]
    need(bool(corners),'没有可以聚焦的对象。')
    q=None
    if aim:
        c=sum(corners,Vector((0,0,0)))/len(corners)
        if c.x*c.x+c.y*c.y>1.45**2:
            d=Vector((c.x,c.y,0)).normalized()
            d=Vector((d.x+.26*d.y,d.y-.26*d.x,.23))
        else:d=Vector((.58,1,.18))
        q=d.to_track_quat('Z','Y')
    frame_bounds(ctx,corners,q)

def pick(ctx,items):
    sc=switch(ctx,5)
    objs=[sc.objects.get(r[3]) for r in items]
    set_selection(ctx,objs)
    if settings(ctx).isolate:enter_local(ctx)
    fit(ctx,objs,settings(ctx).aim)
    return objs

def restore_view(ctx):
    key=scene_num(ctx.scene)
    sc=switch(ctx,key)
    space,rv=view(ctx)
    starter=sc.objects.get(SHOTS[DEFAULTS[key]-1][1])
    objects=[o for o in sc.objects if o.type=='MESH' and o.visible_get(viewport=space)]
    need(bool(objects),'当前场景里没有可见网格。')
    rv.view_rotation=starter.matrix_world.to_quaternion()
    fit(ctx,objects,False)

def tps_index(ob,mesh):
    """Read connected islands in original vertex order. Reject edited topology."""
    info=TILE_GROUPS.get(ob.name)
    need(info is not None,'请先在 05 场景选中防热瓦分区。')
    name,start,last,counts=info
    sizes=[value for value,n in counts for _ in range(n)]
    mesh.verts.ensure_lookup_table()
    mesh.verts.index_update()
    need(sum(sizes)==len(mesh.verts),'顶点数已变，无法使用原始瓦片索引。')
    labels=[0]*len(mesh.verts)
    index=0
    for vertex in mesh.verts:
        if labels[vertex.index]:continue
        todo=[vertex]
        tag=start+index
        labels[vertex.index]=tag
        found=0
        while todo:
            v=todo.pop()
            found+=1
            for e in v.link_edges:
                other=e.other_vert(v)
                i=other.index
                if labels[i]==0:
                    labels[i]=tag
                    todo.append(other)
        need(index<len(sizes) and sizes[index]==found,'瓦片拓扑已改变，请改用原始模型。')
        index+=1
    need(start+index==last+1,'瓦片总数变化，无法使用原始索引。')
    return labels

def locate_tile(ctx,tag):
    need(1<=tag<=18350,'可用编号为 T1 到 T18350。')
    name=next(n for n,a,b,_ in ZONES if a<=tag<=b)
    sc=switch(ctx,5)
    ob=sc.objects.get(name)
    set_selection(ctx,[ob])
    if settings(ctx).isolate:enter_local(ctx)
    bpy.ops.object.mode_set(mode='EDIT')
    mesh=bmesh.from_edit_mesh(ob.data)
    labels=tps_index(ob,mesh)
    sel=[v for v in mesh.verts if labels[v.index]==tag]
    need(all(not v.hide for v in sel),'该瓦片中有隐藏的顶点。请在编辑模式下按 Alt+H。')
    mesh.select_mode={'VERT'}
    ctx.tool_settings.mesh_select_mode=(True,False,False)
    for f in mesh.faces:f.select_set(False)
    for e in mesh.edges:e.select_set(False)
    for v in mesh.verts:v.select=False
    for v in sel:v.select_set(True)
    mesh.select_flush_mode()
    chosen=[f for f in mesh.faces if f.select]
    need(bool(chosen),'选中的区域不完整。')
    layer=[f for f in chosen if ob.data.materials[f.material_index] and
           ob.data.materials[f.material_index].name[:2] in ('21','23','47')]
    normal=sum((f.normal*f.calc_area() for f in layer),Vector((0,0,0)))
    if normal.length<1.e-7:normal=max(chosen,key=lambda f:f.calc_area()).normal.copy()
    normal=(ob.matrix_world.to_3x3().inverted().transposed()@normal).normalized()
    if 'Nose cap' in name:normal=Vector((0,0,1))
    bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
    positions=[ob.matrix_world@v.co for v in sel]
    frame_bounds(ctx,positions,normal.to_track_quat('Z','Y') if settings(ctx).aim else None)
    settings(ctx).tile=tag
    return ob,len(sel)

def read_tile(ctx):
    ob=ctx.edit_object
    need(scene_num(ctx.scene)==5 and ctx.mode=='EDIT_MESH' and ob and ob.name in TILE_GROUPS,
         '在 05 场景进入瓦片分区的编辑模式，选中一片瓦上的面、边或顶点。')
    need(len(ctx.objects_in_mode)==1,'请只编辑一个防热瓦分区。')
    mesh=bmesh.from_edit_mesh(ob.data)
    labels=tps_index(ob,mesh)
    tags={labels[v.index] for v in mesh.verts if v.select}
    need(len(tags)==1,'请在一片瓦上选择一个或多个元素。')
    value=tags.pop()
    settings(ctx).tile=value
    return value

# These switches mirror the render helpers in the four scene generators.
# Store only simple numbers and names. Never retain Blender references
# beyond the operator call or automatically write settings on file load.
_SNAPSHOTS={}

def render_switches(sc,key,n):
    if key==5:
        off=set()
        if n in (3,4,5,6,10,16,21,24,33,34,35,41,42):off={'B12','HSR'}
        if n==48:off={'S30','B12'}
        if n==8:off={'S30'}
        if n in (11,12,13,14,15,17,18,22,23,43,44,45):off={'S30','HSR'}
        for c in sc.collection.children:
            if c.name[:3] in ('S30','HSR','B12'):yield c,c.name[:3] in off
        lamp=sc.objects.get('G • skirt inspection')
        if lamp:yield lamp,n not in (10,21)
    elif key==6:
        for c in sc.collection.children:
            if c.name[:2]=='SL':yield c,n==27
            if c.name[:2]=='RV':yield c,n in (26,28,46,47)
    elif key==7:
        for ob in sc.objects:
            if ob.type!='MESH':continue
            if n==30:yield ob,ob.parent.get('component')!='coupon'
            elif n==31:yield ob,ob.parent.get('layer')!='steel'
            else:yield ob,False

def remember(sc,switches):
    r=sc.render
    return (sc.camera.name if sc.camera else None,sc.frame_current,sc.frame_subframe,
            r.resolution_x,r.resolution_y,r.resolution_percentage,
            [(isinstance(x,bpy.types.Collection),x.name,x.hide_render) for x,_ in switches])

def frame_camera(ctx,rv,sc):
    # The gallery cameras use horizontal sensor fit. Only change the
    # Workbench zoom and pan, never the photographed angle or resolution.
    region=region_window(ctx)
    w,h=max(1,region.width),max(1,region.height)
    space=ctx.area.spaces.active
    side=sum(r.width for r in ctx.area.regions if r.type=='UI' and space.show_region_ui)
    margin=side if w>ctx.area.width-side*.55 else 0
    aw=max(.38*w,w-margin)
    aspect=sc.render.resolution_x/max(sc.render.resolution_y,1)
    f=max(.044,min(.86*aw,.835*h*aspect)/w)
    rv.view_camera_zoom=50*(2*(f**.5)-2**.5)
    rv.view_camera_offset=(.25*(w-aw)/(f*w),0.)

def recall(ctx,n):
    need(1<=n<=len(SHOTS),'机位超出范围。')
    _,name,key,title=SHOTS[n-1]
    sc=scene_for(key)
    cam=sc.objects.get(name)
    need(cam is not None and cam.type=='CAMERA' and all(p in cam for p in ('width','height','frame')),
         '机位已更名或缺失，请使用原版工程。')
    sc=switch(ctx,key)
    space,rv=view(ctx)
    flags=list(render_switches(sc,key,n))
    token=(bpy.data.filepath,sc.session_uid)
    if token not in _SNAPSHOTS:_SNAPSHOTS[token]=remember(sc,flags)
    invisible=set()
    for obj,hidden in flags:
        obj.hide_render=hidden
        if hidden:
            if isinstance(obj,bpy.types.Collection):invisible.update(o.name for o in obj.all_objects if o.type=='MESH')
            elif obj.type=='MESH':invisible.add(obj.name)
    sc.camera=cam
    sc.render.resolution_x=int(cam['width'])
    sc.render.resolution_y=int(cam['height'])
    sc.render.resolution_percentage=100
    sc.frame_set(int(cam['frame']))
    ctx.view_layer.update()
    if invisible:
        # Native local view avoids writing hundreds of visibility flags
        # to the scene for a single inspection angle.
        visible=[o for o in sc.objects if o.type=='MESH' and o.name not in invisible and
                 o.visible_get(viewport=space) and not o.hide_select]
        if visible:
            set_selection(ctx,visible)
            enter_local(ctx)
            for o in visible:o.select_set(False)
            ctx.view_layer.objects.active=None
    if space.use_local_camera:space.camera=cam
    space.overlay.show_overlays=False
    rv.view_perspective='CAMERA'
    frame_camera(ctx,rv,sc)
    settings(ctx).camera=str(n)
    return title

def undo_shot(ctx):
    sc=ctx.scene
    token=(bpy.data.filepath,sc.session_uid)
    need(token in _SNAPSHOTS,'当前场景没有应用过机位。')
    object_mode(ctx)
    exit_local(ctx)
    data=_SNAPSHOTS[token]
    name,frame,sub,x,y,scale,flags=data
    if name is None or name in sc.objects:sc.camera=sc.objects.get(name) if name else None
    for is_group,n,v in flags:
        obj=sc.collection.children.get(n) if is_group else sc.objects.get(n)
        if obj is not None:obj.hide_render=v
    sc.render.resolution_x=x
    sc.render.resolution_y=y
    sc.render.resolution_percentage=scale
    sc.frame_set(frame,subframe=sub)
    ctx.view_layer.update()
    del _SNAPSHOTS[token]
    restore_view(ctx)

def current_frame(self):return min(300,max(1,bpy.context.scene.frame_current))

def move_frame(self,value):
    sc=bpy.context.scene
    if scene_num(sc) in (5,7):sc.frame_set(value)

def query_change(self,ctx):
    self.page=0
    self.group=-1

OPTIONS=[(str(n),'%02d   %s'%(n,title),'%02d   %s'%(i,name)) for n,name,i,title in SHOTS]

class S30F5_PG_guide(bpy.types.PropertyGroup):
    query:StringProperty(name='名称或编号',description='支持中文、英文、P 编号或 T 编号。多个关键词用空格分隔',
                      default='',options={'SKIP_SAVE'},update=query_change)
    stage:EnumProperty(name='级段',items=STAGES,default='ALL',options={'SKIP_SAVE'},update=query_change)
    group:IntProperty(name='总成索引',min=-1,max=len(GROUPS)-1,default=-1,options={'SKIP_SAVE'})
    frame:IntProperty(name='帧',description='查看动作中的任一时刻',min=1,max=300,
                      get=current_frame,set=move_frame,options={'SKIP_SAVE'})
    page:IntProperty(name='页码',default=0,min=0,options={'SKIP_SAVE'})
    tile:IntProperty(name='瓦片编号',default=12345,min=1,max=18350,options={'SKIP_SAVE'})
    aim:BoolProperty(name='自动定向',description='选中之后从外侧查看。关闭时保留视角',default=True,options={'SKIP_SAVE'})
    isolate:BoolProperty(name='独立查看',description='选中部件后进入局部视图，定位单片时隔离所在的分区',
                          default=True,options={'SKIP_SAVE'})
    camera:EnumProperty(name='图集机位',items=OPTIONS,default='1',options={'SKIP_SAVE'})

class S30F5_OT_navigate(bpy.types.Operator):
    bl_idname='s30f5.navigate'
    bl_label='星舰导航'
    bl_description='前往选定的部件、分区、机位或时刻'
    bl_options={'UNDO'}
    op:StringProperty(options={'SKIP_SAVE'})
    arg:IntProperty(default=0,options={'SKIP_SAVE'})
    hint:StringProperty(default='',options={'SKIP_SAVE'})

    @classmethod
    def description(cls,context,properties):
        return properties.hint or cls.bl_description

    @classmethod
    def poll(cls,context):
        return context.area is not None and context.area.type=='VIEW_3D'

    def execute(self,ctx):
        s=settings(ctx)
        a=self.arg
        try:
            action=self.op
            if action=='SCENE':
                switch(ctx,a)
                restore_view(ctx)
                s.camera=str(DEFAULTS[a])
            elif action=='FRAME':
                object_mode(ctx)
                ctx.scene.frame_set(a)
                ctx.view_layer.update()
            elif action=='PART':
                need(1<=a<=len(PARTS),'不存在这个 P 编号。')
                obj=PARTS[a-1]
                pick(ctx,[obj])
                self.report({'INFO'},obj[0]+'  '+obj[2])
            elif action=='GROUP':
                need(0<=a<len(GROUPS),'找不到这个分组。')
                chosen=pick(ctx,GROUP_MEMBERS[a])
                self.report({'INFO'},GROUPS[a][1]+'   '+str(len(chosen))+' 个网格对象')
            elif action=='WHOLE':
                switch(ctx,5)
                settings(ctx).stage='ALL'
                settings(ctx).query=''
                restore_view(ctx)
            elif action=='LOCAL':
                if ctx.space_data.local_view:exit_local(ctx)
                else:
                    need(ctx.mode=='OBJECT' and len(ctx.selected_objects)>0,'请先选择对象。')
                    objects=list(ctx.selected_objects)
                    enter_local(ctx)
                    fit(ctx,objects,False)
            elif action=='FIT':
                restore_view(ctx)
            elif action=='TILE':
                tag=a if a else s.tile
                ob,count=locate_tile(ctx,tag)
                self.report({'INFO'},'T%05d    %s    %d 个顶点'%(tag,ob.name,count))
            elif action=='READ':
                tag=read_tile(ctx)
                self.report({'INFO'},'选中瓦片   T%05d'%tag)
            elif action=='OBJECT':object_mode(ctx)
            elif action=='SHOT':
                tag=a or int(s.camera)
                label=recall(ctx,tag)
                self.report({'INFO'},'已应用 %02d   %s   /   F12 可渲染'%(tag,label))
            elif action=='RESTORE':undo_shot(ctx)
            else:raise NavigationError('未知导航命令。')
        except (ValueError,RuntimeError,ReferenceError,KeyError,IndexError,AttributeError) as exc:
            self.report({'WARNING'},str(exc))
            return {'CANCELLED'}
        ctx.area.tag_redraw()
        return {'FINISHED'}

class S30F5_OT_catalogue(bpy.types.Operator):
    bl_idname='s30f5.catalogue'
    bl_label='星舰目录'
    bl_description='按组或按页浏览'
    bl_options={'INTERNAL'}
    op:StringProperty(options={'SKIP_SAVE'})
    arg:IntProperty(default=0,options={'SKIP_SAVE'})
    def execute(self,ctx):
        s=settings(ctx)
        if self.op=='PAGE':s.page=self.arg
        elif self.op=='BAND':
            s.query=''
            s.group=self.arg
            s.page=0
        elif self.op=='CLEAR':
            s.query=''
            s.group=-1
            s.page=0
        elif self.op=='BACK':
            prev=s.group
            s.query=''
            s.group=-1
            ids=bands(s)
            s.page=ids.index(prev)//STEP if prev in ids else 0
        ctx.area.tag_redraw()
        return {'FINISHED'}

# Panel layout is split into short sections so the main commands are
# accessible even on a laptop. Draw functions never edit the project.
def go(where,label,op,arg=0,icon='NONE',tip='',pressed=False):
    cmd=where.operator('s30f5.navigate',text=label,icon=icon,depress=pressed)
    cmd.op=op
    cmd.arg=arg
    cmd.hint=tip
    return cmd

def page(where,label,mode,a=0,icon='NONE'):
    cmd=where.operator('s30f5.catalogue',text=label,icon=icon)
    cmd.op=mode
    cmd.arg=a

class F5View:
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category=TAB
    @classmethod
    def poll(cls,ctx):
        return (scene_num(ctx.scene)>0 and hasattr(ctx.window_manager,'s30f5_guide')
                and any(n in bpy.data.objects for n in ('01_Starship','25_Raptor_pair')))

class S30F5_PT_main(F5View,bpy.types.Panel):
    bl_idname='S30F5_PT_main'
    bl_label='星舰   /   第五次试飞'
    def draw(self,ctx):
        sc=ctx.scene
        key=scene_num(sc)
        layout=self.layout
        row=layout.row(align=True)
        row.scale_y=1.15
        for n,label in TITLES.items():
            go(row,label,'SCENE',n,tip='切到 %02d 场景并查看全貌'%n,pressed=key==n)
        if key in POSES:
            row=layout.row(align=True)
            for fr,label in POSES[key]:
                go(row,label,'FRAME',fr,tip='跳到第 %d 帧'%fr,pressed=sc.frame_current==fr)
            layout.prop(settings(ctx),'frame',text='帧',slider=True)
        row=layout.row(align=True)
        local=bool(ctx.space_data.local_view)
        go(row,'返回装配' if local else '隔离选择','LOCAL',icon='HIDE_OFF' if local else 'HIDE_ON',
           tip='切换原生局部视图，和数字小键盘 / 相同',pressed=local)
        go(row,'查看全貌','FIT',icon='HOME',tip='退出局部视图，回到当前场景的全貌')
        if ctx.mode=='EDIT_MESH' and ctx.edit_object and ctx.edit_object.name in TILE_GROUPS:
            go(layout,'返回物体模式','OBJECT',icon='OBJECT_DATA')
        if key!=5:return
        row=layout.row(align=True)
        s=settings(ctx)
        row.prop(s,'isolate')
        row.prop(s,'aim')
        if ctx.active_object:
            p=OBJECTS.get(ctx.active_object.name)
            if p:
                box=layout.box()
                box.label(text=p[0]+'   '+p[2],icon='MESH_DATA')
                box.label(text=GROUPS[p[1]][0]+'   /   '+GROUPS[p[1]][1])
                box.label(text='原始总装    {:,} 个三角面'.format(p[4]))
                box.label(text=' × '.join(('%.3f'%v).rstrip('0').rstrip('.') for v in p[5])+' m')
                row=box.row(align=True)
                go(row,'聚焦','PART',int(p[0][1:]))
                go(row,'选中整组','GROUP',p[1],tip=GROUPS[p[1]][1])
                page(row,'目录','BAND',p[1])

class S30F5_PT_parts(F5View,bpy.types.Panel):
    bl_idname='S30F5_PT_parts'
    bl_label='部件    /    651'
    bl_parent_id='S30F5_PT_main'
    @classmethod
    def poll(cls,ctx):return super().poll(ctx) and scene_num(ctx.scene)==5
    def draw(self,ctx):
        s=settings(ctx)
        layout=self.layout
        layout.row(align=True).prop(s,'stage',expand=True)
        row=layout.row(align=True)
        row.prop(s,'query',text='',icon='VIEWZOOM',placeholder='名称、P 编号或 T 编号')
        if s.query or s.group>=0:page(row,'','CLEAR',icon='X')
        q=s.query.strip()
        mode,num=number(q)
        if mode=='t':
            if 1<=num<=18350:go(layout,'定位  T%05d'%num,'TILE',num,icon='MESH_GRID')
            else:layout.label(text='请输入 1 到 18350。',icon='INFO')
            return
        show_groups=not q and s.group<0
        entries=bands(s) if show_groups else results(s)
        if s.group>=0 and not q:
            stage,group=GROUPS[s.group]
            row=layout.row(align=True)
            page(row,'','BACK',icon='BACK')
            go(row,group,'GROUP',s.group,icon='OUTLINER_COLLECTION',tip='选中整组网格')
        if not entries:
            layout.label(text='没有匹配项。可改选全部级段。',icon='INFO')
            return
        pages=(len(entries)+STEP-1)//STEP
        index=min(s.page,pages-1)
        count=' 组' if show_groups else ' 件'
        r=layout.row(align=True)
        x=r.row(align=True)
        x.enabled=index>0
        page(x,'','PAGE',index-1,'TRIA_LEFT')
        center=r.row()
        center.alignment='CENTER'
        center.label(text=str(len(entries))+count+'    '+str(index+1)+' / '+str(pages))
        x=r.row(align=True)
        x.enabled=index+1<pages
        page(x,'','PAGE',index+1,'TRIA_RIGHT')
        col=layout.column(align=True)
        for v in entries[STEP*index:STEP*(index+1)]:
            row=col.row(align=True)
            if show_groups:
                stage,group=GROUPS[v]
                page(row,(stage+'  ' if s.stage=='ALL' else '')+group,'BAND',v)
                go(row,'','GROUP',v,'OUTLINER_COLLECTION','选中这组的 %d 个网格'%len(GROUP_MEMBERS[v]))
            else:
                now=ctx.active_object is not None and ctx.active_object.name==v[3]
                go(row,v[0]+'   '+v[2],'PART',int(v[0][1:]),tip='  /  '.join(GROUPS[v[1]])+'\n'+v[3],pressed=now)
                if s.group<0:page(row,'','BAND',v[1],icon='OUTLINER_COLLECTION')

class S30F5_PT_tiles(F5View,bpy.types.Panel):
    bl_idname='S30F5_PT_tiles'
    bl_label='防热瓦    /    18,350'
    bl_parent_id='S30F5_PT_main'
    @classmethod
    def poll(cls,ctx):return super().poll(ctx) and scene_num(ctx.scene)==5
    def draw(self,ctx):
        layout=self.layout
        s=settings(ctx)
        n=s.tile
        ob,first,last,counts=next(z for z in ZONES if z[1]<=n<=z[2])
        row=layout.row(align=True)
        row.prop(s,'tile',text='T')
        go(row,'定位','TILE',icon='MESH_GRID',tip='进入编辑模式，选中整片防热瓦')
        row=layout.row(align=True)
        for d,icon,text in ((-1,'TRIA_LEFT','上一片'),(1,'TRIA_RIGHT','下一片')):
            cell=row.row(align=True)
            cell.enabled=1<=n+d<=18350
            go(cell,text,'TILE',n+d,icon)
        layout.label(text=OBJECTS[ob][0]+'   '+OBJECTS[ob][2]+'    '+str(n-first+1)+' / '+str(last-first+1))
        row=layout.row()
        row.enabled=ctx.mode=='EDIT_MESH'
        go(row,'从当前选区反查编号','READ',icon='EYEDROPPER',tip='选择同一片瓦上的顶点、边或面，读取该片在原模型中的 T 编号')

class S30F5_PT_shots(F5View,bpy.types.Panel):
    bl_idname='S30F5_PT_shots'
    bl_label='图集机位    /    48'
    bl_parent_id='S30F5_PT_main'
    def draw(self,ctx):
        layout=self.layout
        s=settings(ctx)
        layout.prop(s,'camera',text='')
        n=int(s.camera)
        sc=ctx.scene
        row=layout.row(align=True)
        tip='切换场景并应用机位、帧、分辨率和渲染可见性，不自动渲染或保存'
        go(row,'','SHOT',(n-2)%48+1,'TRIA_LEFT',tip)
        go(row,'应用机位','SHOT',0,'CAMERA_DATA',tip)
        go(row,'','SHOT',n%48+1,'TRIA_RIGHT',tip)
        layout.label(text='应用后可按 F12 渲染。')
        if (bpy.data.filepath,sc.session_uid) in _SNAPSHOTS:
            go(layout,'还原本场景的原始机位设置','RESTORE',icon='LOOP_BACK',
               tip='还原在本场景首次应用机位前的相机、帧、分辨率和渲染开关')

CLASSES=(S30F5_PG_guide,S30F5_OT_navigate,S30F5_OT_catalogue,S30F5_PT_main,
         S30F5_PT_parts,S30F5_PT_tiles,S30F5_PT_shots)

def unregister():
    if hasattr(bpy.types.WindowManager,'s30f5_guide'):del bpy.types.WindowManager.s30f5_guide
    for cls in reversed(CLASSES):
        base=next(b for b in (bpy.types.PropertyGroup,bpy.types.Operator,bpy.types.Panel) if issubclass(cls,b))
        old=base.bl_rna_get_subclass_py(cls.__name__)
        if old is not None and old.is_registered:bpy.utils.unregister_class(old)

def reveal_tab():
    """Reveal this guide after the sidebar's category list has been drawn."""
    if bpy.app.background:return
    ctx=bpy.context
    w=ctx.window
    if not w or scene_num(ctx.scene)==0:return
    # In the delivered Scripting layout the viewport is small. Go back to
    # the full-size Layout only after the user runs the embedded text there.
    layout=bpy.data.workspaces.get('Layout')
    editor=ctx.space_data
    internal=(editor and editor.type=='TEXT_EDITOR' and editor.text and
              editor.text.name=='01  星舰导航.py' and not editor.text.filepath)
    back=bool(internal and w.workspace.name=='Scripting' and layout and layout!=w.workspace)
    target=layout.name if back else w.workspace.name
    win=w.as_pointer()
    attempts=0

    def show():
        nonlocal attempts
        attempts+=1
        if attempts>9 or not S30F5_PG_guide.is_registered:return None
        w=next((v for v in bpy.context.window_manager.windows if v.as_pointer()==win),None)
        if not w or scene_num(w.scene)==0:return None
        if back and attempts==1 and w.workspace.name=='Scripting':
            page=bpy.data.workspaces.get(target)
            if page:w.workspace=page
            return .18
        if w.workspace.name!=target:return None
        a=max((area for area in w.screen.areas if area.type=='VIEW_3D'),
              key=lambda item:item.width*item.height,default=None)
        if not a:return None
        space=a.spaces.active
        region=next((r for r in a.regions if r.type=='WINDOW'),None)
        ui=next((r for r in a.regions if r.type=='UI'),None)
        if not (region and ui):return None
        if not space.show_region_ui:
            space.show_region_ui=True
            a.tag_redraw()
            return .3
        if ui.width<80:return .16
        if ui.active_panel_category!=TAB:
            try:ui.active_panel_category=TAB
            except (AttributeError,RuntimeError,TypeError):pass
            a.tag_redraw()
            return .16
        rv=space.region_3d
        # Only re-centre the unmodified startup view when the panel opens.
        if (rv and not space.local_view and not space.region_quadviews and
                rv.view_perspective=='ORTHO' and abs(rv.view_distance-93.4)<.001 and
                (rv.view_location-Vector((0,0,60.45))).length<.002 and
                w.scene.name.startswith('05') and w.scene.frame_current==1):
            with bpy.context.temp_override(window=w,area=a,region=region):
                if bpy.context.mode=='OBJECT':
                    meshes=[o for o in w.scene.objects if o.type=='MESH' and o.visible_get(viewport=space)]
                    if meshes:fit(bpy.context,meshes,False)
        a.tag_redraw()
        return None
    bpy.app.timers.register(show,first_interval=.08)

def register():
    old=bpy.types.PropertyGroup.bl_rna_get_subclass_py('S30F5_PG_guide')
    if old is not None:_SNAPSHOTS.update(getattr(old,'_snapshots',{}))
    unregister()
    for cls in CLASSES:bpy.utils.register_class(cls)
    S30F5_PG_guide._snapshots=_SNAPSHOTS
    bpy.types.WindowManager.s30f5_guide=PointerProperty(type=S30F5_PG_guide,options={'SKIP_SAVE'})
    reveal_tab()
    print('星舰导航已就绪。三维视图 → N → 星舰。')

if __name__=='__main__':register()
