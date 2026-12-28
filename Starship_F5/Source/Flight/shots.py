"""Fifth-flight display poses. Neither flight telemetry nor a trajectory model."""
import bpy
from mathutils import Matrix,Vector,Quaternion
from math import sin,cos,radians
from geometry import radial,D,Z,clamp,lerp,anchor,object_at,collection

W,H=4096,2304
END=300
STAGES=('热分离','弧光之上','再入辉光')
FIRST=(4,5,12)
# name, label, tracking target, local z, span, distance, yaw, elevation, roll,
# world offset as fraction of span (right/up), sweep, framing change
PLAN=[
    ('H01_Ascent','两级一体','common',-13,163,148,-12,11,5,0.016,-0.021,11,-0.087),
    ('H02_Interstage','级间点火','ring',-1.33,26,25,14,8,-9,0,0,-18,0.08),
    ('H03_Departure','飞船脱离','both',0,47,48,-31,13,-5,0.015,0,-12,0.15),
    ('H04_Divergence','两级分离','common',-7,211,205,10,11,8,0.018,-0.038,13,0.27),
    ('H05_Freefall','弧光之上','ship',25.5,65,61,26,11,-8,0.024,0.009,-18,-0.155),
    ('H06_Above_clouds','海面与尾舱','ship',8,38,42,-61,22,5,-0.025,-0.048,13,0.095),
    ('H07_Canard','前襟翼与鼻锥','ship',40.5,29,27,22,26,-17,0.03,0.053,7,-0.14),
    ('H08_Shield','迎风面','ship',24.8,63,62,-14,39,-13,-0.062,-0.036,15,-0.062),
    ('H09_Interface','入界','ship',28.3,58,53,58,13,3,0.043,0,-19,-0.13),
    ('H10_Bow','弓形辉光','ship',41.7,25,27,31,6,14,0.027,0,17,-0.156),
    ('H11_Wake','尾襟翼与尾流','ship',6,32,33,-37,12,7,-0.024,-0.024,-11,0.054),
    ('H12_Firefall','夜幕下的星舰','ship',21,80,79,-5,10.5,18,0,0,20,0.08),
]
BASIS=Matrix(((0.,0.,1.),(1.,0.,0.),(0.,1.,0.)))
def orientation(pitch,roll,heading=0):
    return (Matrix.Rotation(heading*D,3,'Z')@Matrix.Rotation(-pitch*D,3,'Y')@BASIS@
            Matrix.Rotation(roll*D,3,'Z')).to_quaternion()

def step(a,b,f):
    t=clamp((f-a)/(b-a))
    return t*t*(3.-2.*t)

def body(k,f):
    """World-space rigid transforms of the ship and booster assembly.

    In the hot staging scene the origin of the B12 rig is the TOP of the
    vented ring. The booster stays attached to its ring while the ship moves.
    """
    u=(f-1)/(END-1)
    origin=Vector((0,0,0))
    if k==0:
        pitch=17.3+7*u
        delta=step(129,359,f)
        base=orientation(pitch,34.,-3.5)
        opening=max(0.,(f-120.)/180.)
        gap=opening**1.66*67.
        ship=base@Vector((0,0,gap*.485))
        ring=base@Vector((0,0,-gap*.515))
        sb=orientation(pitch+delta*4.,34.+delta*6.,-3.5)
        bb=orientation(pitch-37.*delta,34.-17.*delta,-3.5-delta*16.)
        sb.make_compatible(base);bb.make_compatible(base)
        ship.z+=delta*3.5
        ring.z-=delta*13.75
        return ship,sb,ring,bb
    if k==1:
        q=orientation(9.4-10*u,47.-159.*step(-51,343,f),4.4*sin(u*4.8))
    else:
        q=orientation(29.+8.6*u,6.3-24.6*sin(u*5.05+.08),-3.75+8.*u)
    return origin-q@Vector((0,0,25)),q,None,None

def angles(k,f):
    if k==0:return (0.,0.)
    if k==1:return (18.5*step(36,205,f),14.*step(102,268,f))
    return (31.+6.1*sin(f*.024),19.4+4.9*sin(f*.031))

def aim(i,f):
    k=i//4
    start=i%4*75+1
    u=(f-start)/74.-.5
    name,caption,kind,z,span,dist,yaw,elev,roll,dx,dy,sweep,drift=PLAN[i]
    ship,qs,ring,qb=body(k,f)
    if kind=='ship':pos=ship+qs@Vector((0,0,z))
    elif kind=='ring':pos=ring+qb@Vector((0,0,z))
    elif kind=='common':
        # Weighted by the two outer endpoints to stay centred through parting.
        tip=ship+qs@Vector((0,0,50))
        tail=ring+qb@Vector((0,0,-71))
        pos=(tip+tail)*.5+qs@Vector((0,0,z+10.5))
    else:pos=(ship+ring)*.5
    a=(yaw+u*sweep)*D
    b=(elev+u*2.75)*D
    ray=radial(a)*cos(b)+Z*sin(b)
    q=(ray.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(roll*D,3,'Z')).to_quaternion()
    pos+=q@Vector((span*dx,span*dy,0.))
    return pos,q,dist*(1.+u*drift)

def transform(ob,loc,quat,f):
    ob.location=loc
    ob.rotation_mode='QUATERNION'
    ob.rotation_quaternion=quat
    for path in ('location','rotation_quaternion'):
        ob.keyframe_insert(data_path=path,frame=f,group='Flight   /   构图')

def linear(data):
    if not data.animation_data:return
    for layer in data.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
                    fc.update()

def animate(k,stages,controls):
    for f in range(1,END+1):
        p,q,r,b=body(k,f)
        transform(stages['S30'],p,q,f)
        if k==0:transform(stages['BS'],r,b,f)
        if k!=0:
            fore,aft=angles(k,f)
            for obj in controls:
                obj.rotation_euler.z=obj['side']*D*(fore if obj['fore'] else aft)
                obj.keyframe_insert(data_path='rotation_euler',index=2,frame=f,group='Flap   /   舵面')
    for ob in [*stages.values(),*controls]:linear(ob)

def cameras(sc,k,c):
    cams=[]
    for j in range(4):
        i=k*4+j
        f=1+j*75
        name,label,target,z,span,distance,*_=PLAN[i]
        data=bpy.data.cameras.new(name)
        data.sensor_fit='HORIZONTAL';data.sensor_width=36.;data.lens=36*distance/span
        data.passepartout_alpha=1.;data.clip_start=.075;data.clip_end=3600.
        cam=object_at(name+'    /    '+label,data,c)
        cam['focus_span']=float(distance)
        cam['stage']=k+16;cam['plate']=name;cam['title']=label
        cam['width']=W;cam['height']=H;cam['frame']=f+37
        cam['first']=f;cam['last']=f+74
        cam.show_in_front=False
        prev=None
        for n in range(f-1,f+76):
            pos,rot,dist=aim(i,n)
            if prev:rot.make_compatible(prev)
            transform(cam,pos+rot@Vector((0,0,dist)),rot,n)
            prev=rot
        linear(cam)
        sc.timeline_markers.new(name[:3]+'  '+label,frame=f).camera=cam
        cams.append(cam)
    return cams
