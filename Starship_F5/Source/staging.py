"""Display poses and the cameras stored in the Blender project."""
from geometry import *
import studio

# name, target, azimuth & elevation, horizontal field width, pixels, roll, distance, frame
# Camera framing is stored on the camera object as well, for render.py.
SHOTS=[
 ('01_Starship',(0,0,69.8),(146,24),122,5120,2600,68,132,1),
 ('02_Full_stack',(0,0,60.50),(140,1.1),51,2304,6144,0,0,1),
 ('03_Ship_30',(0,0,111.4),(137,9),59.6,4800,2400,71,123,120),
 ('04_Heat_shield',(0,0,96.1),(-24,7),60,4800,2520,73,133,1),
 ('05_Forward_flaps',(0,0,113.80),(150,9),21.9,3840,2880,13,38,1),
 ('06_Thermal_tiles',(3.,-1.6,111.8),(37,18),8.31,3840,2880,-13,16.5,1),
 ('07_Interstage',(0,0,69.25),(119,-13.3),19.8,4096,2730,-12,30,1),
 ('08_Hot_stage_ring',(0,0,68.55),(14,34),19.5,4096,2730,6,36,70),
 ('09_Hot_staging',(0,0,77.25),(124,-19),26.3,3600,4016,19,42,120),
 ('10_Ship_engines',(0,0,86.49),(0,-89.9),18.9,4200,2740,0,16,120),
 ('11_Super_Heavy',(0,0,35.5),(158,-3),80.5,5120,2220,77,0,120),
 ('12_Raptor_33',(0,0,1.40),(152,-61),14.1,4080,3370,-23,24,1),
 ('13_Engine_bay',(0,0,.58),(0,-89.9),11.3,3840,3840,0,22,1),
 ('14_Engine_skirt',(0.,0.,3.91),(204,-14),15.93,4096,2730,13,30,1),
 ('15_Chines',(0,0,22.75),(142,19),16.8,3600,2700,12,29,1),
 ('16_Dorsal_systems',(0.,2.5,99.81),(166,6),11.5,3840,2700,8,21,1),
 ('17_Grid_fin',(4.57,1.56,67.76),(124,-22),8.57,3840,2700,16,15,1),
 ('18_Recovery',(0,0,67.97),(123,24),19.35,4200,2700,13,32,167),
 ('19_Orbital',(0,0,33),(211,-45),93,5120,2900,68,88,1),
 ('20_Separated',(0,0,68.65),(138,0),148,5400,2490,67,0,120),
 ('21_Aft_skirt',(0,0,86.49),(32,-62),14.8,3940,2944,9,14,120),
 ('22_Booster_dome',(0,0,67.01),(0,78.5),18.7,4096,3080,0,22,120),
 ('23_Grid_drive',(3.22,-1.89,67.88),(232,42),5.65,3800,2740,-15,11,120),
 ('24_Flap_hinge',(4.54,.1,111.25),(143,10),5.85,3840,2860,16,10,1)
]
DETAIL=[
 ('33_TPS_markings',(4.18,-1.1,83.61),(23,17),4.94,4064,3080,5,9,1),
 ('34_Pivot',(4.55,.22,111.06),(136,9),2.06,3840,2860,28,5,1),
 ('35_Blanket',(.2,-4.428,79.16),(-6,6),3.5,3800,2816,34,9,1),
 ('36_Mating_ring',(4.44,1.09,70.02),(114,-17),4.78,3840,2860,12,11.6,1),
 ('41_Services',(1.,4.236,82.37),(149,7),5.65,3968,2944,-5,9.65,1),
 ('42_Cuff',(4.23,-.73,111.13),(48,9),3.81,3980,2810,-14,8.1,1),
 ('43_Catch',(4.804,0,67.31),(124,-9),2.408,3840,2816,12,5.237,1),
 ('44_Umbilical',(0,5,6.134),(156,10),4.034,3880,2880,6,6.448,1),
 ('45_Bell_skirts',(1.63,3.62,.89),(142,-28),4.65,4000,2840,12,7.2,1),
 ('48_HSR',(0,0,76.266),(139,23),12.905,4160,2872,-13,18.788,120)
]
def cameras(c):
    return [studio.camera(c,*d) for d in SHOTS+DETAIL]

def animate(sc,ship,ring,controls):
    # Presentation choreography only. This is not a flight simulation.
    sc.frame_start=1;sc.frame_end=300
    def channel(ob,path,idx,keys):
        for frame,value in keys:
            getattr(ob,path)[idx]=value
            ob.keyframe_insert(data_path=path,index=idx,frame=frame,group='Inspection')
    channel(ship,'location',2,[(1,71.),(24,71.),(72,81.8),(118,86.),(198,86.),(246,81.8),(282,71.),(300,71.)])
    channel(ring,'location',2,[(1,69.),(75,69.),(115,75.3),(204,75.3),(241,69.),(300,69.)])
    for ob in controls:
        grid=ob['component']=='grid'
        angle=(24.5 if grid else (45 if ob['fore'] else 32))*D*ob['side']
        channel(ob,'rotation_euler',0 if grid else 2,[(1,0),(120,0),(165,angle),(181,angle),(220,0),(300,0)])
    for f,label in [(1,'01  STACK  /  整箭'),(24,'02  LIFT  /  飞船抬升'),(74,'03  RING  /  分离环'),(120,'04  EXPLODE  /  拆分'),(166,'05  SURFACES  /  翼面偏转'),(204,'06  RETURN  /  复位'),(284,'07  STACK  /  合装')]:
        sc.timeline_markers.new(label,frame=f)
    sc.frame_set(1)

def workspace(sc,cam):
    for obj in sc.objects:
        if obj.type in ('LIGHT','CAMERA'):obj.hide_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.show_region_ui=False
            space.clip_start=.034;space.clip_end=3000;space.lens=50
            sh=space.shading;sh.type='SOLID';sh.light='STUDIO';sh.studio_light='paint.sl'
            sh.color_type='MATERIAL';sh.background_type='VIEWPORT'
            sh.background_color=(.016,.028,.053)
            sh.show_object_outline=False
            sh.show_specular_highlight=True;sh.show_cavity=True
            sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.21;sh.curvature_valley_factor=1.46
            sh.cavity_ridge_factor=1.14;sh.cavity_valley_factor=1.11
            sh.show_shadows=True;sh.shadow_intensity=.27
            reg=space.region_3d
            reg.view_perspective='ORTHO'
            reg.view_rotation=cam.rotation_euler.to_quaternion()
            reg.view_location=(0,0,60.45)
            reg.view_distance=93.4
    for ob in sc.objects:ob.select_set(False)
    bpy.context.view_layer.objects.active=None

def note(sc,tps):
    text=bpy.data.texts.new('00  START HERE   •   使用说明')
    text.write(f"""STARSHIP   /   FLIGHT 05     •     S30 + B12
公开影像外观研究    /    Independent visual reconstruction
─────────────────────────────────────────────────────────────
本场景按米建模，组合高度 121 m，筒体直径 9 m。+Z 指向船头，−Y 为防热面。
F12 渲染主相机。当前采用实体材质色预览，切到渲染模式可看程序化金属和点焊。
视图区右上角的叠加层开关可显示操作辅助元素。

时间轴   1   合装   •   74   飞船抬升   •   120   两级与环拆分
      166   襟翼与栅格舵偏转   •   284   复位
空格播放 10 秒装配演示。动画供观察构件使用，时间与角度并非飞行数据。
在大纲中展开 S30、HSR 或 B12。移动相应根空物体会连同子对象一起移动。
所有发动机有独立根对象。相同型号共用几何体，改一台前按需使网格单用户化。
搜索 Flap 或 Grid，可编辑襟翼的局部 Z 或栅格舵的局部 X 旋转关键帧。
防热瓦共有 {tps:,} 个已计数单元。进入 TPS 分区的编辑模式，光标停在瓦面上按 L
可选中相连网格。切换集合的眼睛可查看内部示意件。
另有三个独立场景。右上方场景下拉菜单选择 06 查看发动机，07 查看防热结构，
08 查看纵剖。剖面暖色边缘用于区分贮箱，内部件均为示意。
切换场景后按 Home 聚焦，或按数字小键盘 0 查看相机。07 的第 76 帧是合装，
第 220 帧展示单片背面。样件展平展示，仅示意层次，样件中的瓦片未重复统计。
源目录中的 render.py 按相机的预设帧和尺寸输出各视角。

基于第五次试飞的公开资料。瓦片排布、小型附件和不可见的结构按外观估算。
内部贮箱、发动机上部与管线用于展示，非测绘、生产或飞行数据。
不依赖外部贴图、字体、自动运行脚本或插件。

Frame 1 assembled / 74 ship raised / 120 separated / 166 surfaces out / 284 restored.
Edit the Flap handles on local Z and Grid handles on local X. Linked engines use shared
meshes. Select linked islands inside TPS meshes to move individual tiles. The 48
camera presets are defined in the scene modules in Source/. This is a display model, not CAD.
""")
    sc['Visual reference']='Flight 5, S30 and B12 • 13 Oct 2024'
    sc['Model scale']='1 unit = 1 metre'
    sc['Inspection frames']='1, 74, 120, 166, 284'
    sc['Exterior model']='Independent visual interpretation, approximate fittings and internal geometry.'
    sc['Counted TPS elements']=tps
