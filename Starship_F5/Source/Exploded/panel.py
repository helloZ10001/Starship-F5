"""拆解导航    /    S30 + B12    •    8 组模型

将鼠标放在这段文字上，按 Alt + P，即可在布局的「拆解」面板中查看各组。
1 合拢  ·  75 半展开  ·  150 展开  ·  300 复位。按空格播放。按小键盘 0 切换相机。
点层名选中一层，点放大镜单独看这一层。点「对位线」控制虚线。
可输入总装中的 P 编号，点「定位」跳到对应的拆解模型。

Run this optional guide by hand. There are no startup handlers or automatic saves.
Layer and guide switches affect the viewport and rendering. Use a working copy.
"""
import bpy
from mathutils import Vector
from bpy.props import IntProperty,StringProperty,BoolProperty,PointerProperty

TAB='拆解'
TITLES=('海平面型','真空型','飞船尾舱','助推器尾舱','左前翼','左后翼','栅格舵','分离环')

def need(ok,msg):
    if not ok:raise ValueError(msg)

def key(sc):
    return int(sc.name[1:3]) if sc and sc.name[:3] in ['E%02d'%v for v in range(1,9)] else 0

def scene_for(k):
    sc=next((s for s in bpy.data.scenes if key(s)==k and s.get('base_offset') is not None),None)
    need(sc is not None,'请使用原始拆解工程。')
    return sc

def layer_data(sc):
    return sorted((c for c in sc.collection.children if c.name[8:10].isdigit() and
                   int(c.name[8:10]) in range(1,9)),key=lambda v:v.name)

def helpers(sc):
    return next(c for c in sc.collection.children if c.get('guides'))

def controller(ctx):
    return ctx.window_manager.viewf5_options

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

def frame_camera(ctx,rv,sc):
    # The study cameras use horizontal sensor fit. Only change the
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


def overview(ctx,k=0,seek=0):
    sc=switch(ctx,k or key(ctx.scene))
    space,rv=view(ctx)
    space.overlay.show_overlays=False
    if seek:sc.frame_set(seek)
    ctx.view_layer.update()
    cam=sc.camera
    need(cam is not None,'相机已被删除。')
    space.camera=cam
    rv.view_rotation=cam.matrix_world.to_quaternion()
    rv.view_location=cam.matrix_world@Vector((0,0,-135.))
    rv.view_distance=cam.data.ortho_scale*.93
    rv.view_perspective='CAMERA'
    frame_camera(ctx,rv,sc)

def visible(g,show):
    g.hide_render=not show
    for ob in g.objects:
        if ob.type!='EMPTY':ob.hide_set(not show)

def stage(ctx,i):
    groups=layer_data(ctx.scene)
    need(1<=i<=len(groups),'该层不存在。')
    return groups[i-1]

def timed(ctx,f):
    # Return to the tracking camera before changing the pose of an isolated
    # part, avoiding a moving target leaving the local view.
    if ctx.space_data.local_view:overview(ctx)
    ctx.scene.frame_set(f)
    ctx.view_layer.update()

def pick(ctx,group,only,objects=None):
    sc=ctx.scene
    exit_local(ctx)
    visible(group,True)
    ctx.view_layer.update()
    batch=objects if objects is not None else [o for o in group.objects if o.type=='MESH']
    set_selection(ctx,batch)
    if only:
        enter_local(ctx)
        space,rv=view(ctx)
        space.overlay.show_overlays=controller(ctx).outline
        q=sc.camera.matrix_world.to_quaternion()
        frame_bounds(ctx,[o.matrix_world@Vector(c) for o in batch for c in o.bound_box],q)
    return len(batch)

def by_number(ctx,number):
    pid='P%03d'%number
    keys=[key(ctx.scene)]+list(range(1,9))
    for k in dict.fromkeys(keys):
        sc=scene_for(k)
        item=next((ob for ob in sc.objects if ob.get('part_id')==pid),None)
        if not item:continue
        switch(ctx,k)
        g=stage(ctx,int(item.parent['layer']))
        pick(ctx,g,True,[item])
        controller(ctx).part=number
        return item
    raise ValueError(pid+' 未列入拆解模型。可在总工程中定位。')

def current(self):return min(300,max(1,bpy.context.scene.frame_current))
def change(self,value):
    if key(bpy.context.scene):bpy.context.scene.frame_set(value)

class VIEWF5_PG_options(bpy.types.PropertyGroup):
    part:IntProperty(name='部件编号',min=1,max=651,default=128,options={'SKIP_SAVE'})
    scene_frame:IntProperty(name='帧',min=1,max=300,get=current,set=change,options={'SKIP_SAVE'})
    outline:BoolProperty(name='局部叠加层',default=False,options={'SKIP_SAVE'})

class VIEWF5_OT_action(bpy.types.Operator):
    bl_idname='viewf5.action'
    bl_label='拆解研究'
    bl_description='查看可动拆解部件'
    bl_options={'INTERNAL'}
    mode:StringProperty(options={'SKIP_SAVE'})
    index:IntProperty(options={'SKIP_SAVE'})
    tip:StringProperty(options={'SKIP_SAVE'})
    @classmethod
    def description(cls,ctx,props):return props.tip or cls.bl_description
    @classmethod
    def poll(cls,ctx):
        return ctx.area and ctx.area.type=='VIEW_3D' and key(ctx.scene)>0
    def execute(self,ctx):
        try:
            object_mode(ctx)
            view(ctx)
            sc=ctx.scene
            m,i=self.mode,self.index
            if m=='HOME':overview(ctx,i)
            elif m=='FRAME':timed(ctx,i)
            elif m=='LINES':
                exit_local(ctx)
                c=helpers(sc)
                visible(c,c.hide_render)
            elif m=='TOGGLE':
                exit_local(ctx)
                c=stage(ctx,i)
                visible(c,c.hide_render)
            elif m=='ALL':
                exit_local(ctx)
                for c in layer_data(sc):visible(c,True)
                visible(helpers(sc),True)
                overview(ctx)
            elif m in ('PICK','ONLY'):
                c=stage(ctx,i)
                count=pick(ctx,c,m=='ONLY')
                self.report({'INFO'},c.name+'   /   '+str(count)+' 个对象')
            elif m=='LOOKUP':
                ob=by_number(ctx,i or controller(ctx).part)
                self.report({'INFO'},ob.name)
            elif m=='EXIT':exit_local(ctx)
            else:raise ValueError('未识别此操作。')
            ctx.area.tag_redraw()
            return {'FINISHED'}
        except (ValueError,RuntimeError,ReferenceError,AttributeError,IndexError,StopIteration,KeyError) as ex:
            self.report({'WARNING'},str(ex) or '找不到需要的集合。')
            return {'CANCELLED'}

def button(where,text,mode,i=0,icon='NONE',tip='',on=False):
    b=where.operator('viewf5.action',text=text,icon=icon,depress=on)
    b.mode=mode
    b.index=i
    b.tip=tip

class VIEWF5_PT_view(bpy.types.Panel):
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category=TAB
    bl_label='星舰   /   部件拆解'
    @classmethod
    def poll(cls,ctx):
        return (hasattr(ctx.window_manager,'viewf5_options') and key(ctx.scene)>0 and
                ctx.scene.get('base_offset') is not None)

    def draw(self,ctx):
        ui=self.layout
        s=controller(ctx)
        sc=ctx.scene
        k=key(sc)
        for a in (1,5):
            row=ui.row(align=True)
            row.scale_y=1.1
            for i in range(a,a+4):
                button(row,TITLES[i-1],'HOME',i,tip='切换至 E%02d'%i,on=k==i)
        ui.label(text=sc.name)
        row=ui.row(align=True)
        for f,t in ((1,'合拢'),(75,'分层'),(150,'展开'),(300,'复位')):
            button(row,t,'FRAME',f,tip='第 %d 帧'%f,on=f==sc.frame_current)
        row=ui.row(align=True)
        local=ctx.space_data.local_view
        row.enabled=not bool(local)
        row.prop(s,'scene_frame',slider=True,text='帧')
        row=ui.row(align=True)
        button(row,'全景','HOME',0,'HOME','退出局部视图并回到画面中央')
        if local:button(row,'周围','EXIT',0,'HIDE_OFF','退出局部视图')
        guides=next((c for c in sc.collection.children if c.get('guides')),None)
        if guides:button(row,'对位线','LINES',tip='显示或隐藏对位虚线，同时应用于渲染',on=not guides.hide_render)
        button(row,'全部显示','ALL',tip='恢复本场景各层和对位虚线的可见性')
        ui.separator()
        for j,c in enumerate(layer_data(sc),1):
            row=ui.row(align=True)
            tip='显示或隐藏此层，同时应用于渲染'
            button(row,'','TOGGLE',j,'HIDE_ON' if c.hide_render else 'HIDE_OFF',tip)
            button(row,c.name[8:],'PICK',j,tip='显示并选中整层')
            button(row,'','ONLY',j,'VIEWZOOM','仅查看这一层')
        ui.separator()
        row=ui.row(align=True)
        row.prop(s,'part',text='P')
        button(row,'定位','LOOKUP',0,'VIEWZOOM','从 502 个部件编号中检索。优先当前场景')
        row=ui.row()
        row.prop(s,'outline')
        ob=ctx.active_object
        if ob is not None and ob.get('part_id') and ob.name in sc.objects:
            ui.label(text=ob.get('part_id')+'   '+ob.get('label',''),icon='MESH_DATA')
        ui.label(text='当前场景   '+str(sc['part_count'])+' 个网格')
        ui.label(text='时间轴  1 – 300    /    30 fps')

CLASSES=(VIEWF5_PG_options,VIEWF5_OT_action,VIEWF5_PT_view)

def unregister():
    if hasattr(bpy.types.WindowManager,'viewf5_options'):del bpy.types.WindowManager.viewf5_options
    for cls in reversed(CLASSES):
        base=next(b for b in (bpy.types.PropertyGroup,bpy.types.Operator,bpy.types.Panel) if issubclass(cls,b))
        old=base.bl_rna_get_subclass_py(cls.__name__)
        if old is not None and old.is_registered:bpy.utils.unregister_class(old)

def reveal_tab():
    """Reveal this guide after the sidebar's category list has been drawn."""
    if bpy.app.background:return
    ctx=bpy.context
    w=ctx.window
    if not w or key(ctx.scene)==0:return
    # In the delivered Scripting layout the viewport is small. Go back to
    # the full-size Layout only after the user runs the embedded text there.
    layout=bpy.data.workspaces.get('Layout')
    editor=ctx.space_data
    internal=(editor and editor.type=='TEXT_EDITOR' and editor.text and
              editor.text.name=='01  拆解导航.py' and not editor.text.filepath)
    back=bool(internal and w.workspace.name=='Scripting' and layout and layout!=w.workspace)
    target=layout.name if back else w.workspace.name
    win=w.as_pointer()
    attempts=0

    def show():
        nonlocal attempts
        attempts+=1
        if attempts>9 or not VIEWF5_PG_options.is_registered:return None
        w=next((v for v in bpy.context.window_manager.windows if v.as_pointer()==win),None)
        if not w or key(w.scene)==0:return None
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
        if (rv and not space.local_view and not space.region_quadviews and
                rv.view_perspective=='CAMERA'):
            with bpy.context.temp_override(window=w,area=a,region=region):
                frame_camera(bpy.context,rv,w.scene)
        a.tag_redraw()
        return None
    bpy.app.timers.register(show,first_interval=.08)

def register():
    unregister()
    for cls in CLASSES:bpy.utils.register_class(cls)
    bpy.types.WindowManager.viewf5_options=PointerProperty(type=VIEWF5_PG_options,options={'SKIP_SAVE'})
    reveal_tab()
    print('拆解导航已就绪。三维视图 → N → 拆解。')

if __name__=='__main__':register()
