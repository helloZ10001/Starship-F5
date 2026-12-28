"""Service-arm bridge, retracting mating plates and animation controllers."""
from yard import *
import lift
PIV=P(11.46,TG-1.52,UPPER)
PHASE=.065
QPARK=65.*D

def main_arm(c,station):
    a=Mesh('arm');b=Mesh('rail');shelf=Mesh('steel')
    # Fixed pivot post to the right of the forward tower corner.
    for z in [-7.6,-3.22,1.613]:
        rolled(a,P(DIAG+.83,TG,UPPER+z),P(11.625,TG-1.579,UPPER+z),.734,.715,Z,'armTop')
        rolled(a,P(DIAG-3.196,TG-4.294,UPPER+z),P(11.36,TG-1.564,UPPER+z),.61,.548,Z,'arm')
    a.rod(PIV-Z*7.95,PIV+Z*2.757,.86,'armTop',count(32))
    for zz in [-7.69,-3.251,1.382,2.477]:
        b.flange(PIV+Z*zz,Z,1.041,.279,'joint',count(32),14)
    for s in (-1,1):
        a.rod(PIV+Z*(-7.44),(PIV-Y*2.92+Z*1.09+X*.78*s),.272,'arm',16)
    a.finish('U01   Fixed umbilical pivot',c,station,bevel=.021)
    b.finish('U02   Swivel collars',c,station)
    bridge=anchor('S30 QD   /   Sweep',c,station,PIV,size=1.443)
    truss=Mesh('arm');diagonal=Mesh('armTop');rails=Mesh('joint');decks=Mesh('rail');pipework=Mesh('titan')
    length=math.hypot(PIV.x-.415,PIV.y-5.76)
    f=P(.415-PIV.x,5.76-PIV.y,0).normalized()
    side=Z.cross(f)
    def q(y,x=0,h=0):return f*y+side*x+Z*h
    tip=length-2.157
    stations=[1.32,5.84,10.357,14.883,19.375,tip]
    def heights(i):return (-2.96+.98*i/5,1.15+.089*i)
    for s in (-1,1):
        for i,y in enumerate(stations):
            x=s*(2.131-.139*i)
            lo,hi=heights(i)
            if i<5:
                y1=stations[i+1];x1=x-s*.139
                a1,a2=heights(i+1)
                for h,h1 in [(lo,a1),(hi,a2)]:
                    boxrail(truss,q(y,x,h),q(y1,x1,h1),.335,.373,Z,'arm','armTop')
                aaa,bbb=(hi,a1) if i%2 else (lo,a2)
                diagonal.rod(q(y,x,aaa),q(y1,x1,bbb),.175,'armTop',count(14))
                diagonal.rod(q(y,x,lo+.06),q(y,-x,lo+.06),.129,'armTop',count(14))
                guard(rails,q(y,x,hi+.15),q(y1,x1,a2+.15),.968,1.566,'rail','steel')
            diagonal.rod(q(y,x,lo),q(y,x,hi),.164,'arm',count(16))
            for h in (lo,hi):
                truss.box(q(y,x,h),(.495,.512,.542),'armTop',(f,side,Z))
                for t in (-1,1):
                    if not g.WEB:diagonal.bolt(q(y+t*.151,x+s*.264,h),side*s,.048)
        diagonal.rod(q(.144,0,-7.579),q(8.18,s*1.711,-2.612),.235,'arm',count(18))
        diagonal.rod(q(0,0,1.566),q(1.35,s*2.128,1.155),.31,'armTop',count(20))
        truss.rod(q(0,0,-3.164),q(1.35,s*2.124,-2.948),.32,'arm',count(18))
        truss.beam(q(.46,s*.277,-3.427),q(.46,s*2.406,1.083),.379,.422,f,'armTop')
    for i,y in enumerate(stations):
        lo,hi=heights(i);w=2.131-.139*i
        rolled(truss,q(y,-w,hi),q(y,w,hi),.18,.298,Z,'arm')
        if i<5:
            y1=stations[i+1];m=(y+y1)*.5
            u=unit(q(y1,0,heights(i+1)[1])-q(y,0,hi))
            tread(decks,q(m,.87,hi+.214),(y1-y-.035,.786,.113),(u,side,u.cross(side)),ma='joint')
            truss.rod(q(y,-w,hi),q(y1,w-.139,heights(i+1)[1]),.117,'armTop',count(12))
        for h in (lo+.326,hi-.37):
            rolled(diagonal,q(y,-w,h),q(y,w,h),.146,.234,Z,'web')
    for i,(x,z,r) in enumerate([(-.85,.16,.343),(.05,.34,.286),(.715,.14,.167),(1.05,-.27,.131),
                         (-.14,-.633,.16),(-.568,-.741,.154),(.336,-.666,.134),(.694,-.727,.095)]):
        path=[q(.4,x,z-1.2),q(3.1,x,z-.327),q(7.545,x,z-.18),
              q(18.636,x,z),q(tip-.31,x,z),q(tip+.62,x*.728,z*.786)]
        ma='pipe' if i not in (3,7) else 'rail'
        pipe(pipework,path,r,ma,.681)
        for y in [4.06,9.823,15.291,20.516,tip-.607]:
            coupling(pipework,q(y,x,z+curve([(3.1,-.327),(7.545,-.18),(18.636,0)],y)),f,r,'steel',8 if r>.2 else 0)
    # End gallery above the vehicle plug. Handrails are higher than the ducts.
    center=q(tip-.14,0,1.866)
    tread(decks,center,(2.687,3.52,.167),(f,side,Z),'steel')
    guard(rails,center+side*1.621+f*1.19,center-side*1.621+f*1.19,1.086,1.023,'rail','railYellow')
    for s in (-1,1):
        guard(rails,center+side*s*1.621-f*1.26,center+side*s*1.621+f*1.19,1.086,1.371,'rail','railYellow')
        flood(rails,q(tip-.46,1.458*s,1.573),f-Z*.479,.442,'lamp')
    for m,label,bev in [(truss,'U03   Service-arm top and lower chords',.012),(diagonal,'U04   Bridge webs',.009),
                         (rails,'U05   Service access railings',0),(decks,'U06   Grating',0),
                         (pipework,'U07   Insulated trunks',0)]:
        m.finish(label,c,bridge,bevel=bev)
    # Telescope the final shoe along the service plate normal before yawing.
    n=P(sin(PHASE),cos(PHASE),0)
    u=P(cos(PHASE),-sin(PHASE),0)
    base=n*4.949+Z*UPPER-PIV
    plug=anchor('S30 QD   /   Slide',c,bridge,loc=base,rot=(0,0,-PHASE),size=.71)
    panel=Mesh('rib');fittings=Mesh('joint');hoses=Mesh('pipe')
    ax=(X,Z,Y)
    panel.poly(round_rect(0,0,1.585,2.278,.136,5),Y*.187,X,Z,Y*.286,'web')
    panel.poly(round_rect(0,0,1.342,2.063,.083,5),Y*.117,X,Z,Y*.094,'graphite')
    sleeves=Mesh('armTop')
    heads=Mesh('rail')
    for t in (-1,1):
        sleeves.box((t*.97,3.315,-.013),(.183,2.34,2.19),'arm')
        sleeves.box((t*.709,3.812,-.077),(.315,2.91,.461),'armTop')
        for z in (-.725,.689):
            p0=P(t*.507,2.386,z)
            sleeves.rod(p0,p0+Y*3.123,.18,'armTop',count(20))
            for d in (.14,1.29,2.876):sleeves.flange(p0+Y*d,-Y,.21,.081,'steel',24,8)
            sleeves.box(p0+P(t*.237,.239,0),(.676,.317,.383),'joint')
        for d in (2.41,3.32,4.22):
            sleeves.box((t*.889,d,-1.18),(.312,.236,.316),'web')
            heads.bolt(P(t*1.064,d,.053),X*t,.039)
        panel.box((t*.706,1.783,-.077),(.21,2.93,.283),'rail')
        panel.box((t*.728,.509,-.07),(.309,.42,1.79),'armTop')
        panel.rod((t*.507,.62,.686),(t*.507,3.644,.686),.118,'titan',count(18))
        panel.rod((t*.497,.675,-.726),(t*.497,3.388,-.726),.114,'titan',count(18))
        for z in (-.725,.689):
            panel.box((t*.507,.637,z),(.45,.427,.425),'joint')
            for k in (-1,1):fittings.bolt((t*.507+k*.125,.409,z-.109),-Y,.03)
    for z,x,r in [(.889,-.241,.204),(.889,.241,.204),(1.337,0,.154),(1.39,.331,.083),(1.39,-.331,.083),
                  (1.669,0,.074),(.545,.211,.064),(.545,-.211,.064)]:
        pt=P(x,0,z-1.195)
        fittings.flange(pt,-Y,r,.205,'titan',count(22),8 if r>=.13 else 0)
        fittings.rod(pt,pt-Y*(4.949-(4.92+.011*sin(pi/3))),r*.794,'graphite',count(24))
        fittings.rod(pt+Y*.083,pt+Y*.535,r*.84,'rib',count(16))
        fittings.flange(pt+Y*.529,Y,r*.94,.124,'titan',count(20),6)
        d=.81+z*.453
        pipe(hoses,[pt+Y*.45,pt+Y*d,P(x*1.102+.211,d+.841,pt.z*1.18),P(x*1.46+.893,3.196,pt.z*1.267)],r*.74,'pipe',.217)
    for y in (2.39,4.291):
        for z in (-1.167,1.076):
            sleeves.box((.28,y,z),(2.846,.251,.24),'rail')
            sleeves.beam((-1.042,y,z),(2.008,y+1.162,z+.294*(1 if z>0 else -1)),.13,.18,Z,'web')
    sleeves.poly(round_rect(.654,0,2.572,1.211,.183,5),Y*2.834,X,Z,Y*2.632,'armTop')
    for i in range(11):
        heads.box((1.963,3.114+i*.173,-.079),(.075,.109,.939),'graphite')
    sleeves.finish('U14   Head carrier and receiver barrels',c,bridge,loc=base,rot=(0,0,-PHASE),bevel=.013)
    heads.finish('U15   Guide housing detail',c,bridge,loc=base,rot=(0,0,-PHASE))
    stripe(panel,P(0,.458,.98),(X,Z,-Y),1.31,.229)
    panel.finish('U08   Ship coupling platen',c,plug,bevel=.011)
    fittings.finish('U09   Registered ship fittings',c,plug)
    hoses.finish('U10   Telescoping return tails',c,plug)
    return bridge,plug,n

def booster_mate(c,p):
    q=anchor('B12 QD   /   Slide',c,p,loc=P(0,5.361,LOWER),size=1.1)
    a=Mesh('rail');b=Mesh('titan');h=Mesh('pipe')
    a.poly(round_rect(0,-.031,1.644,1.234,.16,4),.175*Y,X,Z,Y*.37,'armTop')
    a.poly(round_rect(0,-.017,1.538,1.108,.15,4),.116*Y,X,Z,Y*.105,'graphite')
    for sign in (-1,1):
        for z,r in [(-.291,.077),(.269,.097),(-.012,.196)]:
            p1=P(sign*.369,.014,z)
            b.flange(p1,-Y,r,.183,'steel',24,8)
            b.rod(p1,p1-Y*.099,r*.732,'graphite',22)
            b.rod(p1,p1-Y*.071,r*.886,'titan',22)
            b.flange(p1-Y*.052,-Y,r*.971,.043,'joint',20)
            b.rod(p1+Y*.131,p1+Y*.572,r*.833,'rib',20)
            pipe(h,[p1+Y*.526,p1+Y*1.49,p1+P(sign*.33,1.847,-.497),p1+P(sign*.311,1.847,-2.439)],r*.84,'pipe',.471)
        a.box((sign*.871,1.751,-.038),(.29,2.866,.473),'armTop')
        a.box((sign*.81,.498,.015),(.563,.416,1.194),'rib')
        for z in (-.331,.331):
            b.rod((sign*.93,.566,z),(sign*.93,2.868,z),.136,'titan',18)
            b.flange((sign*.93,.816,z),Y,.168,.144,'web',20,9)
        for j in range(3):
            x=(1.105+j*.096)*sign
            pipe(h,[(x,.51,.328),(x,.51,.691),(x,1.17,.796),(x,2.498,.44)],.037,'red' if j==2 else 'graphite')
    carriage=Mesh('rail')
    for s in (-1,1):
        carriage.box((s*.871,8.51,-.04),(.452,1.732,.653),'joint')
        carriage.box((s*.68,7.64,-2.779),(.795,1.62,1.711),'wash')
        for z in (-.331,.331):
            carriage.rod((s*.93,7.52,z),(s*.93,9.37,z),.195,'bogie',18)
            carriage.flange((s*.93,7.57,z),-Y,.238,.163,'rail',18,9)
        for t in (7.81,8.87):
            carriage.beam((s*.841,t,-.16),(s*2.16,t,-2.11),.275,.416,Y,'armTop')
            carriage.box((s*.88,t,-1.324),(.41,.218,2.481),'rail')
    carriage.finish('U16   Booster socket and guides',c,p,loc=Z*LOWER,bevel=.021)
    stripe(a,P(0,.172,.666),(X,Z,-Y),1.269,.174)
    a.finish('U11   Booster service carriage',c,q,bevel=.012)
    b.finish('U12   Booster coupling faces',c,q)
    h.finish('U13   Flexible tails',c,q)
    return q
def build(c,p):
    group=collection('G6   /   Service arms   服务接口',c,3)
    arm,head,n=main_arm(group,p)
    b=booster_mate(group,p)
    r=lift.arms(c,p)
    r.update(bridge=arm,head=head,normal=n,plug=b)
    return r

def pose(sc,r,flight=None):
    """Visual key poses for comparison, without replicated flight timing.
    Carriage and lift cable keys are paired. In the second scene the B12
    datum is a direct child of the yoke, so it stays on its support at subframes.
    """
    sc.frame_start=1;sc.frame_end=240;sc.render.fps=30
    dock=r['head'];n=r['normal']
    offset=dock.location.copy()
    extension=1.636
    if flight is None:
        start=mirror_keys([(1,0.),(15,0.),(46,extension),(117,extension)])
        for j in (0,1):
            channel(dock,'location',j,[(f,offset[j]+n[j]*v) for f,v in start])
        channel(r['bridge'],'rotation_euler',2,mirror_keys([(1,0),(49,0),(103,QPARK),(119,QPARK)]))
        channel(r['plug'],'location',1,mirror_keys([(1,5.361),(29,5.361),(61,6.152),(117,6.152)]))
        angles=mirror_keys([(1,2.55),(15,2.55),(94,13.5),(116,13.5)])
        travel=mirror_keys([(1,PARK),(41,PARK),(105,PARK-3.963),(116,PARK-3.963)])
        captions=[(1,'STACK   整箭就位'),(46,'SLIDE   插头脱开'),(112,'CLEAR   塔臂让开'),
                  (144,'RETURN   塔臂回转'),(194,'ALIGN   接口对准'),(226,'STACK   接口复位')]
        sc['motion']='Inspection of the two sliding interfaces and tower arms. The vehicle stays on the table.'
    else:
        dock.location=offset+n*extension
        r['bridge'].rotation_euler.z=QPARK
        r['plug'].location.y=6.152
        angles=[(1,13.5),(32,13.5),(105,0.),(240,0.)]
        travel=[(1,LAND),(132,LAND),(144,LAND-.54),(159,LAND-.422),(176,LAND-.422),
                (226,LAND-3.008),(240,LAND-3.008)]
        flight.parent=r['hoist']
        gaps=[(1,8.65),(26,8.078),(64,5.29),(104,1.617),(132,0.),(240,0.)]
        channel(flight,'location',2,[(f,d-CONTACT) for f,d in gaps])
        captions=[(1,'APPROACH   下降示意'),(32,'CLOSE   双臂合拢'),(105,'READY   支承就位'),
                  (132,'SEAT   捕获销接触'),(159,'HOLD   托住助推器'),(226,'LOWER   下移检查')]
        sc['motion']='Last few metres to the rail. Poses only, no propulsion or dynamics. No ship or hot-stage ring on B12.'
    channel(r['hoist'],'location',2,travel)
    channel(r['cables'],'scale',2,[(f,HEAD+2.31-h+.303) for f,h in travel])
    for s,k in ((-1,'L'),(1,'R')):channel(r[k],'rotation_euler',2,[(f,s*a*D) for f,a in angles])
    for f,t in captions:sc.timeline_markers.new(t,frame=f)
    sc.frame_set(1 if flight is None else 159)
    mark('Posed '+sc.name)
