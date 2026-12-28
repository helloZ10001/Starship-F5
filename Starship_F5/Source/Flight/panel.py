"""飞行导航   /   第五次试飞构型

在这段文字内按 Alt + P，布局工作区的 N 面板将显示「飞行」。
点镜头名跳至原图帧。空格播放，按数字小键盘 0 切换机位与自由视角。
按 F12 查看地球和发光效果。三个场景的显示和渲染开关各自独立。
单击 P 编号旁的定位图标可单独观察主工程中的对应部件。

This optional, session-only panel installs no startup hooks.
The shot list, cameras, materials and keyframes work without the script.
"""
import bpy
from mathutils import Vector
from bpy.props import IntProperty,StringProperty,PointerProperty
TAB='飞行'
STAGES={16:'热分离',17:'滑行',18:'再入'}
FALLBACK={16:263,17:38,18:263}

def key(sc):
    if sc and sc.get('stage') in STAGES and 'Flight F5' in sc:return int(sc['stage'])
    return 0

def need(ok,msg):
    if not ok:raise ValueError(msg)

def scene_for(k):
    sc=next((s for s in bpy.data.scenes if key(s)==k),None)
    need(sc is not None,'飞行场景不存在。')
    return sc

def cameras(sc):
    return sorted((x for x in sc.objects if x.type=='CAMERA' and 'plate' in x),key=lambda x:x['plate'])

def optics(sc):
    return [c for c in sc.collection.children if c.get('optical_layer')]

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
    # The flight cameras use horizontal sensor fit. Only change the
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


def camera_view(ctx,k,f=0,seek=False):
    sc=switch(ctx,k)
    space,rv=view(ctx)
    if seek:sc.use_preview_range=False
    if f:sc.frame_set(f)
    ctx.view_layer.update()
    cam=sc.camera
    need(cam is not None,'当前机位已被删除。')
    space.overlay.show_overlays=False
    space.use_local_camera=False
    space.camera=cam
    rv.view_rotation=cam.matrix_world.to_quaternion()
    rv.view_distance=cam.get('focus_span',50.)
    rv.view_location=cam.matrix_world@Vector((0,0,-cam.get('focus_span',50.)))
    rv.view_perspective='CAMERA'
    frame_camera(ctx,rv,sc)

def part(ctx,index):
    code='P%03d'%index
    exit_local(ctx)
    def get(sc):return next((ob for ob in sc.objects if ob.get('P_id')==code),None)
    ob=get(ctx.scene)
    if not ob:ob=get(switch(ctx,16))
    need(ob is not None,'找不到 '+code)
    set_selection(ctx,[ob])
    enter_local(ctx)
    corners=[ob.matrix_world@Vector(x) for x in ob.bound_box]
    frame_bounds(ctx,corners,ctx.scene.camera.matrix_world.to_quaternion())
    return ob

def set_visible(c,show):
    c.hide_viewport=not show
    c.hide_render=not show

def current(self):return min(300,max(1,bpy.context.scene.frame_current))
def change(self,value):
    if key(bpy.context.scene):bpy.context.scene.frame_set(value)

class SKYF5_PG_options(bpy.types.PropertyGroup):
    part:IntProperty(name='部件编号',min=1,max=651,default=128,options={'SKIP_SAVE'})
    scene_frame:IntProperty(name='帧',min=1,max=300,get=current,set=change,options={'SKIP_SAVE'})

class SKYF5_OT_action(bpy.types.Operator):
    bl_idname='skyf5.action'
    bl_label='飞行场景'
    bl_description='查看星舰飞行机位'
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
            if m=='STAGE':camera_view(ctx,i,FALLBACK[i],True)
            elif m=='CAM':camera_view(ctx,key(sc),i,True)
            elif m=='RETURN':camera_view(ctx,key(sc))
            elif m=='RANGE':
                cam=sc.camera
                need(cam and 'first' in cam,'请切换到已有机位。')
                if sc.use_preview_range:sc.use_preview_range=False
                else:
                    sc.use_preview_range=True
                    sc.frame_preview_start=cam['first']
                    sc.frame_preview_end=cam['last']
            elif m=='EFFECT':
                exit_local(ctx)
                layer=optics(sc)[i]
                set_visible(layer,layer.hide_render or layer.hide_viewport)
                ctx.view_layer.update()
            elif m=='RESET':
                for layer in optics(sc):set_visible(layer,True)
                sc.render.film_transparent=False
                sc.render.use_compositing=True
                sc.view_settings.exposure=sc['base_ev']
                camera_view(ctx,key(sc),FALLBACK[key(sc)],True)
            elif m=='PART':
                obj=part(ctx,ctx.window_manager.skyf5_options.part)
                self.report({'INFO'},obj['P_id']+'  '+obj['P_title'])
            elif m=='SHADE':
                space=ctx.space_data
                space.shading.type=('SOLID','RENDERED')[i]
                if i==1:
                    space.shading.use_scene_lights_render=True
                    space.shading.use_scene_world_render=True
                    if hasattr(space.shading,'use_compositor'):space.shading.use_compositor='CAMERA'
            else:raise ValueError('无效的面板命令。')
            return {'FINISHED'}
        except (ValueError,KeyError,RuntimeError,TypeError,IndexError) as e:
            self.report({'WARNING'},str(e))
            return {'CANCELLED'}

def button(where,text,mode,i=0,icon='NONE',tip='',on=False):
    b=where.operator('skyf5.action',text=text,icon=icon,depress=on)
    b.mode=mode
    b.index=i
    b.tip=tip

class SKYF5_PT_view(bpy.types.Panel):
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category=TAB
    bl_label='星舰   /   飞行场景'
    @classmethod
    def poll(cls,ctx):return key(ctx.scene)>0
    def draw(self,ctx):
        sc=ctx.scene; k=key(sc)
        nav=ctx.window_manager.skyf5_options
        layout=self.layout
        head=layout.row(align=True)
        head.scale_y=1.26
        for n,name in STAGES.items():button(head,name,'STAGE',n,on=k==n,tip='跳到'+name+'场景')
        panel=layout.box()
        for ob in cameras(sc):
            on=sc.camera==ob
            button(panel,ob['plate'][:3]+'    '+ob['title'],'CAM',ob['frame'],'CAMERA_DATA' if on else 'NONE',
                   '跳到第 %d 帧的原图机位'%ob['frame'],on)
        row=panel.row(align=True)
        row.prop(nav,'scene_frame',slider=True)
        button(row,'','RANGE',icon='PREVIEW_RANGE',tip='切换本镜头循环和整段播放',on=sc.use_preview_range)
        panel.label(text=('循环本镜头    %d – %d'%(sc.frame_preview_start,sc.frame_preview_end)) if sc.use_preview_range else '1 – 300 帧    ·    30 fps',icon='TIME')
        row=layout.row(align=True)
        button(row,'实体','SHADE',0,'SHADING_SOLID','快速浏览网格',ctx.space_data.shading.type=='SOLID')
        button(row,'渲染','SHADE',1,'SHADING_RENDERED','显示地球与光效',ctx.space_data.shading.type=='RENDERED')
        box=layout.box()
        box.label(text='当前场景',icon='LIGHT_SUN')
        for i,c in enumerate(optics(sc)):
            shown=not (c.hide_render or c.hide_viewport)
            button(box,c.name.split('/')[-1].strip(),'EFFECT',i,'HIDE_OFF' if shown else 'HIDE_ON',
                   '同时切换视口中与渲染时的可见性',shown)
        box.prop(sc.render,'film_transparent',text='透明背景')
        box.prop(sc.render,'use_compositing',text='镜头辉光')
        box.prop(sc.view_settings,'exposure',text='曝光')
        row=layout.row(align=True)
        row.prop(nav,'part',text='P 编号')
        button(row,'定位','PART',icon='VIEWZOOM',tip='单独查看该 P 编号对应的部件')
        row=layout.row(align=True)
        row.scale_y=1.15
        button(row,'回机位','RETURN',icon='OUTLINER_OB_CAMERA',tip='退出局部视图并恢复当前取景')
        button(row,'复位','RESET',icon='LOOP_BACK',tip='恢复本场景的光效与推荐机位')

CLASSES=(SKYF5_PG_options,SKYF5_OT_action,SKYF5_PT_view)

def unregister():
    if hasattr(bpy.types.WindowManager,'skyf5_options'):del bpy.types.WindowManager.skyf5_options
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
              editor.text.name=='01  飞行导航.py' and not editor.text.filepath)
    back=bool(internal and w.workspace.name=='Scripting' and layout and layout!=w.workspace)
    target=layout.name if back else w.workspace.name
    win=w.as_pointer()
    attempts=0

    def show():
        nonlocal attempts
        attempts+=1
        if attempts>9 or not SKYF5_PG_options.is_registered:return None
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
    bpy.types.WindowManager.skyf5_options=PointerProperty(type=SKYF5_PG_options,options={'SKIP_SAVE'})
    reveal_tab()
    print('飞行导航已就绪。三维视图 → N → 飞行。')

if __name__=='__main__':register()
