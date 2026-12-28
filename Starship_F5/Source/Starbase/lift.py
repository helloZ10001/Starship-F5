"""Traveling carriage, steel catcher trusses and the two service connections."""
from yard import *

def carriage(c,p):
    frame=Mesh('arm');plate=Mesh('bogie');grate=Mesh('rail');roll=Mesh('joint')
    # C-shaped yoke embracing three tower chords. Open at the back.
    for z in (-1.728,-23.254):
        for s in (-1,1):
            A=P(s*1.46,21.89,z);B=P(s*10.64,30.878,z);E=P(s*10.64,TG+3.66,z)
            for h in [-.775,.737]:
                for a,b in [(A,B),(B,E)]:
                    boxrail(frame,a+Z*h,b+Z*h,.673,.556,Z,'bogie','armTop')
            for a,b in [(A,B),(B,E)]:
                u=unit(b-a);n=unit(Z.cross(u))*s*-1
                guard(grate,a+Z*1.062+n*.652,b+Z*1.062+n*.652,1.04,1.433,'armTop','joint')
                tread(grate,(a+b)*.5+Z*1.103+n*.104,((b-a).length,1.226,.135),(u,n,Z),ma='armTop',cross=True)
                for j in range(6):
                    mid=a.lerp(b,j/6.)
                    q=a.lerp(b,(j+1)/6.)
                    slope=1 if j%2 else -1
                    frame.rod(mid+Z*.706*slope,q-Z*.706*slope,.142,'arm',count(12))
            for a in [A,B,E]:
                plate.box(a,(1.064,1.226,2.461),'armTop')
                for d in (-1,1):plate.box(a+Z*d*1.21,(1.227,1.373,.091),'rail')
            q=P(s*10.644,TG+1.781,z)
            plate.box(q,(1.282,2.25,1.981),'armTop')
            plate.box(q+X*s*.685,(.261,2.0,1.63),'rail')
            for k in range(9):plate.box(q+X*s*.828+Z*(k-4)*.144,(.06,1.68,.069),'wash')
        boxrail(frame,P(-2.67,21.826,z),P(2.67,21.826,z),1.17,1.97,Z,'bogie','arm')
        for i in (0,1,3):
            a=i*pi/2
            u,v,_=basis(a)
            q=TOWER+u*(DIAG+1.292)+Z*z
            # Terminations for the two free runs at each of seven grooves.
            if z>-2.:
                plate.box(q+u*.183+Z*1.191,(.494,1.992,.269),'armTop',(u,v,Z))
                for j in range(-3,4):
                    tops=q+u*.18+Z*1.249+v*.238*j
                    roll.rod(tops-Z*.244,tops+Z*.285,.109,'rail',12)
                    roll.rod(tops+Z*.18,tops+Z*.239,.124,'joint',8)
            # Wear guides, grooved wheels and retaining forks.
            for t in (-1,1):
                plate.box(q+v*.548*t+u*.372,(1.194,.278,2.871),'bogie',(u,v,Z))
                for j in (-1,1):
                    x=q+u*.271+Z*.77*j
                    roll.rod(x-v*.336,x+v*.336,.288,'titan',20)
                    roll.donut(x,v,.283,.048,'rail',24,6)
                    roll.rod(x+v*.456*t,x+v*.806*t,.215,'armTop',18)
                    roll.flange(x+v*.861*t,v*t,.25,.136,'steel',20,7)
            for j in range(3):
                plate.box(q+u*.673+Z*(j-1)*1.178,(.62,1.427,.221),'armTop',(u,v,Z))
    for s in (-1,1):
        for t in (-1,1):
            a=P(s*1.613,21.866+.48*t,-23.633)
            b=P(s*2.65,21.54+.48*t,-1.035)
            boxrail(frame,a,b,.761,.617,X,'arm','armTop')
            if t>0:
                for k in range(9):
                    q=a.lerp(b,(k+.31)/9)
                    frame.box(q,(1.157,1.686,.168),'joint')
        for i in range(9):
            zz=-22.275+i*2.31
            x=s*(1.66+.106*i)
            frame.beam(P(x,22.25,zz),P(x+.126*s,21.43,zz+2.33),.255,.26,X,'armTop')
        for start,end in [(P(s*9.568,29.893,-22.665),P(s*2.371,22.443,-1.316)),
                           (P(s*2.295,22.402,-23.84),P(s*9.955,29.772,-1.317))]:
            frame.rod(start,end,.131,'arm',count(14))
        for k in range(3):
            x=s*(1.882+k*.208)
            pipe(roll,[(x,20.9,-23.541),(x+.531*s,20.78,-17.),(x+.66*s,20.77,-5.76),
                       (x+.931*s,20.87,-2.26)],.07 if k==0 else .045,'graphite' if k else 'rib')
    for z in (-23.854,-1.86):
        for t in np.arange(-1.76,1.761,.424):
            roll.rod((t-.149,20.648,z+.912),(t+.143,20.648,z+.912),.662,'graphite',24)
            roll.donut((t,20.648,z+.912),X,.632,.088,'rail',count(22),6)
            for y in (20.121,21.184):plate.box((t,y,z+.88),(.096,.172,1.434),'joint')
    frame.finish('C01   Carriage  /  Twin yokes and spine',c,p,bevel=.014)
    plate.finish('C02   Carriage  /  Skates and retainers',c,p,bevel=.013)
    grate.finish('C03   Carriage  /  Open galleries',c,p)
    roll.finish('C04   Carriage  /  Bearings and hoses',c,p)

def rope_array(c,base):
    m=Mesh('graphite')
    # Axial scaling changes the straight free length. The end sheaves stay round.
    for j in (0,1,3):
        a=pi/2*j;u,v,_=basis(a)
        for t in range(-3,4):
            for r in (1.417,1.529):
                q=TOWER+u*(DIAG+r)+.238*t*v
                m.rod(q-Z,q,.031,'graphite' if r<1.499 else 'wash',8)
    o=m.finish('C05   Hoist  /  free vertical span',c,base,loc=Z*(HEAD+2.31))
    return o

def truss(c,p,s):
    # Work in the nominal closed pose. Move the origin to the hinge when writing.
    pivot=P(s*HX,HY,0)
    q=lambda x,y,z:P(s*x,y,z)
    a=Mesh('arm');br=Mesh('bogie');hub=Mesh('armTop');trim=Mesh('joint')
    top=-1.005;base=-5.832
    corners=[17.38,12.72,8.078,3.437,-1.204,-5.845,-10.486]
    inner=5.586;outer=8.546
    for j,x in enumerate([inner,outer]):
        def side(y):
            # Short taper on the older, long arms of Tower A.
            return x if j==0 else x-(max(0.,-y-6.42)*.126)
        for h in [top,base]:
            size=(.568,.61) if h==top else (.52,.57)
            for y,b in zip(corners,corners[1:]):
                boxrail(a,q(side(y),y,h),q(side(b),b,h),*size,Z,'arm','armTop')
            boxrail(a,q(side(17.38),17.38,h),q(2.758,21.441,h),.756,.731,Z,'arm','rail')
        for i,(y,t) in enumerate(zip(corners,corners[1:])):
            # Alternating compression struts and thinner tension ties.
            if i in (2,3,4,5):
                v0=q(side(y),y,top);v1=q(side(t),t,base)
            else:
                v0=q(side(y),y,base);v1=q(side(t),t,top)
            a.rod(v0,v1,.242 if i!=3 else .294,'arm',count(18))
            dx=unit(v0-v1)
            for sign,start in [(-1,v0),(1,v1)]:
                a.rod(start+dx*.269*sign,start+dx*.853*sign,.272,'armTop',count(16))
            if i in (0,3,5):
                a.rod(q(side(y),y,-1.131),q(side(y),y,-5.804),.183,'armTop',count(16))
            elif j==1:
                a.rod(q(side(y),y,-1.15),q(side(y),y,-5.81),.143,'bogie',count(16))
        a.rod(q(side(corners[-1]),corners[-1],top),q(side(corners[-1]),corners[-1],base),.244,'arm',count(18))
        for i,y in enumerate(corners):
            for h in [top,base]:
                br.box(q(side(y),y,h),(.696,.834,.766),'armTop')
                if j==1:
                    br.box(q(side(y)+.369,y,h),(.062,.748,.618),'arm')
                    for t in (-1,1):
                        for u in (-1,1):trim.bolt(q(side(y)+.408,y+t*.265,h+u*.209),s*X,.042)
    for i,y in enumerate(corners):
        x=outer-max(0.,-y-6.42)*.126
        for h in [top,base]:
            a.rod(q(inner,y,h),q(x,y,h),.193 if h==top else .175,'arm',count(16))
            if i>0:a.rod(q(inner,y,h),q(x,corners[i-1],h),.145,'armTop',count(16))
        if i%2==0:a.rod(q(inner,y,base),q(x,y,top),.137,'bogie',count(14))
    # Hinge cylinder and lower truss seat.
    cyl0=q(HX,HY,0)
    hub.rod(cyl0-Z*6.9,cyl0-Z*.172,.799,'armTop',count(36,18))
    for h in [-6.854,-5.822,-1.198,-.321]:
        hub.flange(cyl0+Z*h,Z,.984,.223,'rail',count(38,20),16)
    hub.rod(cyl0-Z*.593,cyl0+Z*.053,.501,'joint',24)
    hub.cyl(.384,-.04,.156,'web',24,cyl0.xy)
    low=q(HX,HY,-22.998)
    for dy,x in [(0.,HX),(-.666,2.84)]:
        a.rod(q(x,HY+dy,-6.04),q(x,HY+dy,-22.975),.507,'arm',count(18))
    for h in np.arange(-20.47,-6.,3.55):
        hub.rod(q(HX,HY,h),q(HX,HY,h+.428),.586,'joint',20)
        hub.rod(q(HX+.326,HY-.671,h),q(HX+.326,HY-.671,h+.428),.595,'rail',20)
    hub.rod(low-Z*1.013,low+Z*1.584,.851,'armTop',count(30))
    hub.flange(low+Z*1.46,Z,.985,.316,'rail',count(28),13)
    # A deep foot triangle distributes the shape down to the lower bearing.
    a.rod(low,q(5.601,12.72,base),.485,'arm',count(22))
    a.rod(low,q(8.53,12.72,base),.389,'arm',count(20))
    a.rod(q(2.664,20.78,-16.168),q(5.6,12.72,base),.207,'armTop',count(16))
    a.rod(q(2.692,21.,-22.96),q(8.562,17.38,-5.858),.236,'arm',count(18))
    a.rod(q(2.775,21.239,base),q(8.511,17.38,top),.243,'arm',count(16))
    for k in (-1,1):
        pt=low+X*k*.93
        hub.rod(pt-Z*.937,pt+Z*.985,.171,'joint',14)
    for j in range(5):
        t=j/5.
        x=q(2.52+3.08*t,HY+(12.72-HY)*t,-22.98+17.15*t)
        xx=unit(q(3.08,12.72-HY,17.15))
        hub.rod(x+xx*1.511,x+xx*1.834,.51,'rail',18)
    for obj,name,bev in [(a,'A01   Catch truss',.014),(br,'A02   Nodes and end plates',.013),
                         (hub,'A03   Main hinge',.013),(trim,'A04   Pin hardware',0)]:
        obj.finish(name+('   R' if s>0 else '   L'),c,p,origin=pivot,bevel=bev)

def tracks(c,p,s):
    q=lambda x,y,z:P(s*x,y,z)
    u=X*s
    pivot=q(HX,HY,0)
    rail=Mesh('joint');face=Mesh('titan');machinery=Mesh('armTop')
    lines=Mesh('graphite');plates=Mesh('web')
    # The polished run and the contact shoes occupy the narrow area immediately
    # below the catch lug. The arms never grasp the body or the grid vanes.
    rail.box(q(5.253,1.585,-.597),(.589,26.538,.50),'bogie')
    rail.box(q(4.997,1.008,-.323),(.548,24.817,.312),'armTop')
    rail.box(q(4.91,.042,-.16),(.352,22.653,.192),'wash')
    # The light booster omits 1.5 mm wear washers under the lug.
    shim=.0015 if g.WEB else 0.
    face.box(q(XEYE,0,-.044+shim*.5),(.319,3.807,.088+shim),'steel')
    # Segmented wear strips, corner bevels and the long step at the tips.
    for t in (-1,1):
        for i in range(5):
            y=t*(1.909+.886+i*1.79)
            face.box(q(XEYE,y,-.05),(.319,1.766,.09),'titan' if i%2==0 else 'rail')
            if not g.WEB:
                for dy in (-.68,-.2,.2,.68):
                    face.cyl(.031,-.015,-.003,'wash',10,q(4.99,y+dy,0).xy)
        face.box(q(4.924,t*10.933,-.119),(.37,.796,.136),'joint')
        # Seal track buffing roller.
        for y in [t*2.21,t*6.55,t*10.51]:
            rail.rod(q(4.75,y,-.218),q(5.385,y,-.218),.126,'arm',16)
            rail.rod(q(5.173,y,-.211),q(5.471,y,-.211),.09,'steel',16)
    rail.box(q(5.205,0,-.217),(.218,22.644,.223),'joint')
    for i in range(9):
        y=2.139*i-8.716
        machinery.box(q(5.8,y,-.565),(1.297,.584,.378),'armTop')
        machinery.rod(q(5.47,y-.223,-.46),q(5.47,y+.223,-.46),.211,'wash',16)
        machinery.box(q(5.336,y,-.308),(.152,.419,.316),'rib')
        if not g.WEB:
            for t in (-1,1):
                machinery.rod(q(5.172,y+.126*t,-.359),q(5.764,y+.126*t,-.359),.057,'pipe',14)
        machinery.box(q(6.096,y,-.661),(.492,.637,.378),'rail')
    # At the inner edge two industrial actuators can be read from above.
    for k in (-1,1):
        y0=k*2.96
        machinery.rod(q(5.618,y0,-.354),q(5.618,k*6.31,-.354),.188,'graphite',count(24))
        machinery.rod(q(5.618,k*6.31,-.354),q(5.618,k*8.34,-.354),.109,'titan',count(20))
        for y in [3.134,4.11,5.916,6.192,8.33]:
            machinery.flange(q(5.618,k*y,-.354),Y*k,.224,.119,'joint',16,9)
        for t in (3.06,8.31):
            center=q(5.61,k*t,-.292)
            machinery.box(center-Z*.09,(.467,.275,.54),'armTop')
            machinery.rod(center-Z*.121,center+Z*.129,.135,'steel',14)
    # Perforated maintenance strips. An outer safety line doubles as a guide
    # for the red loom running the length of the two trusses.
    for j in range(7):
        y=-8.91+3.744*j
        tread(plates,q(6.228,y,-.611),(.763,3.727,.116),ma='rib')
        for dy in (-1.73,.79):
            plates.beam(q(5.52,y+dy,-1.28),q(6.619,y+dy,-.677),.101,.113,Z,'web')
    for r in [6.69,8.281]:
        lines.rod(q(r,-9.76,-.52),q(r,16.968,-.52),.043,'graphite',9)
    for j in range(6):
        y=-10.023+j*4.55
        lines.rod(q(6.72,y,-.526),q(8.386,y,-.526),.058,'rail',10)
        lines.rod(q(8.46,y,-.92),q(8.46,y,-.467),.067,'armTop',8)
        flood(lines,q(8.516,y,-5.952),-Z-u*.62,.46,'cool')
    pipe(lines,[q(8.081,-9.648,-.412),q(8.581,-6.097,-.442),q(8.63,15.17,-.462),
                q(8.277,17.377,-.486),q(6.368,18.815,-.575),q(3.42,19.665,-.655)],.053,'red',.32)
    for j in range(12 if g.WEB else 30):
        y=-6.46+j*(22.968/(12 if g.WEB else 30))
        lines.box(q(8.62,y,-.494),(.211,.051,.261),'wash')
    for y,t in [(-10.,1),(14.3,-1)]:
        pipe(lines,[q(8.17,y,-.748),q(8.226,y,-.422),q(6.734,y,-.441),q(6.107,y+t*.616,-.51)],.052,'red',.243)
        lines.box(q(7.552,y+.317*t,-.646),(1.267,.721,.17),'web')
    # Angular lightweight heat covers and forward markers.
    for j in [-1,1]:
        pts=[q(5.92,j*.11,-.49),q(8.328,j*1.042,-.49),q(8.433,j*3.142,-.49),
            q(7.528,j*3.262,-.49),q(5.89,j*1.181,-.49)]
        plates.extrude(pts,Z*.082,'rail')
        stripe(plates,q(7.17,j*1.321,-.395),(u,Y,Z),.956,.19)
    for k in (-1,1):
        y=-10.40 if k<0 else 14.719
        plates.box(q(5.496,y,-.376),(.595,.376,.762),'graphite')
        plates.box(q(5.496,y,-.004),(.579,.386,.092),'hazard')
    for j in range(6):
        for t in (-1,1):
            y=lerp(-8.562,8.562,j/5)
            if not g.WEB:lines.bolt(q(6.417+t*.064,y,-.538),Z,.018)
    if not g.WEB:
        # Corrugated conduit next to the guide rail.
        for k in range(3):
            x=5.098+.143*k
            lines.rod(q(x,-10.36,-.93),q(x,12.978,-.93),.061,'graphite',10)
        for y in np.arange(-10.36,12.979,.157):
            lines.rod(q(5.065,y-.027,-.951),q(5.065,y+.024,-.951),.089,'joint',8)
    for obj,label,bev in [(rail,'A05   Landing rail',.009),(face,'A06   Contact plates',.003),
            (machinery,'A07   Carriages and dampers',.007),(lines,'A08   Wiring and work lamps',0.),
            (plates,'A09   Open treads and shields',0.)]:
        obj.finish(label+('   R' if s>0 else '   L'),c,p,origin=pivot,bevel=bev)
def telescopes(c,car,p,s):
    # Native target constraints keep the two rods coaxial as the arm yaws.
    # Only transforms are animated. The barrel never changes shape.
    tag='R' if s==1 else 'L'
    a=P(s*9.296,29.723,-2.095);d=P(s*8.54,17.267,-1.12)
    b=P(s*HX,HY)
    q=anchor('Ram   /   Clevis '+tag,c,car,loc=a)
    r=anchor('Ram   /   Eye '+tag,c,p,loc=d-b)
    for point,target,rod in ((q,r,False),(r,q,True)):
        source=anchor('Ram   /   '+('Rod axis' if rod else 'Barrel axis')+' '+tag,c,point,size=.16)
        constraint=source.constraints.new('DAMPED_TRACK')
        constraint.target=target;constraint.track_axis='TRACK_Z'
        mesh=Mesh('rail')
        if rod:
            mesh.cyl(.161,.11,7.83,'titan',count(20))
            mesh.cyl(.277,-.085,.72,'armTop',count(20))
            for z in (.25,.73):mesh.cyl(.308,z,z+.06,'rail',count(20))
        else:
            mesh.cyl(.296,.084,7.593,'bogie',count(24))
            for z in (.391,.687,5.181,7.319,7.594):
                mesh.flange((0,0,z),Z,.356,.137,'armTop',count(22),11)
            for x in (-.127,.127):
                pipe(mesh,[(x,.22,.786),(x,.368,.79),(x,.363,7.11),(x,.16,7.12)],.042,'rail')
        mesh.finish('A10   '+('Chrome rod' if rod else 'Yaw cylinder')+'   '+tag,c,source)
    for center,base in ((a,car),(d-b,p)):
        joint=Mesh('joint')
        joint.cyl(.437,-.713,.64,'arm',count(22))
        for z in (-.617,.52):joint.cyl(.552,z,z+.14,'armTop',count(20))
        joint.cyl(.265,.581,.817,'steel',18)
        joint.finish('A11   Swing bearing   '+tag,c,base,loc=center,bevel=.012)
def arms(c,p):
    root=collection('G4   /   Lift   塔架升降机构',c,4)
    car=anchor('C   /   Traveling carriage',root,p,loc=Z*PARK,size=1.25)
    carriage(root,car)
    ropes=rope_array(root,p)
    movers={'hoist':car,'cables':ropes}
    for s,tag in ((-1,'L'),(1,'R')):
        a=collection('G5   /   Arm '+tag+'   捕获臂',c,4)
        pivot=anchor('Arm '+tag+'   /   Yaw',a,car,loc=P(s*HX,HY,0),size=1.65)
        truss(a,pivot,s)
        tracks(a,pivot,s)
        telescopes(a,car,pivot,s)
        movers[tag]=pivot
    mark('Traveling carriage, trusses and running gear complete')
    return movers

def build(c,p):return arms(c,p)
