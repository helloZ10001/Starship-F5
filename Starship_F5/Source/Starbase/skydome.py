"""Embedded daylight and golden-hour lights. Renderable without add-ons."""
from yard import *
import studio
from optics import Graph

def ray(a,e):
    return radial(a*D)*cos(e*D)+Z*sin(e*D)
SUNS=[(-54,27.),(-77.54,2.36),(-42.,-3.84)]
def sky(scene,mode):
    w=bpy.data.worlds.new(['Pad A   /   Gulf light','Pad A   /   Daybreak','Pad A   /   Blue hour'][mode])
    scene.world=w
    t=w.node_tree;t.nodes.clear();s=Graph(t)
    v=s.n('TexCoord',-2481,472).outputs['Generated']
    vx,vy,vz=s.sep(v,-2216,691)
    sun=ray(*SUNS[mode])
    dot=s.vec(v,tuple(sun),-2268,233,'DOT_PRODUCT')
    # Horizon is at 0.20, zenith at 1. Display values are linear radiance.
    peak=s.mul(s.add(vz,.25,-1961,756),.8,-1774,758,True)
    key=[
         [(0,(.35,.357,.305)),(.12,(.691,.764,.816)),(.203,(1.293,1.513,1.772)),
          (.229,(.813,1.189,1.681)),(.319,(.351,.803,1.578)),(.452,(.135,.451,1.086)),
          (.706,(.089,.334,.915)),(1.,(.044,.195,.545))],
         [(0,(.123,.144,.183)),(.153,(.314,.343,.411)),(.196,(.344,.374,.495)),
          (.201,(.449,.421,.57)),(.209,(.871,.492,.451)),(.226,(1.736,.741,.465)),(.240,(1.856,1.009,.569)),
          (.262,(1.339,1.018,.793)),(.283,(.695,.821,1.027)),(.323,(.401,.664,1.211)),
          (.395,(.191,.423,.86)),(.655,(.118,.227,.541)),(1.,(.042,.107,.261))],
         [(0,(.014,.019,.03)),(.159,(.064,.078,.104)),(.195,(.279,.204,.182)),
          (.219,(.292,.187,.167)),(.249,(.141,.154,.221)),(.341,(.037,.067,.162)),
          (.522,(.012,.029,.071)),(1.,(.004,.009,.023))]
    ][mode]
    gradient=s.ramp(peak,key,-1480,805,'Sky luminance')
    glow=s.ramp(dot,[(0.,0.),(.41,.027),(.77,.065),(.93,.17),(.985,.413),(.99916,.851),(1.,1.)],
                -1666,367,'Circumsolar aureole')
    color=[(1.64,1.38,.984),(1.291,.583,.218),(.342,.113,.028)][mode]
    base=s.mix(gradient,color,glow,-1107,615,'ADD')
    # Two turbulent fields on the virtual high layer. A broad high cloud
    # catches the sun before a lower, crisper field covers part of it.
    z=s.math('MAXIMUM',vz,.028,-2257,-72)
    scale=s.math('DIVIDE',1.,s.add(z,.115,-2056,-148),-1846,-114)
    plane=s.vec(v,scale,-1583,-123)
    wisp=s.noise(s.vec(plane,(.537,1.367,1.),-1387,-349),1.326,7,.627,
                  -1118,-377,'Cirrus',.541)
    a=s.noise(plane,1.51,6.77,.647,-1129,28,'Cloud field',.327)
    b=s.noise(plane,5.7,5.5,.605,-1118,-795,'Sunlit edges',.267)
    high=s.rng(wisp,.531,.749,0.,.207 if mode!=2 else .077,-809,-461)
    amount=s.add(s.mul(a,.873,-823,67),s.mul(b,.127,-795,-759),-571,-29)
    cover=s.rng(amount,[.536,.554,.579][mode],.64,0.,1.,-311,-75)
    envelope=s.ramp(peak,[(0.,0.),(.206,0.),(.231,.681),(.328,.938),(.624,.689),(1.,.378)],-567,-672)
    light=s.ramp(amount,[(.395,(.582,.708,.869)),(.521,(1.463,1.452,1.531)),
        (.566,(2.413,2.331,2.236)),(.598,(1.692,1.678,1.636)),
        (.677,(.746,.816,.917)),(.812,(.444,.499,.584))],-342,-399,'Cloud shelf')
    cm=s.mix(light,[(.979,1.,1.),(.328,.231,.275),(.081,.093,.148)][mode],1.,41,-298,'MULTIPLY')
    t1=s.add(high,cover,38,-36,True)
    mask=s.mul(t1,envelope,314,-32)
    total=s.mix(base,cm,mask,554,507)
    if mode<2:
        # No angular external HDR dependency. The narrow solar disc is only
        # sampled by visible and reflected rays, to keep tiny highlights stable.
        disk=s.rng(dot,.9999789,.999989,0.,1.,-421,1044)
        dist=s.sub(1.,dot,-961,1135)
        blend=s.mul(dist,2415.,-771,1021)
        hot=s.math('DIVIDE',1.,s.add(blend,1.,-376,800),-151,744)
        corona=s.mix(total,(8.292,2.876,.793) if mode else (4.419,3.286,2.511),hot,825,622,'ADD')
        total=s.mix(corona,(76.,48.,20.),disk,1048,502,'ADD')
    else:
        # Sparse, faint points above the city haze.
        star=s.n('TexVoronoi',-1731,-706);star.distance='EUCLIDEAN'
        star.inputs['Scale'].default_value=98.
        s.put(v,star.inputs[0])
        points=s.rng(star.outputs['Distance'],.004,.056,1.,0.,-693,-1083)
        amount=s.mul(points,s.rng(vz,.17,.746,0.,1.,-128,-1043),465,-755)
        total=s.mix(total,(1.03,1.13,1.285),amount,984,415,'ADD')
    bg=s.n('Background',1314,431)
    s.put(total,bg.inputs['Color'])
    bg.inputs['Strength'].default_value=[.816,.728,.721][mode]
    s.put(bg.outputs[0],s.n('OutputWorld',1572,420).inputs[0])
    return w

def sources(sc,c,i):
    def area(name,d,aim,w,h,power,clr):
        a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE'
        a.size=w;a.size_y=h;a.energy=power;a.color=clr
        ob=object_at(name,a,c,loc=d)
        ob.rotation_euler=(V(d)-V(aim)).to_track_quat('Z','Y').to_euler()
        a.use_shadow=False
        return ob
    def sun(name,d,power,color,angle):
        a=bpy.data.lights.new(name,'SUN');a.angle=angle*D;a.energy=power;a.color=color
        ob=object_at(name,a,c,loc=(28,42,158))
        ob.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        if i==1:ob.visible_glossy=False
        return ob
    if i<2:
        sun('K1   /   Direct sun',ray(*SUNS[i]),5.21 if i==0 else 2.94,
            (1.,.902,.769) if i==0 else (1.,.492,.238),1.24 if i==0 else .586)
    for a,b,w,h,f,col,tag in [
        ((44,-26,82),(0,0,64),12,165,40474,(.691,.811,1.),'01   East'),
        ((-29,-19,70),(0,0,69),8,154,25428,(1.,.817,.626),'02   Splinter'),
        ((-14,35,72),(0,0,69),11,154,31376,(.81,.879,1.),'03   Rear'),
        ((19,26,78),(0,0,79),6,112,15221,(.854,.91,1.),'04   Edge')]:
        area('K2   /   '+tag,a,b,w,h,f*[1.,.649,.14][i],col)
    sc.view_settings.exposure=[-.262,-.23,.432][i]


def photographic_glow(sc,night=False):
    t=bpy.data.node_groups.new('GSE   /   Lens diffusion   '+sc.name[:2],'CompositorNodeTree')
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    sc.compositing_node_group=t
    sc.render.use_compositing=True
    src=t.nodes.new('CompositorNodeRLayers');src.scene=sc;src.location=(-422,109)
    glow=t.nodes.new('CompositorNodeGlare');glow.location=(-72,109)
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Quality'].default_value='High'
    glow.inputs['Threshold'].default_value=1.263 if night else 2.47
    glow.inputs['Strength'].default_value=.413 if night else .125
    glow.inputs['Size'].default_value=.471 if night else .34
    glow.label='Halation   /   灯光辉晕'
    end=t.nodes.new('NodeGroupOutput');end.location=(267,113)
    t.links.new(src.outputs['Image'],glow.inputs['Image'])
    t.links.new(glow.outputs['Image'],end.inputs['Image'])

def floodlights(sc,c):
    warm=(1.,.61,.306);led=(.713,.867,1.)
    inc=(1.,.884,.722)
    lens=mat('arc','dcefff',.4,.15,0.,1.,0.,34.26)
    amber=mat('amber','ffe8bb',.3,.23,0.,1.,0.,10.)
    def beam(tag,loc,aim,size,power,hue=led,casts=True):
        d=bpy.data.lights.new('K3   /   '+tag,'AREA')
        d.shape='DISK';d.energy=power;d.color=hue;d.size=size
        d.use_shadow=casts
        pt=object_at(d.name,d,c,loc=loc)
        pt.rotation_euler=unit(V(loc)-V(aim)).to_track_quat('Z','Y').to_euler()
        return pt
    bulbs=Mesh('arc')
    # Visible luminous faces have separate area sources, leaving the lamp
    # housing and its cable in the shared day/night scene geometry.
    for i in range(12):
        a=TAU*(i+.5)/12
        u,v,_=basis(a)
        pos=C(a,8.21,DECK-3.956)
        w=unit(u-Z*1.28)
        bulbs.box(pos+w*.173,(.474,.305,.018),'arc',(v,w.cross(v),w))
        beam('Ring %02d'%i,pos+w*.41,pos+w*3.,.77,812 if i%2==0 else 510)
    for i,(x,y,z) in enumerate([(-32.481,-14.17,5.94),(36.517,-13.66,5.77),
                 (-32.016,48.334,9.3),(33.711,53.812,10.82),(-29.817,92.118,12.662),
                 (37.142,86.745,13.11),(-45.143,143.491,10.94)]):
        w=unit(P(-x,-y,-17.))
        pos=P(x,y,z+.316)
        for s in (-1,0,1):bulbs.rod(pos+X*(s*.783)+w*.16,pos+X*(s*.783)+w*.222,.178,'arc' if i%2==0 else 'amber',10)
        beam('Apron %02d'%i,pos+w*.451,pos+w*19.,2.6,4482,led if i%2==0 else warm)
    for j in range(8):
        pt=TOWER+P(-1.04,-1.11,Z0+(j+.716)*3*PITCH)
        loc=pt+X*(-2.18 if j%2 else 2.74)
        bulbs.box(loc,(.22,1.72,.114),'amber' if j%2 else 'arc')
        beam('Stair %02d'%j,loc-Z*.19,loc-Z*2-Y,.874,257 if j<5 else 424,inc if j%2 else led)
    for sign in (-1,1):
        for k in range(3):
            pt=P(sign*(6.1+k*.77),-1.28,20.53)
            direct=unit(Z-X*sign*.11)
            bulbs.box(pt,(.592,.327,.126),'arc')
            bulbs.box(pt-Z*.196,(.654,.39,.315),'graphite')
            beam('Up light',pt+direct*.153,(0,0,47),.76,1373,led)
        pos=P(sign*9.194,20.14,2.611)
        beam('Foot light',pos,(sign*4.,28.,22.69),1.663,3870,warm if sign>0 else led)
        beam('Work face',P(sign*7.055,4.917,91.33),(0.,0.,89.26),1.03,762,inc)
        tx=next(o for o in sc.objects if o.name.startswith('Arm '+('L' if sign<0 else 'R')+'   /   Yaw'))
        for j in [-1,1]:
            pos=P(sign*(5.733-HX),j*5.327-HY,-6.396)
            ob=beam('Catch truss',pos,pos+P(sign*-.7,-j*.6,-6.89),1.4,914,led)
            ob.parent=tx
        v=beam('Crown light',P(sign*6.188,1.3,1.482),(0.,0.,5.),.86,844,led if sign<0 else inc)
        v.parent=next(o for o in sc.objects if o.name.startswith('C   /   Traveling'))
    for x,y,h in [(10.,-29.,4.),(-16.,17.,6.7),(23.,27.,8.757)]:
        beam('Ground light',P(x,y,h),P(0.,0.,h+5.),2.,1471.,inc)
    # Front-face task lights on the two fixed roof corners.
    for j in range(4):
        a=j*pi/2+pi/4;u,v,_=basis(a)
        zpoint=TOWER+C(a,EDGE+1.06,HEAD+.91)+v*4.53
        for s in [-1,1]:
            pt=zpoint-v*(4.53-s*4.53)
            direct=unit(u-Z*1.323)
            beam('Roof downlight',pt+direct*.071,pt+direct*5.,.814,1339,led)
        if j in (0,3):
            for k in (4,8,12,16):
                v1=TOWER+C(a,EDGE+.54,Z0+PITCH*k)
                beam('Inspection deck',v1, v1+Z*4.-u*3.,.67,321,inc if k==8 else led)
    bulbs.finish('N01   Working lights',c)
    for x,y in [(44.,23.3),(-28.,94.),(-35.,-4.7),(34.,-18.6),(39.,31.5)]:
        beam('Perimeter',P(x,y,4.37),P(x-1.7,y-3.16,.33),1.4,1344,warm)
    beam('Ship wash',P(19.3,31.47,107.892),(0.,0.,86.32),4.853,4886,led,False)
    beam('Sunset bounce',P(33.,-47.,41.43),(0.,0.,67.321),6.83,24970.,(1.,.399,.159),False)
    photographic_glow(sc,True)

# Target, sight azimuth and elevation, frame width in metres, pixel dimensions,
# optical roll, working distance and frame of the inspection.
SHOTS=[
 [('A01_Stack',(0,14.4,70.42),(-121.,-16.2),111.9,3600,5400,0.,221.47,1),
  ('A02_Windward',(0,14.3,74.18),(-55.8,-10.24),266.,5400,3600,0.,386.,1),
  ('A03_Swing_arm',(2.1,10.3,89.7),(124.8,15.1),39.8,4544,3064,0.,42.8,1),
  ('A04_Table',(0.,1.63,15.61),(64.27,-16.1),48.6,4200,3320,0.,50.4,1),
  ('A05_Aerial',(0.,12.,79.63),(-119.,54.6),108.,4096,4848,-11.,218.,1),
  ('A06_Access',(1.5,5.64,91.1),(85.,4.72),6.472,3840,2820,0.,9.57,46),
  ('A07_Crown',(0,19.36,132.7),(59.24,53.016),63.19,5000,3328,-9.27,61.37,112),
  ('A08_Aperture',(0,-.28,18.71),(-29.,-76.35),21.714,4576,3572,0.,17.92,1),
  ('A09_Pivot',(9.611,27.626,88.818),(109.1,16.7),18.132,4212,3192,0.,21.53,14)],
 [('R01_Catch',(0.,13.8,89.94),(91.27,1.411),107.84,4256,5080,0.,208.,159),
  ('R02_Horizon',(0.,11.9,72.82),(91.96,-1.25),305.,5728,3256,0.,338.,132),
  ('R03_Contact',(4.869,-.03,121.686),(63.14,1.126),2.396,4096,2760,0.,4.318,132),
  ('R04_Arms',(0,4.2,116.8),(-42.,33.1),46.,4800,3200,-7.5,51.7,159),
  ('R05_Underneath',(0,12.,91.4),(55.123,-25.31),99.4,3972,4356,0.,128.,226),
  ('R06_Guides',(0,22.71,108.579),(-81.43,10.71),37.51,4704,3696,0.,49.311,159),
  ('R07_Overhead',(0,2.248,116.411),(174.56,78.341),33.314,4152,4512,0.,47.536,159)],
 [('N01_Twilight',(0,12.1,70.73),(-40.,-11.52),284.,5670,3360,0.,320.9,1),
  ('N02_Service',(0,13.32,72.035),(113.27,-12.2),115.2,3720,5300,0.,322.,1),
  ('N03_After_dark',(0,13.931,73.291),(83.616,4.251),133.65,4288,5680,0.,241.56,1)]
]

def install(sc,index):
    sky(sc,index)
    lamps=collection('04   /   Outdoor lighting    光照',sc.collection,2)
    sources(sc,lamps,index)
    if index==2:floodlights(sc,lamps)
    if index==1:photographic_glow(sc)
    collection1=collection('03   /   Cameras    相机',sc.collection,1)
    all_views=[]
    for spec in SHOTS[index]:
        cam=studio.camera(collection1,*spec)
        cam.data.clip_start=.055;cam.data.clip_end=44500.
        if int(spec[4])<4100 and spec[3]<12.:
            cam.data.dof.use_dof=True
            cam.data.dof.focus_distance=spec[7]
            cam.data.dof.aperture_fstop=7.1
            cam.data.dof.aperture_blades=9
        all_views.append(cam)
    studio.setup_shot(sc,all_views[0],.57,72)
    bpy.context.view_layer.update()
    for ob in list(sc.objects):
        if ob.type in ('LIGHT','CAMERA') or ob.name.startswith(('L01','L02','L03')):
            ob.hide_set(True)

def prepare(sc,rec):
    import staging
    staging.workspace(sc,sc.camera)
    sc.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active;reg=space.region_3d
                reg.view_perspective='ORTHO'
                reg.view_rotation=ray(-115,6.87).to_track_quat('Z','Y')
                reg.view_location=P(0,13.5,72.3)
                reg.view_distance=141.4
                space.clip_end=3200.
    note=bpy.data.texts.new('00    START    /    阅读说明')
    note.write("""STARBASE   /   PAD A                       FLIGHT 5   •   S30   +   B12
发射台和回收塔    |    场景菜单 12 – 15    |    1 单位 = 1 米    |    30 fps

12    整箭    1 就位   •   46 飞船插头滑开   •   112 让开   •   226 复位
13    捕获    1 接近   •   105 臂合拢   •   132 接触   •   159 托住   •   226 下移
14    暮色    与 12 共享箭体和机械动画。F12 渲染灯光下的发射台。
15    返场    与 13 共享动作。F12 渲染尾焰、水雾和逆光。第 136 帧起尾焰隐藏。

初始窗口按小键盘 0 切换相机，空格播放。开启叠加层可看控制器和选中轮廓。
发射台和塔架的共同原点在箭体正下方。+Z 指向鼻尖，+Y 指向塔架。
更多机位见 03 相机集合，A / R / N / F 分别属于场景 12 / 13 / 14 / 15。
按名称搜索相机，取消视口隐藏后选中，Ctrl 加小键盘 0 设为活动相机。
机位的自定义属性 frame、width、height 给出推荐帧与原图分辨率。

T    塔身、升降导轨、楼梯、桅杆和顶端滑轮
M    发射台、支腿、支承面和导流板
C    升降滑架与钢缆
A    两条捕获臂。A06 接触面与 B21 捕获销对应。A10 液压缸跟随约束。
U    两级服务接头和上段旋臂。其控制物体可搜索 QD。
F    返场气体和灯光。仅在场景 15 的渲染中显现。

工程已内嵌 S30、B12、分离环和场地。B12 跨场景共享网格，返场涂层单独覆盖。
两组机械运动共用固定设施，运动控制彼此独立。若要单独修改共享数据，可先创建单用户副本。
演示帧、尺寸、光照、地貌、内部结构及烟焰为创作性近似，不代表飞行数据或工程图纸。
更多说明见同目录「说明.md」。""")
    note.cursor_set(0)
    for area_set in bpy.data.screens:
        for area in area_set.areas:
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=note
                area.spaces.active.show_line_numbers=False
                area.spaces.active.show_word_wrap=True
    mark('Daylight, daybreak and cameras ready')
