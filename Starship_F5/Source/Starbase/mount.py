"""Pad A: flared shielded feet, annular table, the 20 support stations,
deluge surface and aft service enclosure. Approximate exterior display shapes.
"""
from yard import *

def foundations(c,p):
    a=Mesh('concrete');panels=Mesh('post');trim=Mesh('web');rinse=Mesh('pipe')
    # One massive splayed leg. Rotate the bolted shielding around the launch axis.
    def rect(r,z,w,d):
        return [Y*(-r+j*d*.5)+X*i*w*.5+Z*z for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    a.box((0,-9.32,.305),(5.31,5.32,.83),'scorched')
    a.loft([rect(9.32,.67,4.89,4.81),rect(9.32,1.04,4.89,4.81),rect(9.15,1.55,3.82,3.791)],'concrete')
    rows=[(9.22,1.046,3.52,3.57),(8.70,5.943,3.33,3.17),
          (7.16,15.97,3.19,2.81),(7.201,16.87,3.48,3.13),(7.204,17.38,3.58,3.36)]
    a.loft([rect(*row) for row in rows],'scorched')
    def face(r,z,w,d,side,thick=.065):
        if side==0:return rect(r+d*.5+.071,z,w+.133,thick)
        if side==3:return rect(r-d*.5-.05,z,w+.141,thick)
        return [v+X*(w/2+.047)*side for v in rect(r,z,thick,d+.188)]
    for j in range(3):
        u,v=rows[j],rows[j+1]
        L=3 if j==0 else 6 if j==1 else 1
        def sample(t):return [lerp(x,y,t) for x,y in zip(u,v)]
        for s in (-1,1,3,0):
            for i in range(L):
                if s==0 and j==1 and 1<=i<=4:
                    # Small access spandrel in the shield. Steel ribs behind it.
                    r,z,w,d=sample((i+.5)/L)
                    trim.box((0,-r-d*.5-.062,z),(2.83,.069,1.68),'soot')
                    for x in (-1.055,-.38,.38,1.055):
                        p1,p2=[sample((i+k)/L) for k in (.0,1.)]
                        def facep(pt):return P(x,-pt[0]-pt[3]*.5-.137,pt[1])
                        trim.beam(facep(p1),facep(p2),.086,.135,Y,'web')
                    trim.box((0,-r-d*.5-.14,z+.36),(2.83,.071,.143),'joint')
                    for sg in (-1,1):
                        trim.box((1.413*sg,-r-d*.5-.136,z),(.345,.144,1.68),'shield')
                    continue
                m0,m1=sample((i+.005)/L),sample((i+.995)/L)
                material=['table','shield','scorched'][(i+2*j+abs(s))%3] if s==3 else ('post' if s else 'table')
                panels.loft([face(*m0,s),face(*m1,s)],material)
                if not g.WEB:
                    if s in (1,-1):
                        r,z,w,d=sample((i+.87)/L)
                        for t in range(7):
                            trim.bolt((s*(w/2+.083),-r+d*(t-3)/7.,z),X*s,.026,'wash')
                    else:
                        r,z,w,d=sample((i+.91)/L)
                        for t in (-1.19,-.635,0,.635,1.19):
                            trim.bolt((t,-r+(-d*.5-.108 if s==0 else d*.5+.091),z),Y*(-1 if s==0 else 1),.029,'wash')
        for sg in (-1,1):
            for side in (-1,1):
                def edge(row):
                    r,z,w,d=row;return P(sg*(w/2+.041),-r+side*(d/2+.104),z)
                trim.beam(edge(u),edge(v),.15,.117,X,'rail')
    for x in (-1.718,1.718):
        pipe(rinse,[(x,-10.72,.416),(x,-10.77,1.411),(x,-10.067,5.60),(x,-8.512,16.395),(x,-7.71,16.877)],.129,'rail')
    for h,w,r in [(6.,3.285,8.73),(15.99,3.184,7.25)]:
        trim.box((0,-r-1.585,h),(w+.23,.213,.206),'web')
    for x in (-2.07,-1.31,1.31,2.07):
        for y in (-11.291,-7.263):
            a.rod((x,y,1.032),(x,y,1.22),.101,'web',6,s=False)
    props=[a.finish('M01   Plinth and reinforced column   A',c,p,bevel=.035),
        panels.finish('M02   Sacrificial covers   A',c,p,bevel=.009),
        trim.finish('M03   Column splices   A',c,p),
        rinse.finish('M04   Corners   A',c,p)]
    for ob in props:
        ob.rotation_euler.z=pi/6
        for j in range(1,6):instance(ob,ob.name[:-1]+chr(65+j),c,p,rot=(0,0,pi/6+j*pi/3))

def table(c,p):
    table=Mesh('web');metal=Mesh('table');panels=Mesh('table')
    pipes=Mesh('steel');detail=Mesh('bolt');deck=Mesh('rail')
    h=DECK
    # Open central aperture. The lip stops outside all engine and skirt geometry.
    table.lathe([(8.64,h-3.16),(8.64,h-2.84),(8.418,h-2.73),(8.41,h-.93),
        (8.756,h-.866),(8.745,h-.512),(6.998,h-.225),(5.638,h-.225),
        (5.484,h-.402),(5.484,h-2.883),(5.847,h-3.039),(7.277,h-3.165)],
        'graphite',count(240,100),wrap=True)
    for r,s,a,b,mat in [(5.15,5.644,-.535,-.381,'joint'),(5.286,5.802,-2.94,-2.604,'wash'),
                        (5.354,5.706,-2.61,-.512,'shield'),(8.14,8.652,-3.118,-2.872,'web'),
                        (8.412,8.804,-.733,-.524,'joint'),(7.172,8.836,-3.46,-3.252,'web')]:
        table.ring(r,s,h+a,h+b,mat,count(220,100),bevel=.022)
    for i in range(20):
        a=i*pi/10
        u,v,_=basis(a)
        # Joints between individually coloured outer covers.
        def lip(q,z,r,delta):
            return [C(a+t*(pi/20-delta),d,z) for d,t in ((q,-1),(r,-1),(r,1),(q,1))]
        tint=['faded','table','table','shield','table','faded','table'][(i*13+2)%7]
        panels.loft([lip(8.612,h-3.01,9.06,.0015),lip(8.59,h-.525,9.06,.0015),
                     lip(7.82,h+.242,7.93,.0015)],tint)
        panels.loft([lip(5.19,h-.16,7.924,.001),lip(5.19,h+.238,7.933,.001)],'post' if i%3 else 'rail')
        metal.rbox(a,8.85,h-3.072,(.526,2.821,.135),'wash')
        metal.rbox(a,8.946,h-.547,(.091,2.823,.094),'rail')
        for t in (-1,1):
            metal.rbox(a,8.961,h-1.742,(.075,.073,2.469),'rail',1.357*t)
            if not g.WEB:
                for j in range(6):
                    detail.bolt(C(a,9.004,h-.742-j*.403)+v*1.362*t,u,.025,'graphite')
        for s in (-1,1):
            metal.rbox(a,6.694,h+.249,(1.733,.086,.034),'wash',s*.49)
            metal.rbox(a,6.652,h+.285,(1.741,.042,.069),'web',s*.532)
        metal.rbox(a,6.838,h+.261,(1.543,.901,.064),'joint')
        metal.rbox(a,6.84,h+.30,(1.413,.768,.043),'rib')
        for d in (-.541,.531):
            metal.rbox(a,6.84+d,h+.338,(.14,.57,.051),'wash')
        if not g.WEB:
            for j in range(7):detail.rbox(a,6.85+j*.107-.31,h+.326,(.019,.546,.018),'web')
        # An equipment box and layered cable trays below the overhang.
        ma=['shield','steel','rail','rib'][i%4]
        metal.rbox(a,6.245,h-3.453,(1.234,1.263,.764),ma)
        metal.rbox(a,6.253,h-3.857,(1.37,1.115,.082),'web')
        for x in (-.38,.38):
            q=C(a,6.33,h-3.916)+v*x
            metal.rod(q+Z*.077,q-Z*.086,.156,'titan',16)
            metal.rod(q-Z*.08,q-Z*.136,.075,'graphite',16)
        if not g.WEB:
            for j in range(6):
                detail.rbox(a,6.876,h-3.333-.055*j,(.029,.858,.026),'graphite')
            for t in (-1,1):
                pipe(pipes,[C(a,6.83,h-3.623)+v*(.45*t),C(a,7.69,h-3.627)+v*(.692*t),
                      C(a,7.771,h-3.217)+v*(1.036*t)],.047,'rib')
        for x in (-1.,1.):
            t=1.174*x
            m=C(a,8.538,h-3.04)+v*t
            metal.beam(m,m-u*1.36-Z*.763,.132,.157,Z,'rail')
            metal.rbox(a,8.178,h-3.34,(1.168,.092,.827),'web',t)
    # Wrapped feed headers and support purlins below the table.
    for i in range(96):
        a=i*TAU/96
        table.rbox(a,5.307,h-1.523,(.178,.093,2.233),'web')
        if i%4==0:metal.rbox(a,8.378,h-3.653,(1.045,.113,.852),'graphite')
    for i,(r,zz,d) in enumerate([(8.576,-3.365,.124),(8.481,-3.727,.212),(7.323,-3.527,.136),(6.192,-3.083,.173),
                     (5.448,-3.069,.11),(8.298,-3.96,.079)]):
        pipes.torus(r,d,h+zz,'steel' if i%3 else 'rail',count(192),count(10,6))
        if not g.WEB:
            for j in range(20):coupling(detail,C((j+.05)*TAU/20,r,h+zz),tangent((j+.05)*TAU/20),d,'steel',0)
    for i in range(12):
        a=(i+.5)*TAU/12
        u,v,_=basis(a)
        q=C(a,8.21,h-3.956)
        deck.rbox(a,8.343,h-3.723,(.76,.405,.533),'joint')
        flood(deck,q,u-Z*1.28,.521,'cool')
    table.finish('M05   Table   /   Inner annulus',c,p)
    panels.finish('M06   Table   /   Twenty sloping shells',c,p,bevel=.014)
    metal.finish('M07   Service covers and underframes',c,p,bevel=.009)
    pipes.finish('M08   Exposed header lines',c,p)
    detail.finish('M09   Header joints, seams and bolts',c,p)
    deck.finish('M10   Annular work lights',c,p)

def seats(c,p):
    # In this study every support shoe reaches the underside of the B42 skirt
    # at R = 4.56 ... 4.71 m. Shoe azimuths alternate with the outer nozzles.
    r=Mesh('joint');k=Mesh('steel');qd=Mesh('wash');h=DECK
    a=pi/20
    u,v,w=basis(a)
    def q(r,t,z):return u*r+v*t+Z*(h+z)
    r.rbox(a,5.155,h-.685,(.603,.747,1.246),'wash')
    for s in (-1,1):
        x=s*.278
        r.poly([(4.656,-.08),(5.61,-.08),(5.57,-1.022),(5.204,-1.099),(4.743,-.288)],
            q(0,x,0),u,Z,v*s*.118,'rail')
        q1=q(5.058,.333*s,-.299)
        r.flange(q1+v*s*.09,v*s,.166,.106,'graphite',count(18),7)
        r.rod(q1+v*s*.079,q1+v*s*.119,.101,'titan',count(18))
    k.rbox(a,4.808,h-.121,(.49,.53,.157),'joint')
    k.rbox(a,4.677,h-.0325,(.206,.477,.065),'titan')
    k.rbox(a,4.673,h-.141,(.158,.336,.051),'rib')
    k.rbox(a,5.067,h-.105,(.331,.46,.189),'steel')
    k.rod(q(4.894,0,-.197),q(5.011,0,-1.332),.081,'titan',14)
    k.rod(q(4.976,0,-.89),q(5.158,0,-2.31),.112,'rail',14)
    for z in (-1.12,-1.86,-2.17):
        j=(abs(z)-.89)/1.42
        x=lerp(4.976,5.158,j)
        k.rod(q(x,0,z-.03),q(x,0,z+.03),.135,'titan',14)
    r.rbox(a,5.211,h-2.30,(.468,.367,.369),'graphite')
    # Twenty small outboard umbilical housings recessed into the ring.
    qd.rbox(0,5.169,h-.977,(.431,.925,2.043),'wash')
    qd.rbox(0,4.979,h-.555,(.185,.686,1.269),'rail')
    qd.rbox(0,4.901,h-.334,(.068,.529,.701),'joint')
    for x in (-.129,.129):
        qd.flange(P(x,-4.86,h-.259),Y,.122,.073,'titan',16,6)
        qd.rod(P(x,-4.865,h-.259),P(x,-4.837,h-.259),.073,'graphite',14)
        pipe(qd,[(x,-4.923,h-.887),(x,-4.923,h-1.262),(x,-5.042,h-1.476),(x,-5.073,h-2.33),(x,-5.315,h-2.62)],.047,'pipe')
    if not g.WEB:
        for z in (-.98,-1.38,-1.77,-2.08):qd.rbox(0,5.058,h+z,(.264,.563,.054),'graphite')
        for x in (-.229,.229):
            for z in (-.598,-.151):qd.bolt((x,-4.847,h+z),Y,.023)
    for ob in (r.finish('M11   Cradle  /  01',c,p,bevel=.006),k.finish('M12   Clamping shoe  /  01',c,p,bevel=.004),
               qd.finish('M13   Peripheral receiver  /  01',c,p,bevel=.004)):
        for j in range(1,20):
            instance(ob,ob.name[:-2]+'%02d'%(j+1),c,p,rot=(0,0,j*pi/10))

def deluge(c,p):
    # Scorched flat central plate. Perforations are a visual surface treatment.
    a=Mesh('scorched');b=Mesh('rail');holes=Mesh('soot');duct=Mesh('shield')
    a.cyl(13.762,-.058,.176,'scorched',count(144,72))
    a.cyl(8.261,.15,.401,'graphite',count(132,66))
    a.cyl(7.026,.4,.483,'wash',count(132,66))
    a.cyl(3.633,.473,.497,'scorched',count(132,66))
    for j in range(6):
        angle=j*pi/3
        u,v,_=basis(angle)
        a.rbox(angle,9.051,.314,(8.62,4.792,.253),'wash')
        for t in (-1,1):
            b.rbox(angle,10.33,.468,(6.24,.089,.099),'rail',2.311*t)
            b.rbox(angle,8.62,.484,(4.103,.072,.075),'rail',1.073*t)
        for h in [7.19,9.65,11.734,13.34]:
            b.rbox(angle,h,.443,(.049,4.33,.024),'joint')
        b.rbox(angle,3.31,.492,(6.531,.098,.035),'wash')
        for t in (-1,1):
            b.rbox(angle+.257*t,4.58,.493,(4.628,.089,.033),'joint')
            for x in np.arange(.19,2.09,.39 if not g.WEB else .66):
                b.rbox(angle,11.427,.482,(1.243,.058,.098),'graphite',t*x)
        # Three large shielded water conduits leave the plate on alternating sides.
        if j in (1,3,5):
            for t in (-1,1):
                edge=(t*.904)
                q=u*13.156+v*edge+Z*.544
                duct.rod(q,q+u*6.23,.599,'pipe',count(20,10))
                elbow=q+u*6.14
                pipe(duct,[elbow-u*.195,elbow+u*.553,elbow+u*.553-Z*1.42],.584,'rail',.58)
                coupling(duct,q+u*4.332,u,.606,'rail',12)
            a.rbox(angle,16.29,.73,(6.02,4.291,1.401),'scorched')
            a.rbox(angle,16.365,1.46,(5.881,4.327,.158),'shield')
            for z in range(6):b.rbox(angle,13.616+z*1.072,1.562,(.055,4.353,.058),'steel')
    for r in [3.633,6.944,8.16]:b.ring(r-.06,r,.43,.503,'rib',count(128,72))
    if not g.WEB:
        for j in range(1,32):
            r=j*.207
            n=6*j
            z=(.497 if r<3.628 else .483)+.0042
            for i in range(n):
                a1=(i+.5*(j%2))*TAU/n
                p0=C(a1,r,z)
                if abs(math.sin(3*a1))*r<.22:continue
                holes.patch([p0+P(a*.044,b*.044) for a,b in circle(7)],'soot')
        holes.finish('M16   Deluge dot pattern',c,p)
    a.finish('M14   Water deflector  /  six wings',c,p,bevel=.016)
    b.finish('M15   Deck seams and ribs',c,p)
    duct.finish('M17   Feed ducts',c,p)

def cabinet(c,p):
    # The +Y tower-facing doghouse is open towards the booster service plate.
    a=Mesh('wash');b=Mesh('web');pipes=Mesh('pipe');guardrails=Mesh('rail')
    z=LOWER
    for s in (-1,1):
        def wall(x):
            return [P(s*x,y,z+h) for y,h in [(5.692,-4.37),(9.89,-4.51),(10.07,-3.73),(9.65,.764),
                   (8.616,1.20),(6.62,1.16),(5.712,-.62)]]
        pts=wall(2.16)
        a.extrude(pts,X*s*.108,'shield' if s==1 else 'table')
        for k in range(len(pts)):
            b.beam(pts[k]+X*s*.115,pts[(k+1)%len(pts)]+X*s*.115,.124,.141,X,'rail')
        for j in range(3):
            b.beam(P(s*2.29,6.455+j*1.31,z-4.29),P(s*2.29,6.623+j*1.272,z+.946),.097,.14,X,'rail')
        for j in range(12):
            for i in range(3):
                if not g.WEB:b.bolt(P(s*2.27,6.593+i*1.335,z-3.848+j*.41),X*s,.033,'wash')
        rolled(b,P(2.172*s,9.381,16.212),P(2.172*s,9.656,z+.68),.22,.252,Y,'rail','joint')
        rolled(b,P(2.19*s,6.846,17.015),P(2.172*s,10.48,19.228),.355,.344,Y,'rail')
        rolled(b,P(2.22*s,9.333,19.4),P(2.22*s,13.384,1.051),.43,.49,X,'rail')
        for j in range(4):
            q=P(s*(.425+j*.427),11.06,1.818)
            h0=z-3.15+j*.689
            r=(.18,.143,.106,.081)[j]
            pipe(pipes,[q-Y*.887-Z*2.15,q+Y*.927,q+Y*.712+Z*11.,P(q.x,10.562,h0),
                P(q.x,9.291,h0+.28),P(q.x,7.04,h0+.312)],r,'pipe' if j!=2 else 'rib',.538)
            for h in (3.,12.43,16.74):coupling(pipes,P(q.x,11.99-(h-1.88)*.032,h),Z,r,'steel',8)
        for j in range(4):
            a.box((s*1.676,9.51,z-3.844+j*.976),(.798,.302,.743),'rib')
    a.box((0.,7.59,z+1.128),(4.417,2.199,.178),'wash')
    a.box((0.,7.84,z-4.467),(4.51,4.79,.274),'web')
    a.box((0.,9.533,z-.21),(4.288,.224,1.534),'rail')
    for t in np.arange(-1.93,2.01,.502):
        b.beam(P(t,6.61,z+1.198),P(t,8.68,z+1.206),.141,.068,Z,'rail')
        b.beam(P(t,8.63,z+1.178),P(t,9.632,z+.743),.124,.066,Z,'rail')
        b.beam(P(t,5.72,z-.59),P(t,6.642,z+1.134),.12,.094,Z,'rail')
    for s in (-1,1):stripe(a,P(s*1.72,5.709,z-2.163),(X,Z,-Y),.806,.381)
    tread(guardrails,(0,10.812,z-4.46),(6.166,1.332,.168))
    guard(guardrails,P(-3.05,11.391,z-4.401),P(3.05,11.391,z-4.401),1.147,1.484,'steel','railYellow')
    ladder(guardrails,P(-2.864,11.38,1.1),P(-2.864,11.38,z-4.46),Y)
    a.finish('M18   Aft service enclosure',c,p,bevel=.023)
    b.finish('M19   Shield ribs and walk-off braces',c,p)
    pipes.finish('M20   Aft vertical feeds',c,p)
    guardrails.finish('M21   Maintenance ladder',c,p)
def build(c,p):
    m=collection('G1   /   Orbital launch mount   发射台',c,2)
    q=anchor('M   /   Launch mount',m,p,size=1.86)
    foundations(m,q);table(m,q);seats(m,q);deluge(m,q);cabinet(m,q)
    mark('Launch mount complete')
