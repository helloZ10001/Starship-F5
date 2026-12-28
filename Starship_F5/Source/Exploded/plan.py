"""Exploded display studies. Offsets are visual arrangements in metres.
Numbers refer to the unmodified objects in Parts_index.csv. Every object gets
exactly one carrier in each scene. These are display paths, not instructions
for servicing real machinery.
"""
from math import sin,cos,radians

def group(label,ids,move,delay=0,fan=0):
    return {'title':label,'ids':list(ids),'move':list(move),'delay':delay,'fan':fan}

def bearer(code,english,title,focus,az,el,roll,base,groups):
    n=int(code[1:])
    return dict(n=n,code=code,stem=code+'_'+english,title=title,focus=focus,angle=[az,el,roll],
                base=list(base),groups=groups)

def engine(vac=False):
    offset=157 if vac else 124
    a=163 if vac else -17
    def bar(title,indices,dx,dz,layer,depth=0.):
        t=radians(a)
        return group(title,[offset+i for i in indices],
                     (dx*cos(t)+depth*sin(t),dx*sin(t)-depth*cos(t),dz),layer)
    v=vac
    lo=2.64 if v else 1.63
    r=1.79 if v else 1.56
    return bearer('E02' if v else 'E01','Vacuum' if v else 'Sea_level',
        '真空型猛禽' if v else '海平面型猛禽',
        'S30  /  RV-04    ·    大喷管与环形集管' if v else 'S30  /  R-01    ·    机匣、管路与线束',
        a,18.4,-7,(0,2.922,71.075) if v else (0,-.837,71.245),[
            bar('喷管与内衬',[1],0,-.31,2),
            bar('环形集管',[2],lo,-.29,0,-.54),
            bar('柔性隔热裙',[5],-lo,-.55 if v else -.66,0,.44),
            bar('机匣与附件',[7,10],0,.65,2),
            bar('控制盒与固定架',[4],-r*1.67,.73,0,-.23),
            bar('两组线束与夹箍',[0,6,8],-r*.88,.91,1,-.10),
            bar('金属管路',[9],r*.86,.928,1,.24),
            bar('管夹与紧固件',[3],r*1.64,.92,0,.51)])

def flap(aft=False):
    a=63 if aft else 35
    k=1.19 if aft else 1.
    def layer(title,ids,x,y,z,delay):
        return group(title,[a+n for n in ids],(k*x,k*y,z*k),delay)
    return bearer('E06' if aft else 'E05','Aft_flap' if aft else 'Forward_flap',
       '左后襟翼' if aft else '左前襟翼',
       'S30  /  AFT.L    ·    大翼面与翼根驱动' if aft else 'S30  /  FORE.L    ·    前翼瓦、包边与密封',
       -132 if aft else -137,13.3,-13 if aft else -7,(-4.973,-.028,71.135) if aft else (-4.986,-.028,108.53),[
           layer('翼面隔热瓦',[11],-2.12,-5.73,-.64,0),
           layer('圆角包边',[8],-.89,-2.91,-.33,1),
           layer('翼面骨架',[10],0,0,0,3),
           layer('背板与焊点',[5,9],1.0,3.48,.51,0),
           layer('驱动器与铰链',[0,3,6],3.47,5.04,1.07,1),
           layer('搭接密封与隔热毡',[1,7],5.47,5.47,.37,1),
           layer('铰链隔热瓦',[12],7.84,6.1,-.16,0),
           layer('整流罩与异形瓦',[2,4,13],3.48,5.04,2.10,0)])

def ship():
    return bearer('E03','Ship_bay','飞船动力舱','S30  /  3 + 3    ·    两型发动机与六处开口',
       -54,-26.5,51,(0,0,71),[
           group('中心三台海平面型',range(124,157),(0,0,-15.64),0,1.06),
           group('外侧三台真空型',range(157,190),(0,0,-8.61),1,1.51),
           group('级间接口与桁架',[33,34],(0,0,-.41),3),
           group('套环与径向加强件',[29,30,31],(0,0,1.64),2),
           group('六孔热盾',[28],(0,0,4.13),1),
           group('内框架',[32],(0,0,6.47),0)])

def booster():
    return bearer('E04','Booster_bay','助推器动力舱','B12  /  3 + 10 + 20    ·    33 台猛禽',
       6.1,-29.45,58,(0,0,0),[
           group('中心三台',range(289,322),(0,0,-27.09),0,.81),
           group('中圈十台',range(322,432),(0,0,-19.43),1,1.53),
           group('外圈二十台',range(432,652),(0,0,-10.03),2,3.03),
           group('热盾边框与接口罩',range(264,268),(0,0,.16),3),
           group('套环与径向加强件',range(269,272),(0,0,4.49),2),
           group('三十三孔热盾',[268],(0,0,8.22),1),
           group('内框架',[272],(0,0,13.07),0)])

def crown():
    return bearer('E07','Grid_fins','栅格舵与驱动平台','B12  /  G1 – G4    ·    菱形格栅、转轴与支座',
       23,37,-24,(0,0,66.7),[
           group('栅格舵与焊缝',[i+j for i in range(273,285,3) for j in (0,1)],(0,0,1.9),0,4.64),
           group('四组转轴',[275,278,281,284],(0,0,1.9),1,1.69),
           group('舵轴座与驱动器',[222],(0,0,1.28),2),
           group('线束与接头',[231],(0,0,10.12),0),
           group('驱动支撑架',[230,232],(0,0,7.1),1),
           group('封头服务面板',[229],(0,0,3.98),2),
           group('前裙撑架与加强筋',[224,226,227,228],(0,0,-1.86),3),
           group('上封头',[218],(0,0,-6.8),0)])

def interstage():
    return bearer('E08','Hot_stage_ring','热分离环','HSR  /  2 m    ·    排气窗、立柱与挡板',
       28,17,-56,(0,0,69),[
           group('挡板紧固件',[211],(0,0,6.61),0),
           group('锥形挡板',[209],(0,0,4.64),1),
           group('径向桁架',[210],(0,0,2.56),2),
           group('法兰、立柱与纵筋',[206],(0,0,0),3),
           group('分离锁座',[208],(0,0,-2.73),2),
           group('排气窗板',[205],(0,0,-5.37),1),
           group('焊接座与紧固件',[207],(0,0,-7.83),0)])

STUDIES=[engine(),engine(True),ship(),booster(),flap(),flap(True),crown(),interstage()]
HOLD=150
END=300

def interval(delay):
    return 12+delay*14,97+delay*12

def amount(frame,delay):
    a,b=interval(delay)
    t=max(0.,min(1.,(min(frame,301-frame)-a)/(b-a)))
    return t*t*(3.-2.*t)
