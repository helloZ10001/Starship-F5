"""Bolted V-braced lattice tower, three runner tracks and access systems."""
from yard import *

def footing(c,p):
    a=Mesh('concrete');b=Mesh('shield');trim=Mesh('rail')
    a.cyl(11.85,.04,.83,'concrete',8)
    a.cyl(10.97,.79,1.45,'lightcrete',8)
    # Four corners of a square, not an octagonal tower.
    ramp=DIAG+2.41
    a.loft([[C(j*pi/2,r,z) for j in range(4)] for r,z in
            [(ramp,.78),(ramp,1.76),(DIAG+.94,8.88),(DIAG+.94,Z0)]])
    for j in range(4):
        ang=j*pi/2
        a.rbox(ang,DIAG,6.1,(2.35,2.36,8.0),'concrete')
        a.rbox(ang,DIAG,9.79,(2.53,2.59,.9),'scorched')
        for s in (-1,1):
            for t in (-1,1):
                q=C(ang,DIAG+1.04*s,10.21)+tangent(ang)*1.08*t
                a.rod(q,q+Z*.31,.111,'graphite',10)
                a.rod(q+Z*.21,q+Z*.348,.157,'rail',6,s=False)
    for ang in (-45*D,45*D,135*D,225*D):
        u,v,_=basis(ang)
        if abs(ang)<pi*.5:
            for j in range(7):
                o=(j-3)*1.41
                for k in range(7):
                    z=Z0+1.46+2.92*k
                    ma=['shield','shield','scorched','shield','wash'][(k*7+j*3)%5]
                    b.rbox(ang,6.193,z,(.131,1.398,2.90),ma,o)
                    if not g.WEB:
                        for t in (-1,1):
                            for q in (-1,0,1):trim.bolt(C(ang,6.26,z+1.31*q)+v*(o+t*.596),u,.022,'wash')
                b.rbox(ang,6.273,20.312,(.081,.07,20.47),'graphite',o-.706)
            for k in range(8):b.rbox(ang,6.234,Z0+2.92*k,(.11,9.86,.058),'graphite')
        else:
            u0=C(ang,7.25,4.58)
            b.rbox(ang,7.41,4.60,(1.37,6.96,6.58),'scorched')
            b.rbox(ang,8.166,4.54,(.194,5.58,5.86),'door')
            for k in range(22):b.rbox(ang,8.284,1.83+k*.262,(.045,5.53,.026),'wash')
            b.rbox(ang,7.99,7.734,(1.75,6.86,.16),'web')
            stripe(b,C(ang,8.31,7.42),(v,Z,u),5.53,.309)
            for t in (-1,1):flood(trim,C(ang,8.52,7.629)+v*t*2.39,u-Z,.53)
    a.finish('T01   Tower foot  /  shear core',c,p,bevel=.045)
    b.finish('T02   Heat shielding  /  access gates',c,p,bevel=.012)
    trim.finish('T03   Lower fasteners and lamps',c,p)

def mast(c,p):
    a=Mesh('post');w=Mesh('web');trim=Mesh('rail');track=Mesh('rail')
    for j in range(4):
        ang=j*pi/2
        u,v,_=basis(ang)
        for k in range(8):
            z=Z0+3*PITCH*k
            a.rbox(ang,DIAG,z+1.5*PITCH,(1.412,1.45,3*PITCH-.021),'post')
            for sign in (-1,1):
                a.rbox(ang,DIAG-.04,z+1.5*PITCH,(1.51,.058,3*PITCH-.018),'web',sign*.731)
                w.rbox(ang,DIAG+.716,z+1.5*PITCH,(.058,.062,3*PITCH-.01),'weld',sign*.574)
            for level in range(3):
                h=z+PITCH*level
                a.rbox(ang,DIAG,h+.05,(1.51,1.563,.105),'rail')
                if not g.WEB:
                    for y in (-.562,-.164,.164,.562):
                        trim.bolt(C(ang,DIAG+.763,h+.05)+v*y,u,.036)
            a.rbox(ang,DIAG,z+.19,(1.56,1.598,.118),'graphite')
            for y in (-.754,.754):
                w.rbox(ang,DIAG,z+.183,(1.532,.086,1.017),'gusset',y)
                if not g.WEB:
                    for h in (-.21,.045,.332,.607):
                        for off in (-.514,-.12,.12,.514):
                            trim.bolt(C(ang,DIAG+off,z+h)+v*y*1.064,v*(1 if y>0 else -1),.043)
        a.rbox(ang,DIAG,HEAD+2.39,(1.42,1.56,4.91),'post')
        if j!=2:
            # The carriage shoes ride on three chord tracks. They remain straight
            # through module joints, with cross ties behind each mill face.
            track.rbox(ang,DIAG+.846,(Z0+HEAD)*.5,(.221,.887,HEAD-Z0),'graphite')
            track.rbox(ang,DIAG+1.041,(Z0+HEAD)*.5,(.218,.352,HEAD-Z0),'rail')
            track.rbox(ang,DIAG+1.201,(Z0+HEAD)*.5,(.111,.627,HEAD-Z0),'titan')
            for t in (-1,1):track.rbox(ang,DIAG+1.256,(Z0+HEAD)*.5,(.033,.097,HEAD-Z0),'steel',t*.247)
            for i in range(96):
                zz=Z0+(i+.25)*PITCH/4
                track.rbox(ang,DIAG+.978,zz,(.091,.815,.125),'joint')
                if not g.WEB:
                    for t in [-.335,.335]:
                        trim.bolt(C(ang,DIAG+1.028,zz)+v*t,u,.041)
        else:
            for t in (-.44,.44):
                w.rod(C(ang,DIAG+.847,1)+v*t,C(ang,DIAG+.847,ROOF)+v*t,.091,'pipe',12)
    a.finish('T04   Four columns  /  module splices',c,p,bevel=.022)
    w.finish('T05   Seam straps and splice plates',c,p,bevel=.009)
    track.finish('T06   Three lift tracks  /  polished faces',c,p,bevel=.006)
    trim.finish('T07   Chord bolts and track clamps',c,p)

def bay(c,p):
    # A repeatable structural story with paired V stays on all four faces.
    # The chords, maintenance decks and stair tower are separate continuous runs.
    a=Mesh('web');plates=Mesh('gusset');bolts=Mesh('bolt')
    for j in range(4):
        ang=45*D+j*pi/2
        u,v,_=basis(ang)
        def q(x,z,r=EDGE):return u*r+v*x+Z*z
        rolled(a,q(-5.56,0),q(5.56,0),.532,.536,Z,'web','rib')
        for t in (-1,1):
            aa=q(t*.252,.234);bb=q(t*5.03,PITCH-.22)
            boxrail(a,aa,bb,.502,.457,u,'rail','rib')
            # Visible web stiffeners and the pair of fish plates at the joint.
            for x in (4.6,3.505,.89):
                plates.box(q(t*x,0),(.54,.047,.467),'rail',(u,v,Z))
            for side in (-1,1):
                b=q(0,0,EDGE+side*.271)
                plates.poly([(t*x,z) for x,z in [(4.114,0),(4.114,-.391),(4.936,-1.201),(5.365,-1.201),
                    (5.365,.471),(4.33,.471)]],b,v,Z,u*side*.062,'gusset')
                if not g.WEB:
                    for x,z in [(4.24,.352),(4.34,-.119),(4.54,-.427),(4.758,-.639),(5.013,-.901),(5.177,-.86),(5.16,-.51),(5.16,.16)]:
                        bolts.bolt(q(t*x,z,EDGE+side*.335),u*side,.029)
        shape=[(-1.24,.042),(-1.24,.624),(-.612,1.179),(0,.59),(.612,1.179),(1.24,.624),(1.24,.042),(.97,-.254),(-.97,-.254)]
        for side in (-1,1):
            plates.poly(shape,q(0,0,EDGE+side*.277),v,Z,u*side*.047,'gusset')
            for t in (-1,1):
                if not g.WEB:
                    for x,z in [(.19,-.09),(.52,-.09),(.84,-.09),(.214,.256),(.4,.425),(.598,.616),(.817,.84),(1.03,.52)]:
                        bolts.bolt(q(t*x,z,EDGE+side*.329),u*side,.036)
            plates.box(q(0,.014,EDGE+side*.324),(.027,.264,.303),'web',(u,v,Z))
    originals=[a.finish('T08   V frame  /  01',c,p,loc=Z*Z0,bevel=.014),
      plates.finish('T09   Gussets  /  01',c,p,loc=Z*Z0,bevel=.006)]
    if not g.WEB:originals.append(bolts.finish('T10   V frame bolts  /  01',c,p,loc=Z*Z0))
    for j in range(1,24):
        for ob in originals:instance(ob,ob.name[:-2]+'%02d'%(j+1),c,p,loc=Z*(Z0+j*PITCH))
    a=Mesh('rib')
    for j in range(4):
        n=j*pi/2+pi/4
        u,v,_=basis(n)
        rolled(a,u*EDGE-v*5.4+Z*HEAD,u*EDGE+v*5.4+Z*HEAD,.62,.746,Z,'web','rail')
        for t in (-1,1):
            a.rbox(n,EDGE,HEAD-.34,(.675,.63,1.46),'gusset',t*4.94)
    a.finish('T11   Transition beams',c,p,bevel=.021)

def stair_module(c,p):
    # 30 treads per story with two flights and a welded landing at each return.
    a=Mesh('rail');b=Mesh('titan');s=Mesh('steel')
    for side in (-1,1):
        z=0. if side==1 else PITCH*.5
        left=P(-2.185*side,1.104+side*.68,z)
        right=P(2.185*side,1.104+side*.68,z+PITCH*.5)
        for t in (-.516,.516):
            shift=Y*t
            rolled(a,left+shift-Z*.104,right+shift-Z*.104,.086,.18,Z,'rail')
            guard(b,left+shift,right+shift,1.04,1.384,'rail','titan',False)
        for j in range(15):
            point=left.lerp(right,(j+.5)/15)+Z*.05
            s.box(point,(.301,1.094,.058),'steel')
            if not g.WEB:s.box(point-X*side*.125+Z*.031,(.033,1.0,.019),'rib')
        center=P(-2.784*side,1.104,z-.056)
        tread(s,center,(1.227,2.661,.109),ma='rib')
        for t in (-1,1):
            start=P(-3.385*side,1.104+t*1.298,z)
            guard(b,start,P(-2.19*side,start.y,z),1.04,1.4)
            rolled(a,start-Z*.183,P(-2.046*side,start.y,z-.183),.152,.185)
            a.rod(P(-3.354*side,start.y,0),P(-3.354*side,start.y,PITCH),.086,'web',10)
        if side<0:guard(b,P(3.354,-.19,z),P(3.354,2.4,z))
    # Elevator guide rail, maintenance access and internal horizontal truss.
    for t in (-1,1):
        for j in (-1,1):
            a.box((.85*t,-2.04+j*.875,PITCH*.5),(.117,.149,PITCH),'web')
            a.box((.85*t,-2.04,0),(.115,1.88,.103),'joint')
            a.box((0.,-2.04+j*.875,0),(1.75,.131,.134),'joint')
        a.beam(P(.83*t,-2.903,0),P(.83*t,-1.183,PITCH),.079,.103,X,'web')
    tread(s,(-2.55,-1.85,-.073),(2.13,3.22,.143),ma='rail')
    guard(b,P(-3.56,-3.42,0),P(-3.56,.081,0),1.056,1.54)
    guard(b,P(-3.56,-3.42,0),P(-1.50,-3.42,0),1.056,1.39)
    for y in [-3.445,.05]:
        rolled(a,P(-4.69,y,-.222),P(4.32,y,-.222),.251,.28,Z,'web')
    if not g.WEB:
        flood(b,P(-2.46,-3.38,1.323),Y+Z*.008,.26,'cool')
    # Brackets tie the access stack into each of the four tower faces.
    for h in (-1,1):
        for j in (-1,1):
            rolled(a,P(h*3.356,1.104+j*1.3,-.224),P(h*3.356,(-4.86 if j<0 else 4.86),-.224),.136,.222,Z,'web')
    for mesh,n in [(a,'T12   Stair steel'),(b,'T13   Handrails'),(s,'T14   Treads')]:
        proto=mesh.finish(n+'   01',c,p,loc=Z*Z0)
        for i in range(1,24):
            instance(proto,n+'   %02d'%(i+1),c,p,loc=Z*(Z0+PITCH*i))

def systems(c,p):
    pipes=Mesh('pipe');racks=Mesh('web');lift=Mesh('rail');cables=Mesh('graphite')
    for i,(x,y,r) in enumerate([(1.73,-2.26,.326),(2.487,-2.26,.267),(3.137,-2.26,.187),(3.623,-2.25,.155),
                               (1.56,-1.44,.162),(2.12,-1.43,.21),(-.46,4.17,.121),(.4,4.10,.217)]):
        top=UPPER-5.+i*.138 if i<6 else HEAD+1.
        ma=['steel','pipe','rail','titan'][i%4]
        pipes.cyl(r,Z0,top,ma,count(20),(x,y))
        for zz in np.arange(Z0+.36,top-.24,PITCH*2):
            coupling(pipes,P(x,y,zz),Z,r,ma,8 if r>.16 and i<3 else 0)
        if i<6:
            z=top+.168
            yy=1.44+i*.563
            q=P(7.117,yy,z)
            xx=10.876+i*.584
            pipe(pipes,[P(x,y,top-.158),P(x,y,z),P(4.251,-1.939+.493*i,z),
                 P(6.271,yy,z),q,P(xx,yy,z),P(xx,.27,z),P(xx,-.924,z)],r,ma,1.14)
            coupling(pipes,q,X,r)
            coupling(pipes,P(xx,.142,z),-Y,r,ma)
            if i in (0,2,4):
                racks.box((8.596,yy+.304,z-.48),(5.896,1.156,.213),'web')
                rolled(racks,P(6.61,1.422,z-1.873),P(10.91,yy+.214,z-.484),.171,.23,Z,'rail')
        else:
            pipe(pipes,[P(x,y,top-.14),P(x,y,top+.21),P(x+1.19,y,top+.21)],r,ma)
    racks.box((12.166,-1.517,UPPER-4.469),(3.632,1.978,1.794),'web')
    for h in (-5.313,-3.583):
        racks.box((12.166,-1.517,UPPER+h),(3.77,2.073,.125),'rail')
    for j in range(15):
        racks.box((13.998,-2.281+j*.107,UPPER-4.432),(.073,.051,1.366),'armTop')
    for zz in np.arange(Z0,UPPER-5,PITCH*.5):
        racks.box((2.52,-2.645,zz),(3.07,.181,.176),'rail')
        for x in (1.052,4.0):racks.box((x,-1.947,zz),(.126,1.386,.175),'web')
        racks.box((2.54,-1.187,zz),(3.115,.182,.15),'web')
    for i in range(11 if not g.WEB else 5):
        x=-.56+.11*i
        cables.rod((x,-2.365,11.1),(x,-2.365,ROOF-1.6),.026,'graphite',8)
    for x,y in [(3.7,1.45),(-3.70,2.49),(-4.67,-.478)]:
        for j in (-1,1):
            racks.box((x,y+j*.431,(Z0+HEAD)/2),(.111,.059,HEAD-Z0),'rail')
        for k in range(7 if not g.WEB else 3):
            cables.cyl(.037,Z0,HEAD,'graphite' if k!=2 else 'red',8,(x,y+.105*(k-3)))
        if not g.WEB:
            for z in np.arange(Z0+.544,HEAD,.778):
                racks.box((x,y,z),(.165,.97,.05),'rail')
    lift.box((0,-2.074,61.91),(1.53,1.53,2.51),'pan')
    for t in (-1,1):
        lift.box((.788*t,-2.048,61.901),(.04,1.35,2.257),'door')
        for y in (-.515,.515):
            lift.box((.812*t,-2.048+y,61.947),(.018,.167,1.237),'graphite')
        lift.box((0,-2.045,61.91+t*1.272),(1.666,1.774,.125),'hazard')
    pipes.finish('T15   Vertical risers and trunk elbows',c,p)
    racks.finish('T16   Riser racks and cable ladders',c,p)
    cables.finish('T17   Signal looms and elevator ropes',c,p)
    lift.finish('T18   Service elevator',c,p,bevel=.016)

def crown(c,p):
    top=Mesh('web');deck=Mesh('rail');works=Mesh('steel');lantern=Mesh('titan')
    for j in range(4):
        a=pi*.25+j*pi*.5
        u,v,_=basis(a)
        def q(t,z,r=EDGE):return u*r+v*t+Z*z
        for h in [HEAD+.19,ROOF-.21]:
            rolled(top,q(-5.61,h),q(5.61,h),.545,.516,Z,'web','steel')
        for i in (-1,1):
            boxrail(top,q(.068*i,ROOF-.33),q(4.91*i,HEAD+.26),.508,.482,u,'rail','gusset')
            top.rbox(a,EDGE,HEAD+.31,(.633,.775,1.51),'gusset',4.955*i)
        top.rbox(a,EDGE,ROOF-.35,(.61,1.87,1.166),'gusset')
        rolled(top,q(-5.44,HEAD+.98,EDGE+.464),q(5.44,HEAD+.98,EDGE+.464),.348,.475,Z,'web','joint')
        for t in np.arange(-4.998,5.11,.922):
            top.beam(q(t,HEAD+.835,EDGE+.54),q(t,ROOF-.34,EDGE+.54),.122,.177,u,'web')
        if j!=1:
            guard(deck,q(-5.32,ROOF+.15,EDGE-.148),q(5.32,ROOF+.15,EDGE-.148),1.02,1.56,'rail','steel')
        p1=C(j*pi/2,DIAG,ROOF+.255)
        beacon(lantern,p1+Z*.281)
        lantern.rod(p1,p1+Z*.297,.071,'graphite',10)
        for s in (-1,1):
            zpos=q(s*4.53,HEAD+.91,EDGE+.76)
            flood(lantern,zpos,u-Z*1.323,.564)
        # Sheave banks behind the roof truss. Alternate grooves have silver rims.
        if j!=2:
            v=tangent(j*pi/2);u=radial(j*pi/2)
            a1=C(j*pi/2,DIAG+.326,HEAD+2.31)
            for k in range(7):
                x=a1+v*(k-3)*.238
                works.rod(x-v*.103,x+v*.103,1.171,'bogie',40)
                works.donut(x,v,1.138,.093,'rail',40,8)
                works.rod(x-v*.12,x+v*.12,.652,'rail',32)
            works.rod(a1-v*1.688,a1+v*1.688,.228,'titan',20)
            for s in (-1,1):
                works.box(a1+s*v*1.128-Z*1.002,(1.393,.239,2.888),'graphite',(u,v,Z))
                works.rod(a1+s*v*1.179,a1+s*v*1.536,.47,'steel',20)
                for k in range(6):
                    d=Z*cos(k*TAU/6)+u*sin(k*TAU/6)
                    works.bolt(a1+s*v*1.544+d*.38,v*s,.041)
    ax=basis(pi/4)
    deck.box((0,0,ROOF+.061),(POST+.61,POST+.61,.246),'rail',ax)
    deck.box((0,0,ROOF+.213),(POST-.37,POST-.37,.088),'post',ax)
    for x,y,w,h in [(1,-1.5,2.75,2.41),(-2,2.0,2.26,3.0),(-2.6,-1.06,1.1,1.4)]:
        p0=P(x,y,ROOF+.61)
        works.box(p0,(w,h,.701),'rail',ax);works.box(p0+Z*.381,(w+.111,h+.131,.105),'steel',ax)
        for i in range(5):
            works.box(p0+ax[0]*w*.5+Z*(i-2)*.103,(.035,h*.76,.054),'wash',ax)
    p0=Y*1.705
    for z0,z1,r,t in [(ROOF+.171,ROOF+2.21,.178,.146),(ROOF+2.21,MAST-.603,.126,.061),(MAST-.603,MAST,.043,.019)]:
        lantern.cyl(r,z0,z1,'steel',14,p0.xy,r2=t)
    for z in [MAST-1.36,MAST-.792]:
        lantern.rod(p0+Z*z-X*.572,p0+Z*z+X*.572,.042,'web',10)
    beacon(lantern,p0+Z*(MAST-.298))
    for j in range(4):
        lantern.rod(p0+Z*(MAST-2.31),C(pi/2*j,4.63,ROOF+.274),.013,'rail',6)
    top.finish('T19   Head truss',c,p,bevel=.014)
    deck.finish('T20   Roof plate and edge protection',c,p)
    works.finish('T21   Lift   /   Sheave banks and motors',c,p)
    lantern.finish('T22   Mast, obstruction lights and floods',c,p)
def build(root,p):
    c=collection('G2   /   Tower structure   塔身',root,6)
    q=anchor('T   /   Integration tower',c,p,TOWER,size=1.2)
    t=collection('G3   /   Ladders and service trunks   塔内',root,5)
    footing(c,q);mast(c,q);bay(c,q);stair_module(t,q);systems(t,q);crown(c,q)
    mark('Tower structure and access complete')
