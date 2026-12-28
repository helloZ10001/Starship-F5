"""发射场导航   /   S30 + B12     •     Flight 5

鼠标放在此文本内按 Alt + P，即可回到布局，打开右侧「发射场」。
进入「捕获」，点击「接触」，再选「销与轨面」近看承托位置。
试用「跟拍」时按空格播放，按 F12 可看当前帧的灯光和体积效果。
按「全景」离开局部视图。按「还原」恢复本场景首次切换前的机位。
画面和读数仅描述此模型。时间帧不代表真实飞行时序。

Run by hand from the Blender Text Editor. The panel belongs to this
session. No file loading handlers, automatic renders, saving or installation.
"""
import bpy
from math import sin,cos,radians,degrees,hypot
from mathutils import Vector
from bpy.props import IntProperty,StringProperty,EnumProperty,BoolProperty,PointerProperty

TAB='发射场'
FILM='Orbit   /   返场跟拍'
TITLES={12:'整箭',13:'捕获',14:'暮色',15:'返场'}
DEFAULTS={12:1,13:10,14:17,15:20}
STILLS=(
    ('A01_Stack','飞船、助推器与发射塔',12),
    ('A02_Windward','迎风面',12),
    ('A03_Swing_arm','飞船快拆服务臂',12),
    ('A04_Table','环形发射台',12),
    ('A05_Aerial','场坪俯视',12),
    ('A06_Access','快拆插头脱离',12),
    ('A07_Crown','塔顶与双臂',12),
    ('A08_Aperture','台下仰视 33 台猛禽',12),
    ('A09_Pivot','服务臂转轴',12),
    ('R01_Catch','捕获后的 B12',13),
    ('R02_Horizon','海岸日出',13),
    ('R03_Contact','单侧捕获销与轨面',13),
    ('R04_Arms','双臂承托',13),
    ('R05_Underneath','返场后仰视',13),
    ('R06_Guides','滑架与支点',13),
    ('R07_Overhead','回收俯视',13),
    ('N01_Twilight','暮色全景',14),
    ('N02_Service','背风面工作灯',14),
    ('N03_After_dark','夜间场坪',14),
    ('F01_Arrival','返场点火与近地水雾',15),
    ('F02_Glow','三台中心发动机',15),
    ('F03_Engagement','捕获前的助推器',15),
    ('F04_Wake','从高处看导流与水雾',15),
    ('F05_Thrusters','点火仰视',15),
)
STARTS=((1,'就位'),(46,'滑开'),(112,'让开'),(144,'回转'),(194,'对准'),(226,'复位'))
RETURNS=((1,'接近'),(32,'合拢'),(105,'就绪'),(132,'接触'),(159,'承托'),(226,'下移'))
_SNAPSHOTS={}
VIEW_ITEMS=[(str(i),name[:3]+'  '+title,str(key)+'  /  '+name)
            for i,(name,title,key) in enumerate(STILLS,1)]

class NavigationError(ValueError):
    pass

def need(ok,text):
    if not ok:raise NavigationError(text)

def settings(ctx):return ctx.window_manager.padf5_guide

def scene_num(sc):
    return int(sc.name[:2]) if sc and sc.name[:2] in ('12','13','14','15') else 0

def scene_for(key):
    sc=next((s for s in bpy.data.scenes if scene_num(s)==key and STILLS[DEFAULTS[key]-1][0] in s.objects),None)
    need(sc is not None,'需要打开完整的 Starbase_F5.blend。')
    return sc

def single(sc,name):
    # The second instance of the same mechanism has Blender's numeric suffix.
    for key in (name,name+'.001',name+'.002'):
        ob=sc.objects.get(key)
        if ob is not None:return ob
    raise NavigationError('未找到 '+name)

def readout(sc):
    yoke=single(sc,'C   /   Traveling carriage')
    right=single(sc,'Arm R   /   Yaw')
    if scene_num(sc) in (12,14):
        ship=single(sc,'S30 QD   /   Slide')
        plug=single(sc,'B12 QD   /   Slide')
        d=hypot(ship.location.x+11.46,ship.location.y+31.13)-4.949
        return (max(0.,d),max(0.,plug.location.y-5.361),degrees(right.rotation_euler.z))
    body=single(sc,'B12   /   Approach datum')
    gap=body.matrix_world.translation.z+67.039-yoke.matrix_world.translation.z
    return (0. if abs(gap)<.0001 else gap,yoke.matrix_world.translation.z,degrees(right.rotation_euler.z))

def object_mode(ctx):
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

def direction(az,el):
    a=radians(az)
    e=radians(el)
    return Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e))).to_track_quat('Z','Y')

def overview(ctx,sc):
    space,_=view(ctx)
    space.overlay.show_overlays=False
    corners=[Vector((x,y,z)) for x in (-12,12) for y in (-12,41) for z in (0,147)]
    q=direction(-115,9.72) if scene_num(sc) in (12,14) else direction(95,6.2)
    frame_bounds(ctx,corners,q)

def home(ctx,key):
    sc=switch(ctx,key)
    overview(ctx,sc)
    settings(ctx).camera=str(DEFAULTS[key])

def frame_camera(ctx,rv,sc):
    # The gallery cameras use horizontal sensor fit. Only change the
    # viewport zoom and pan, never the photographed angle or resolution.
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

# Labels map to the prefixes of the real objects, including the recovered
# booster's object-level material overrides. No visibility flags are saved.
def group(letter,start,end):
    return tuple(letter+str(i).zfill(2) for i in range(start,end+1))

PARTS=(
    ('飞船快拆',('S25','U08','U09','U10','U14','U15'),(116,18)),
    ('助推器快拆',('B33','U11','U12','U13','U16'),(64,19)),
    ('销与轨面',('B21','B23','A05','A06','A07'),(64,12)),
    ('双臂',group('A',1,11),(20,46)),
    ('滑架与缆',group('C',1,5)+('T21',),(-97,22)),
    ('液压缸',('A03','A04','A10','A11'),(24,53)),
    ('环形台',group('M',1,13)+('M18','M19','M20','M21'),(-38,32)),
    ('支座',('M11','M12','M13'),(37,56)),
    ('导流板',('M14','M15','M16','M17'),(-22,53)),
    ('旋臂',('U01','U02','U03','U04','U05','U06','U07','U08','U09','U10','U14','U15'),(45,42)),
    ('塔顶',('T19','T20','T21','T22'),(-142,24)),
    ('楼梯段',('T08','T09','T10','T12','T13','T14'),(-112,22)),
    ('S30',('ship',),(132,22)),
    ('分离环',('ring',),(34,36)),
    ('B12',('booster',),(-115,23)),
)
def group_members(sc,i,level):
    if i>=12:
        root=next((o for o in sc.objects if o.get('component')==PARTS[i][1][0]),None)
        return [o for o in root.children_recursive if o.type=='MESH' and o.visible_get()] if root else []
    codes=set(PARTS[i][1])
    objects=[]
    for ob in sc.objects:
        if ob.type!='MESH':continue
        name=ob.name.removeprefix('R • ')
        if name[:3] not in codes or not name[3:].startswith('   '):continue
        if i==11 and not name.endswith('%02d'%level):continue
        objects.append(ob)
    return objects

def focus(ctx,i):
    key=scene_num(ctx.scene)
    if i in (0,1,12,13) and key in (13,15):key=12
    if i==2 and key in (12,14):key=13
    sc=switch(ctx,key)
    s=settings(ctx)
    objects=group_members(sc,i,s.level)
    need(objects,'请检查发射场的网格对象是否已被改名。')
    set_selection(ctx,objects)
    if s.isolate:enter_local(ctx)
    ctx.space_data.overlay.show_overlays=s.outline
    q=direction(*PARTS[i][2])
    if i in (12,14):
        from mathutils import Quaternion
        q=q@Quaternion((0,0,1),radians(68))
    if i==2:
        # Frame one support. Keep the pad below the entire modelled descent.
        z=single(sc,'C   /   Traveling carriage').matrix_world.translation.z
        gap=readout(sc)[0]
        target=Vector((4.883,0.,z))
        corners=[target+Vector((dx,dy,dz)) for dx in (-1.12,1.12) for dy in (-1.0,1.0)
                 for dz in (-.72,.93+max(0.,gap))]
    else:
        corners=[o.matrix_world@Vector(p) for o in objects for p in o.bound_box]
    frame_bounds(ctx,corners,q)
    return len(objects)

def coast(sc):
    return [o for o in sc.objects if o.name.startswith(('L01   ','L02   ','L03   '))]

def toggle_coast(ctx):
    exit_local(ctx)
    objects=coast(ctx.scene)
    need(objects,'没有找到海岸和水面网格。')
    hide=not all(o.hide_get() for o in objects)
    for ob in objects:ob.hide_set(hide)
    ctx.view_layer.update()

def token(sc):return (bpy.data.filepath,sc.session_uid)
def capture(sc):
    r=sc.render
    return (sc.camera.name if sc.camera else None,sc.frame_current,sc.frame_subframe,
            r.resolution_x,r.resolution_y,r.resolution_percentage)

def apply_camera(ctx,n):
    film=n==0
    if film:
        key=15
        name=FILM
        pos=ctx.scene.frame_current if scene_num(ctx.scene) in (13,15) else 1
    else:
        need(1<=n<=24,'无此机位。')
        name,title,key=STILLS[n-1]
    sc=scene_for(key)
    cam=sc.objects.get(name)
    need(cam is not None and cam.type=='CAMERA','未找到所选相机。')
    sc=switch(ctx,key)
    space,rv=view(ctx)
    _SNAPSHOTS.setdefault(token(sc),capture(sc))
    sc.camera=cam
    r=sc.render
    r.resolution_x=1080 if film else int(cam['width'])
    r.resolution_y=1920 if film else int(cam['height'])
    r.resolution_percentage=100
    sc.frame_set(pos if film else int(cam['frame']))
    ctx.view_layer.update()
    if space.use_local_camera:space.camera=cam
    space.overlay.show_overlays=False
    rv.view_perspective='CAMERA'
    frame_camera(ctx,rv,sc)
    if not film:settings(ctx).camera=str(n)

def restore(ctx):
    sc=ctx.scene
    key=token(sc)
    need(key in _SNAPSHOTS,'本场景还没有切换过相机。')
    object_mode(ctx)
    exit_local(ctx)
    before=_SNAPSHOTS[key]
    name,fr,sub,w,h,p=before
    if name is None or name in sc.objects:sc.camera=sc.objects.get(name) if name else None
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=p
    sc.frame_set(fr,subframe=sub)
    ctx.view_layer.update()
    del _SNAPSHOTS[key]
    overview(ctx,sc)

def pos(self):return min(240,max(1,bpy.context.scene.frame_current))
def seek(self,value):
    sc=bpy.context.scene
    if scene_num(sc):sc.frame_set(value)

class PADF5_PG_guide(bpy.types.PropertyGroup):
    frame:IntProperty(name='帧',min=1,max=240,get=pos,set=seek,options={'SKIP_SAVE'})
    camera:EnumProperty(name='图集机位',items=VIEW_ITEMS,default='1',options={'SKIP_SAVE'})
    level:IntProperty(name='楼梯段号',min=1,max=24,default=13,options={'SKIP_SAVE'})
    isolate:BoolProperty(name='局部查看',description='使用原生局部视图，只显示该组网格',default=True,options={'SKIP_SAVE'})
    outline:BoolProperty(name='显示叠加',description='定位一组网格时显示选择轮廓和坐标辅助',default=False,options={'SKIP_SAVE'})

class PADF5_OT_control(bpy.types.Operator):
    bl_idname='padf5.control'
    bl_label='发射场'
    bl_description='查看场景、动作或机械部件'
    bl_options={'INTERNAL'}
    mode:StringProperty(options={'SKIP_SAVE'})
    index:IntProperty(options={'SKIP_SAVE'})
    tip:StringProperty(options={'SKIP_SAVE'})
    @classmethod
    def description(cls,ctx,props):return props.tip or cls.bl_description

    @classmethod
    def poll(cls,ctx):
        return ctx.area and ctx.area.type=='VIEW_3D' and scene_num(ctx.scene)>0

    def execute(self,ctx):
        try:
            i=self.index
            m=self.mode
            object_mode(ctx)
            view(ctx)
            if m=='HOME':home(ctx,i or scene_num(ctx.scene))
            elif m=='JUMP':ctx.scene.frame_set(min(240,max(1,i)))
            elif m=='PART':
                n=focus(ctx,i)
                self.report({'INFO'},PARTS[i][0]+'  /  '+str(n)+' 个网格')
            elif m=='SHOT':apply_camera(ctx,i or int(settings(ctx).camera))
            elif m=='ORBIT':apply_camera(ctx,0)
            elif m=='RESTORE':restore(ctx)
            elif m=='COAST':toggle_coast(ctx)
            elif m=='EXIT':exit_local(ctx)
            else:raise NavigationError('未找到此命令。')
        except (ValueError,RuntimeError,ReferenceError,IndexError,KeyError,AttributeError) as e:
            self.report({'WARNING'},str(e))
            return {'CANCELLED'}
        ctx.area.tag_redraw()
        return {'FINISHED'}

def button(where,text,mode,i=0,icon='NONE',tip='',on=False):
    b=where.operator('padf5.control',text=text,icon=icon,depress=on)
    b.mode=mode
    b.index=i
    b.tip=tip

class PADF5_PT_overview(bpy.types.Panel):
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category=TAB
    bl_label='星舰   /   发射场'
    @classmethod
    def poll(cls,ctx):
        return (hasattr(ctx.window_manager,'padf5_guide') and scene_num(ctx.scene)>0 and
                STILLS[DEFAULTS[scene_num(ctx.scene)]-1][0] in ctx.scene.objects)

    def draw(self,ctx):
        ui=self.layout
        sc=ctx.scene
        key=scene_num(sc)
        launch=key in (12,14)
        s=settings(ctx)
        row=ui.row(align=True)
        row.scale_y=1.2
        for k,t in TITLES.items():
            button(row,t,'HOME',k,tip='显示 '+str(k)+' 号场景全貌',on=k==key)
        moments=STARTS if launch else RETURNS
        for j in (0,3):
            row=ui.row(align=True)
            for fr,t in moments[j:j+3]:
                button(row,t,'JUMP',fr,tip='第 %d 帧'%fr,on=sc.frame_current==fr)
        row=ui.row(align=True)
        button(row,'','JUMP',sc.frame_current-1,'TRIA_LEFT','上一帧')
        row.prop(s,'frame',text='帧',slider=True)
        button(row,'','JUMP',sc.frame_current+1,'TRIA_RIGHT','下一帧')
        box=ui.box()
        box.scale_y=.87
        try:
            a,b,c=readout(sc)
            if launch:
                box.label(text='飞船插头退距      %.3f m'%a)
                box.label(text='助推器插头退距   %.3f m'%b)
            else:
                box.label(text='销与轨面竖差      %.3f m'%a)
                box.label(text='滑架基准高度      %.3f m'%b)
            box.label(text='单侧臂张角          %.2f°'%abs(c))
        except (ReferenceError,NavigationError):
            box.label(text='请检查原始机构名称。')
        row=ui.row(align=True)
        button(row,'全景','HOME',0,'HOME','退出局部视图并查看全貌')
        if ctx.space_data.local_view:
            button(row,'周围结构','EXIT',0,'HIDE_OFF','退出局部视图')
        button(row,'跟拍','ORBIT',0,'CAMERA_DATA','转到 15 场景的竖屏相机。空格播放，F12 可看烟焰')
        if key==15:ui.label(text='烟焰与水雾可在渲染中查看。')
        ui.separator()
        row=ui.row(align=True)
        for i in (12,13,14):
            tip='在发射场中选中当前级段'
            if not launch and i<14:tip='切到整箭场景，选中此级段'
            button(row,PARTS[i][0],'PART',i,tip=tip)
        sea=sc.objects.get('L01   Gulf and waterways')
        button(row,'海岸','COAST',tip='显示或隐藏场景中的海面、滩涂和植被。只影响实体预览',
               on=bool(sea and not sea.hide_get()))
        ui.label(text='活动机构及细节',icon='OBJECT_DATA')
        for j in range(0,12,3):
            row=ui.row(align=True)
            for i in range(j,j+3):
                title=PARTS[i][0]
                suffix='。切到捕获场景' if i==2 and launch else '。切到整箭场景' if i in (0,1) and not launch else ''
                button(row,title,'PART',i,tip='定位并选中'+title+suffix)
        row=ui.row(align=True)
        row.prop(s,'level',text='楼梯段号',slider=True)
        button(row,'查看此段','PART',11,'VIEWZOOM','按楼层选择塔架及台阶')
        row=ui.row(align=True)
        row.prop(s,'isolate')
        row.prop(s,'outline')
        ui.separator()
        ui.label(text='静帧图集   /   24',icon='IMAGE_DATA')
        ui.prop(s,'camera',text='')
        n=int(s.camera)
        row=ui.row(align=True)
        hint='切换场景、机位、帧号和出图尺寸。可按 F12 渲染'
        button(row,'','SHOT',(n-2)%24+1,'TRIA_LEFT',hint)
        button(row,'应用机位','SHOT',0,'CAMERA_DATA',hint)
        button(row,'','SHOT',n%24+1,'TRIA_RIGHT',hint)
        if token(sc) in _SNAPSHOTS:
            button(ui,'还原本场景原机位','RESTORE',0,'LOOP_BACK','还原初次切换机位前的相机、时间帧和分辨率')
        ui.label(text='显示模型读数，非飞行数据。')

CLASSES=(PADF5_PG_guide,PADF5_OT_control,PADF5_PT_overview)

def unregister():
    if hasattr(bpy.types.WindowManager,'padf5_guide'):del bpy.types.WindowManager.padf5_guide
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
              editor.text.name=='01  发射场导航.py' and not editor.text.filepath)
    back=bool(internal and w.workspace.name=='Scripting' and layout and layout!=w.workspace)
    target=layout.name if back else w.workspace.name
    win=w.as_pointer()
    attempts=0

    def show():
        nonlocal attempts
        attempts+=1
        if attempts>9 or not PADF5_PG_guide.is_registered:return None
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
                rv.view_perspective=='ORTHO' and abs(rv.view_distance-226.)<.001 and
                (rv.view_location-Vector((0,14,71))).length<.002 and
                w.scene.name.startswith('12') and w.scene.frame_current==1):
            with bpy.context.temp_override(window=w,area=a,region=region):
                if bpy.context.mode=='OBJECT':
                    overview(bpy.context,w.scene)
        a.tag_redraw()
        return None
    bpy.app.timers.register(show,first_interval=.08)

def register():
    old=bpy.types.PropertyGroup.bl_rna_get_subclass_py('PADF5_PG_guide')
    if old is not None:_SNAPSHOTS.update(getattr(old,'_snapshots',{}))
    unregister()
    for cls in CLASSES:bpy.utils.register_class(cls)
    PADF5_PG_guide._snapshots=_SNAPSHOTS
    bpy.types.WindowManager.padf5_guide=PointerProperty(type=PADF5_PG_guide,options={'SKIP_SAVE'})
    reveal_tab()
    print('发射场导航已就绪。三维视图 → N → 发射场。')

if __name__=='__main__':register()

