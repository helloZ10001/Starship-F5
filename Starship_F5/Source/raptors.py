"""Visual Raptor 2 assemblies and the two engine decks.
The powerheads and hidden plumbing are illustrative geometry for a display model.
"""
from geometry import *
import geometry as g
import shell
from mathutils.geometry import delaunay_2d_cdt

def bell_profile(vac):
    # Outside wall, ordered from lip upwards. The two nozzles have distinct silhouettes.
    if vac:
        return [(1.171,.0),(1.168,.046),(1.15,.151),(1.117,.303),(1.072,.470),
            (1.019,.649),(.958,.823),(.883,1.003),(.796,1.185),(.708,1.352),
            (.608,1.511),(.50,1.651),(.384,1.785),(.281,1.888),(.216,1.970),
            (.177,2.046),(.166,2.105),(.171,2.154),(.197,2.19)]
    return [(.563,.0),(.559,.038),(.546,.122),(.53,.217),(.507,.329),(.483,.426),
        (.454,.525),(.421,.626),(.384,.721),(.343,.819),(.297,.917),(.248,1.009),
        (.202,1.093),(.169,1.168),(.149,1.23),(.144,1.279),(.151,1.328),(.168,1.366)]
def bell_radius(prof,z):
    return curve([(y,x) for x,y in prof],z)
def nozzle(c,parent,tag,vac):
    m=Mesh('ring')
    line=bell_profile(vac)
    n=count(112 if vac else 88,56 if vac else 36)
    r=line[0][0];H=line[-1][1]
    # Rolled exit lip and double wall. The inside darkens continuously into the throat.
    skin=('vac' if vac else 'ceramalloy')
    ins=[(rr-(.017+.010*z/H if vac else .014+.01*z/H),z) for rr,z in line]
    mats=[]
    for i,(rr,z) in enumerate(line[:-1]):
        mats.append(skin if z<.88*H else 'titan')
    mats.append('gunmetal')
    for i,(rr,z) in list(enumerate(ins[1:]))[::-1]:
        f=z/H
        mat=('throat' if f>.68 else 'ox' if f>.57 else 'bronze' if f>.262 else
             'burn' if f>.087 else ('vac' if vac else 'bronze'))
        mats.append(mat)
    m.lathe(line+ins[::-1],'titan',n,wrap=True,bandmats=mats)
    m.torus(r-.005,.009,.009,'ring',n,count(7,5))
    m.torus(r-.002,.007,.037,'gunmetal',n,count(7,5))
    # Recess the dark interior beyond the throat so it stays dimensional in axial views.
    throat=ins[-1][0]
    m.lathe([(throat+.027,H+.39),(throat+.039,H+.21),(throat+.013,H+.038),(throat,H-.002)],'throat',n//2,caps=False)
    m.cyl(throat+.035,H+.386,H+.402,'cavity',n//2)
    m.torus(throat+.01,.006,H+.03,'throat',n//2,6)
    if not g.WEB:
        # Gravity of the rings is kept understated at the exit.
        for frac,thick,ma in [(.166,.003,'titan'),(.22,.003,'nozzle'),(.374,.004,'titan'),(.527,.004,'gunmetal'),(.784,.007,'titan'),(.839,.008,'ring')]:
            t=H*frac
            m.torus(bell_radius(line,t),thick,t,ma,n,6)
        # Subtle meridional seams on vacuum extension panels.
        if vac:
            for j in range(24):
                ang=TAU*j/24
                m.bent([C(ang,rr+.0003,z) for rr,z in line[:13]],.0024,'nozzle',5)
        for j in range(12 if not vac else 18):
            a=TAU*j/(12 if not vac else 18)
            m.bent([C(a,rr-.0021,max(z,.003)) for rr,z in ins[:9]],.00275,'bronze',5)
        for s in (.023,.126,.311):
            a=H*s
            m.torus(bell_radius(line,a)-(.017 if vac else .014)-.01*s,.0027,a,'bronze',n,5)
    m.finish(tag+'  /  Bell & inner liner',c,parent)
    q=Mesh('gunmetal')
    for f,hw,w,ma in [(.653,.025,.017,'nozzle'),(.68,.014,.011,'ring'),(.756,.025,.007,'titan'),(.799,.05,.021,'copper'),(.851,.021,.015,'gunmetal'),(.952,.03,.031,'titan')]:
        z=f*H;R=bell_radius(line,z)
        if g.WEB and f in (.756,.851):continue
        q.ring(R-.003,R+hw,z-w,z+w,ma,count(64,32))
    for sn in range(2 if vac else 1):
        frac=.677 if sn==0 else .331
        z=H*frac;rr=bell_radius(line,z)
        q.torus(rr+.019,.017,z,'titan' if sn==0 else 'nozzle',count(80,40),count(8,5))
        if not g.WEB:
            for j in range(12):
                a=TAU*j/12
                q.rbox(a,rr+.018,z,(.052,.062,.041),'ring')
                q.rod(C(a,rr+.044,z),C(a,rr+.056,z),.011,'washer',6)
    for sg in [-1,1]:
        a=(.452 if sg==1 else -.78)
        pts=[C(a+.28,.275,H+.42),C(a+.28,.332,H+.17),C(a+.144,.274,H-.035)]
        for rr,z in line[-4:(2 if vac else 3):-1]:pts.append(C(a+.05*z,rr+.036,z))
        aend=a+.05*line[3 if vac else 4][1]
        q.bent(pts,.012 if vac else .009,'titan' if vac else 'gunmetal',count(10,6),.043)
        end=pts[-1]
        q.flange(end+radial(aend)*.007,radial(aend),.024,.052,'titan',count(16,8),4)
        if not g.WEB:
            for k in range(4,len(line)-3,3):
                rr,z=line[k]
                q.rbox(a+.05*z,rr+.035,z,(.057,.065,.023),'ring')
    if vac:
        for i in range(6):
            a=i*TAU/6
            q.bent([C(a,.968,.834),C(a,1.005,.792),C(a,1.054,.594),C(a,1.119,.327)],.013,'gunmetal',9,.028)
            q.flange(C(a,1.134,.327),radial(a),.026,.036,'titan',12,4)
    q.finish(tag+'  /  Bell manifolds',c,parent)
    return H

def powerhead(c,par,tag,H,vac):
    """Non-functional exterior study. Relative locations are chosen for display."""
    heavy=not g.WEB
    hous=Mesh('gunmetal');pipe=Mesh('titan');eq=Mesh('titan');cable=Mesh('ring');small=Mesh('bolt')
    def point(x,y,z):return V((x,y,z+H))
    def stack(ctr,profile,mat,n=44):
        if ctr is o:
            # Keep the bell's liner visible in an axial view. A solid lower
            # cap here would catch the studio lights in the middle of the bore.
            inner=[(.084,1.312),(.084,.478),(.214,.411),(.218,.303),
                   (.218,.158),(.205,.089),(.181,.007),(.16,-.052)]
            hous.lathe(profile+inner,mat,count(n,20),ctr,wrap=True)
        else:
            hous.lathe(profile,mat,count(n,16),ctr)
    def rim(ctr,r,h,w,ma,bolts=0):
        k=ctr+Z*h
        if ctr is o and h<.403:
            hous.ring(r-.022,r,h-w*.5,h+w*.5,ma,count(48,20),ctr)
        else:
            hous.rod(k-Z*(w*.5),k+Z*(w*.5),r,ma,count(48,18))
        if heavy:
            hous.torus(r-.001,.0039,h+.5*w,'ring',36,5,ctr)
            for j in range(bolts):
                pt=k+C(j*TAU/bolts,r-.011,w*.5)
                small.rod(pt,pt+Z*.008,.006,'bolt',6,s=False)
    def union(m,a,b,r,ma='ring',n=8,offset=.0,w=.014):
        d=(b-a).normalized();t=a+offset*d
        m.rod(t,t+d*w,r,ma,n,s=False)
        if heavy and n>=8:m.donut(t+d*w,d,r*.956,.0026,'bright',12,5)
    def line(m,pts,r,ma,fillet=.045,n=12,join=True):
        m.bent(pts,r,ma,count(n,6),fillet,count(5,2))
        if join and heavy:
            for seg in (pts,pts[::-1]):
                l=(seg[1]-seg[0]).length
                union(m,seg[0],seg[1],r*1.301,'ring',12,.011,min(l*.176,.017))
                union(m,seg[0],seg[1],r*1.20,'titan',8,.03,.009)
    o=point(0,0,0)
    # Dark chamber cover, circular ledges and smaller upper adapter.
    stack(o,[(.192,-.052),(.189,.01),(.212,.085),(.236,.133),(.239,.304),(.287,.406),(.312,.535),(.303,.602),(.278,.635),(.274,.871),(.235,.915),(.213,.967),(.153,1.036),(.117,1.068),(.107,1.312)],'gunmetal',64)
    for r,z,w,ma,k in [(.213,.012,.018,'nozzle',0),(.252,.113,.033,'ring',26),(.251,.146,.024,'titan',0),(.262,.328,.024,'gunmetal',0),
                    (.336,.479,.016,'titan',22),(.339,.502,.026,'ring',0),(.333,.541,.023,'gunmetal',20),(.310,.627,.018,'titan',0),(.304,.851,.034,'ring',24),
                    (.249,.932,.048,'gunmetal',0),(.173,1.024,.021,'ring',14),(.141,1.081,.022,'titan',14),(.125,1.101,.015,'gunmetal',0),
                    (.122,1.128,.013,'ring',0),(.126,1.297,.019,'gunmetal',16),(.122,1.319,.022,'ring',0)]:rim(o,r,z,w,ma,k)
    hous.cyl(.107,H+1.33,H+1.334,'nozzle',count(48,20))
    hous.ring(.075,.104,1.331,1.353,'titan',count(48,20),o)
    hous.cyl(.074,H+1.33,H+1.335,'recess',count(48,20))
    if heavy:
        for j in range(20):
            a=TAU*j/20
            small.rod(C(a,.288,H+.628),C(a,.288,H+.862),.008,'bronze' if j%5==0 else 'bolt',8)
            small.rod(C(a,.283,H+.638),C(a,.283,H+.673),.014,'ring',6,s=False)
        for a in [pi/2,-pi/2,pi]:
            foot=C(a,.246,H+.552)
            hous.box(foot,(.197,.11,.078),'nozzle',basis(a))
            pipe.rod(foot-Z*.304,foot+Z*.101,.018,'ring',12)
    # Asymmetrical housings with different skirts and connection flanges.
    for i,(x,y,z) in enumerate([(.375,.027,-.032),(-.092,.352,.129)]):
        ctr=point(x,y,z)
        stack(ctr,[(.058,.077),(.102,.110),(.146,.168),(.148,.21),(.132,.266),(.102,.316),(.097,.354),(.149,.421),(.159,.495),(.146,.584),(.103,.614),(.095,.738),(.118,.791),(.090,.85)],'nozzle' if i==0 else 'titan')
        for zz,rad,th,ma,k in [(.182,.155,.023,'ring',12),(.214,.156,.022,'titan',0),(.309,.127,.022,'ring',10),(.348,.118,.012,'titan',0),
                    (.423,.178,.043,'graph',0),(.459,.169,.015,'ring',18),(.56,.167,.042,'gunmetal',18),(.603,.132,.022,'ring',0),(.723,.115,.017,'titan',0),
                    (.758,.125,.031,'nozzle',14),(.801,.123,.017,'titan',0)]:
            rim(ctr,rad,zz,th,ma,k)
        if heavy:
            for k in range(14):
                a=TAU*k/14
                for rr,z1,z2 in [(.149,.126,.217),(.105,.604,.742)]:
                    pt=ctr+C(a,rr)
                    small.rod(pt+Z*z1,pt+Z*z2,.008,'bolt',6)
                    small.rod(pt+Z*z1,pt+Z*(z1+.024),.011,'bronze',6,s=False)
        # Offset looms follow the outside of each cover.
        u=V((x,y,0)).normalized();v=Z.cross(u)
        base=ctr+u*.136
        hous.box(base+Z*.251,(.071,.142,.17),'gunmetal',(u,v,Z))
        for j in [-1,1]:
            plug=base+Z*.254+v*(j*.048)
            eq.flange(plug+u*.051,u,.028,.037,'ring',12,0)
            line(pipe,[plug+u*.05,plug+u*.067,ctr+u*.177+v*j*.12+Z*.40,ctr+u*.128+v*j*.128+Z*.626,ctr+v*j*.092+Z*.702],.008,'ring',.053,8)
        line(pipe,[ctr+Z*.808,ctr+Z*.943,ctr-u*.087+Z*.977,ctr-u*.198+Z*.908],.051,'ring',.09,16)
        line(pipe,[ctr+Z*.091,ctr+Z*.002,ctr-u*.131+Z*.032,ctr-u*.219+Z*.093],.043,'bronze',.057,14)
    # Large silver diagonal sleeve, small flange rings and a secondary curved return.
    stem=[point(.015,-.186,.017),point(.015,-.284,.019),point(.095,-.342,.118),point(.342,-.217,.541),point(.408,-.124,.622),point(.406,.021,.63)]
    line(pipe,stem,.056,'foil',.104,20)
    top,bottom=stem[3],stem[2]
    for lo,hi,r,ma in [(.095,.884,.069,'titan'),(.16,.796,.071,'ring'),(.13,.181,.075,'foil'),(.788,.846,.076,'foil')]:
        pipe.rod(bottom.lerp(top,lo),bottom.lerp(top,hi),r,ma,count(28,10))
    if heavy:
        for f in (.111,.15,.191,.777,.816,.865):
            pipe.donut(bottom.lerp(top,f),top-bottom,.072,.0035,'gunmetal',26,6)
        longdir=(top-bottom).normalized();face=longdir.cross(X).normalized()*-1
        pipe.box(bottom.lerp(top,.42)+face*.071,(.113,.017,.003),'gold',(longdir,face.cross(longdir),face))
        for u,v in [(stem[0],stem[1]),(stem[-1],stem[-2])]:
            pt=u.lerp(v,.47)
            pipe.flange(pt,(v-u).normalized(),.081,.015,'ring',28,10)
        for j in range(3):
            u=point(.081,-.313-j*.013,.128)
            v=point(.322,-.199-j*.016,.561)
            line(pipe,[point(.036,-.289,.091),u-X*.042-Y*.037,v-X*.034-Y*.095,point(.277,-.163,.671)],.006,'ring',.077,8)
    line(pipe,[point(-.166,-.11,.067),point(-.316,-.117,.061),point(-.426,-.024,.14),point(-.416,.176,.263),point(-.223,.348,.387),point(-.088,.359,.408)],.055,'gunmetal',.115,18)
    line(pipe,[point(-.182,-.101,.266),point(-.298,-.162,.244),point(-.367,-.216,.359),point(-.322,-.214,.441),point(-.243,-.16,.447)],.029,'copper',.072,14)
    for j in (0,1):
        y=.022 if j==0 else -.023
        line(pipe,[point(.301,.101+y,.35),point(.356,.195+y,.339),point(.201,.379+y,.342),point(.126,.438+y,.456),point(.06,.393+y,.567),point(.02,.369,.571)],.018 if j else .027,'ring' if j else 'foil',.105,12)
    # Terminal enclosures. Fine wires enter the underside of the forward box.
    boxes=[(point(-.075,-.389,.717),(.197,.148,.232),'avocado'),(point(-.373,-.202,.307),(.194,.096,.142),'foil'),(point(-.36,.029,.703),(.135,.212,.27),'titan')]
    for i,(mid,size,mat) in enumerate(boxes):
        x,y,z=size
        eq.box(mid,size,mat)
        eq.box(mid+Y*(y*.5),(x*.94,.173,z*.78),'gunmetal')
        pos=mid-Y*(y*.5+.003)
        eq.box(pos,(x-.012,.012,z-.018),mat if i==0 else 'rib')
        eq.box(pos-Y*.008,(x-.042,.005,.018),'darkink')
        if not heavy:continue
        for sg in (-1,1):
            for s in (-1,1):
                q=pos+sg*X*(x*.5-.018)+s*Z*(z*.5-.018)
                small.bolt(q-Y*.006,-Y,.0067,'titan')
                small.beam(q-Y*.007,pos+(sg*X+s*Z)*.021-Y*.007,.0035,.002,Y,'titan')
            eq.flange(pos-Y*.017+Z*(sg*.043),-Y,.015,.013,'gunmetal',16,0)
            eq.rod(pos-Y*.017+Z*(sg*.043),pos-Y*.026+Z*(sg*.043),.006,'copper',10)
        for j in range(4):
            a=mid+X*((j-1.5)*x*.2)-Z*z*.5
            if i==0:a+=Y*.031
            eq.flange(a-Z*.023,-Z,.011,.033,'ring',12,0)
            line(cable,[a-Z*.02,a-Z*(.055+.006*j),a-Z*(.076+.008*j)+Y*.053,a-Z*(.089+.007*j)+Y*.229],.0057,'hose' if j%2 else 'ring',.032,8,False)
    # Orange harness, short white bands, metal strain relief & adjacent wire bundle.
    harness=[point(.20,-.259,.731),point(.227,-.30,.89),point(.125,-.341,.984),point(-.096,-.329,.982),
             point(-.312,-.261,.914),point(-.445,-.184,.836),point(-.487,-.148,.721),point(-.458,-.19,.504),
             point(-.456,-.217,.24),point(-.425,-.243,.174),point(-.273,-.309,.175),point(-.141,-.33,.206),point(-.108,-.21,.207)]
    line(cable,harness,.019,'safety',.074,12)
    if heavy:
        line(cable,[pt+V((.013,-.016,-.024)) for pt in harness],.0091,'ox',.067,8)
        line(cable,[pt+V((.014,.023,.012)) for pt in harness],.012,'hose',.068,9)
        for j,pt in enumerate(harness[1:]):
            v=harness[j]
            length=(v-pt).length
            if length<.13:continue
            m=v.lerp(pt,.5)
            u=(pt-v).normalized()
            cable.rod(m-u*.019,m+u*.023,.0227,'fabric' if j%3 else 'gunmetal',12)
            for sg in (-1,1):
                cable.donut(m+u*(.015*sg),u,.022,.0015,'ring',12,4)
        for j in range(6):
            x=-.151+j*.03
            q=point(x,-.39,.832)
            cable.flange(q+Z*.025,Z,.012,.027,'gunmetal',10,0)
            line(cable,[q+Z*.023,q+Z*(.084+.009*j),point(x+.044,-.294,.963+.012*j),point(x+.035,-.182,.953+.011*j),point(x+.076,-.142,.881)],.0069,['ring','hose','safety'][j%3],.043,8,False)
        for j in range(4):
            # The upper looms are intentionally dissimilar on the two sides.
            side=-1 if j%2 else 1
            z=.029*(j//2)
            sp=point(.12*side,-.337,.781+z)
            q=point(.322*side,-.267,.717+z)
            line(cable,[sp,point(.203*side,-.341,.762+z),q,point(.376*side,-.17,.758+z),point(.377*side,.039,.883+z),point(.311*side,.057,.952+z),point(.181*side,.08,.927+z)],.012 if j==2 else .0081,['titan','bright','steel','safety'][j],.071,10,False)
        # Witness marks, brackets and thin junction plates on both sides.
        for j in range(14):
            a=j*TAU/14;r=.231
            eq.rbox(a,r,H+.204,(.032,.044,.13),'titan')
            small.bolt(C(a,r+.016,H+.186),radial(a),.009)
        for s in (-1,1):
            eq.beam(point(-.362,-.194,.31)+s*X*.043,point(-.288,-.069,.511)+s*X*.043,.019,.012,Y,'gunmetal')
            eq.beam(point(-.323,-.062,.758)+s*Y*.056,point(-.267,.13,.549)+s*Y*.056,.025,.019,X,'titan')
        for j in range(4):
            a=-.82+j*.037
            line(cable,[C(a,.351,H+.531),C(a,.423,H+.548),C(a+.13,.435,H+.696),C(a+.166,.454,H+.873),C(a+.27,.390,H+.921),C(a+.4,.324,H+.874)],.0066,'ring' if j!=2 else 'blue',.077,8,False)
    hous.finish(tag+'  /  Upper housings • study',c,par)
    pipe.finish(tag+'  /  Pipework • study',c,par)
    eq.finish(tag+'  /  Controllers & brackets • study',c,par,bevel=.004)
    cable.finish(tag+'  /  Flight looms • study',c,par)
    small.finish(tag+'  /  Clamps & fasteners • study',c,par)

def dress(c,par,tag,H):
    """Exterior dressing for close-up renders. Decorative looms terminate
    on the casing. They carry no functional routing or mechanical data."""
    ties=Mesh('ring');traces=Mesh('gunmetal');skin=Mesh('titan')
    def p(x,y,z):return V((x,y,z+H))
    full=not g.WEB
    def band(a,b,r,t=.5,w=.017,mat='ring',hardware=False):
        mid=a.lerp(b,t)
        d=(b-a).normalized()
        ties.rod(mid-d*w/2,mid+d*w/2,r,mat,count(10,7))
        if hardware and full:
            for sg in (-1,1):
                ties.rod(mid+d*(w/2*sg),mid+d*(w/2+.004)*sg,.867*r,'gunmetal',10)
            ties.rod(mid-d*w*.208,mid+d*w*.208,1.092*r,'bolt',6,s=False)
        return mid
    def braid(path,r=.0077,mat='ring',ends=True,n=8,roll=.022,spans=()):
        pts=[p(*point) for point in path]
        traces.bent(pts,r,mat,count(n,6),roll,count(4,2))
        if ends:
            for a,b in ((pts[0],pts[1]),(pts[-1],pts[-2])):
                w=min((a-b).length*.42,.029)
                d=(b-a).normalized()
                band(a,a+d*w,r*1.6,.52,w,'titan',True)
                if full:band(a,a+d*w,r*1.22,1.13,.005,'ring')
        if full:
            for k in spans:band(pts[k],pts[k+1],1.27*r,.58,.013,'titan')
    # Slender silver runs below the forward controller, supported by
    # standoff brackets at the waist. Each has a different return radius.
    for j in range(5 if full else 3):
        delta=.030*j
        path=[(-.15+delta,-.421,.604),(-.15+delta,-.421,.532),
            (-.15+delta,-.421,.415+.021*j),(-.042+delta,-.403,.382+.022*j),
            (.035+delta,-.325,.368+.02*j),(.058+delta,-.298,.297+.015*j),
            (.033+delta,-.222,.271+.013*j)]
        braid(path,.0068 if j!=3 else .0091,'ring' if j!=3 else 'hose',roll=.032,spans=(2,4))
    for dy in [0,.029]:
        a=p(-.091,-.405-dy,.526)
        ties.box(a,(.187,.009,.027),'gunmetal')
        for sg in (-1,1):
            ties.rod(a+X*sg*.082,a+X*sg*.082+Y*.162,.006,'titan',8)
            if full and dy>0:ties.bolt(a+X*sg*.082-Y*.005,-Y,.006)
    # Split bundle to the left of the pale green controller.
    for k in range(4 if full else 2):
        d=k*.0172
        braid([(-.331,-.212,.377),(-.332,-.26,.398+d),(-.289,-.308,.426+d),
              (-.276,-.336,.491+d),(-.321,-.341,.609+d),(-.318,-.288,.699+d),
              (-.257,-.245,.783+d),(-.185,-.281,.796+d),(-.10,-.305,.735+d)],
              .0067 if k<3 else .0083,('bolt','ring','hose','copper')[k],roll=.029,spans=(3,5))
    # Bright bridles, bent tubes and fabric boots around the top crown.
    for d in (-1,1):
        braid([(.182*d,-.198,.761),(.242*d,-.226,.825),(.231*d,-.249,.935),
               (.186*d,-.221,1.002),(.103*d,-.193,1.038),(.049*d,-.129,.998)],
               .017,'ring',roll=.058,spans=(1,2,3))
        for j in range(2 if full else 1):
            a=.014*j
            braid([((.066+a)*d,-.112,1.051),((.113+a)*d,-.189,1.082),
                ((.178+a)*d,-.26,1.05),((.24+a)*d,-.255,.999),
                ((.256+a)*d,-.187,.914),((.257+a)*d,-.073,.883)],
                .006,'titan' if j else 'foil',roll=.048,spans=(3,))
        braid([(.075*d,.168,.969),(.125*d,.264,1.002),(.205*d,.313,.932),
            (.219*d,.287,.831),(.263*d,.195,.766),(.239*d,.115,.73)],
            .014,'ring' if d<0 else 'gunmetal',roll=.045,spans=(1,4))
        # A clamped bracket reaches the casing from the projecting frame.
        t=p(.216*d,-.234,.853)
        ties.beam(t,p(.138*d,-.198,.785),.042,.015,Y,'titan')
        ties.box(t,(.097,.026,.051),'gunmetal')
        if full:ties.bolt(t-Y*.013,-Y,.011)
    # Asymmetric back face of the equipment ring.
    for k in range(3 if full else 1):
        z=.022*k
        braid([(-.311,.088,.678+z),(-.39,.184,.656+z),(-.351,.298,.604+z),
           (-.289,.37,.526+z),(-.219,.41,.459+z),(-.152,.436,.426+z)],
           .010,'ring' if k==0 else 'hose',roll=.054,spans=(1,3))
        braid([(.275,.092,.568+z),(.306,.177,.616+z),(.287,.283,.637+z),
            (.182,.359,.657+z),(.092,.398,.686+z),(.037,.386,.732+z)],
            .009,'ring' if k==1 else 'titan',roll=.035,spans=(2,))
    braid([(-.206,.093,.22),(-.301,.137,.243),(-.322,.264,.296),
            (-.235,.38,.345),(-.144,.418,.285),(-.112,.346,.189)],.015,'foil',roll=.044)
    # Smaller conduits and gaiters arranged against the lateral casings.
    for i in range(3 if full else 1):
        q=.018*i
        braid([(.35,-.078,.683),(.411,-.153,.691+q),(.493,-.144,.635+q),
           (.516,-.111,.502+q),(.482,-.127,.404+q),(.422,-.127,.384+q)],
           .0076,'gunmetal' if i==1 else 'ring',roll=.036,spans=(3,))
    braid([(.273,-.181,.582),(.23,-.298,.62),(.155,-.354,.694),
        (.103,-.348,.816),(.026,-.364,.807)],.012,'safety',roll=.052,spans=(1,3))
    # Face details, socket shoulders and two blank identification strips.
    for n,(cx,cy,cz,w) in enumerate([(-.075,-.477,.717,.148),(-.373,-.264,.307,.148),(-.36,-.088,.703,.091)]):
        mid=p(cx,cy,cz)
        skin.box(mid,(w,.006,.014),'recess')
        if full:
            for j in range(17):
                if j in (3,6,12,16):continue
                t=mid+X*((j-8)*w*.052)-Y*.003
                skin.box(t,(.0025,.0016,.006 if j%3 else .009),'porous')
            for sg in (-1,1):
                b=mid+Z*(sg*.043)
                skin.ring(.013,.016,-.005,.008,'ring',16,b,(X,Z,-Y),.001)
                skin.rod(b-Y*.009,b-Y*.012,.0045,'darkink',6,s=False)
    if full:
        # Ripples in the protective wrap and the polished bands at its ends.
        f0=p(.095,-.342,.118);f1=p(.342,-.217,.541)
        for i in range(26):
            f=.206+.0216*i
            band(f0,f1,.0714+.00065*sin(i*2.7),f,.0038,'foil' if i%4 else 'titan')
        for h in (.093,.365,.753,.876):
            a=f0.lerp(f1,h)
            d=(f1-f0).normalized()
            u=d.cross(X).normalized()*-1
            ties.box(a+u*.075,(.024,.016,.013),'gunmetal',(d,u.cross(d),u))
            ties.bolt(a+u*.081,u,.006)
        # Short bolts and retaining dogs, visible in the open-engine scene.
        for j in range(12):
            a=TAU*j/12
            u,v,w=basis(a)
            q=C(a,.184,H+1.015)
            skin.box(q,(.036,.026,.065),'titan',(u,v,w))
            skin.rod(q+Z*.026,q+Z*.048,.0087,'bolt',6,s=False)
            skin.box(C(a,.115,H+1.173),(.013,.019,.098),'nozzle',(u,v,w))
        for j in range(7):
            a=2.1+j*.245
            r=.270
            start=C(a,.268,H+.389)
            end=C(a+.01,r+.044,H+.56)
            skin.rod(start,end,.012,'ring',8)
            skin.rod(start,start.lerp(end,.161),.017,'bronze',8)
        for h in (.26,.49,.54,.82,.928):
            t=curve([(.26,.236),(.406,.286),(.50,.315),(.615,.31),(.852,.282),(.936,.23)],h)
            skin.torus(t+.001,.004,H+h,'halo',44,5)
    for mesh,label in ((traces,'Accessory looms'),(ties,'Loom clamps'),(skin,'Housing detail')):
        mesh.finish(tag+'  /  '+label+' • study',c,par)

def outer_skirt(c,p,tag):
    q=Mesh('ledge')
    pr=[(.571,.034),(.569,.136),(.527,.358),(.474,.578),(.417,.795),(.405,.846),(.451,.956),(.523,1.063),(.539,1.172),(.566,1.246)]
    q.lathe(pr,'ledge',count(72,32),caps=False,bandmats=['nozzle','ledge','ledge','ledge','nozzle','nozzle','gunmetal','titan','titan'])
    q.torus(.566,.009,.034,'titan',count(64,28),6)
    q.torus(.408,.013,.842,'nozzle',count(64,28),6)
    q.torus(.537,.021,1.114,'ring',count(64,28),6)
    if not g.WEB:
        for i in range(6):
            a=TAU*i/6+.21
            q.bent([C(a,rr+.003,z) for rr,z in pr[1:-2]],.0036,'nozzle',6)
        for i in range(12):
            a=i*TAU/12
            q.rbox(a,.535,1.097,(.045,.073,.092),'gunmetal')
            q.bolt(C(a,.559,1.098),radial(a),.013)
    for a in (-1.048,1.055):
        q.bent([C(a+.038*z,rr+.012,z) for rr,z in pr[1:8]],.013,'blue',8)
        for j in [1,3,6]:
            rr,z=pr[j]
            q.rbox(a+.038*z,rr+.014,z,(.032,.048,.034),'titan')
    q.finish(tag+'  /  Individual engine shroud',c,p)

def flex_shield(c,p,tag,vac,ship):
    q=Mesh('graph')
    z0=1.07 if vac else (.775 if ship else .883)
    z1=1.814 if ship else 1.315
    r0=.913 if vac else .417
    r1=1.035 if vac else .62
    axes=XYZ
    q.lathe([(r0,z0),(r0+.026,z0+.026),(.5*(r0+r1)+.048,(z0+z1)/2),(r1,z1)],'graph' if ship else 'foil',count(72,32),caps=False)
    for zz,rr in [(z0,r0),(z0+.052,r0+.038),(z1-.02,r1)]:
        q.torus(rr,.018,zz,'titan',count(64,28),7)
    if not g.WEB:
        for j in range(16):
            a=j*TAU/16
            q.bent([C(a,r0+.015,z0+.019),C(a,(r0+r1)/2+.052,(z0+z1)/2),C(a,r1+.013,z1)],.008,'nozzle' if ship else 'ring',6)
            q.bolt(C(a,r1+.014,z1-.027),radial(a),.013)
    q.finish(tag+'  /  Flexible apron',c,p)

def cluster(c,par,ship):
    # Coordinates are model-space display locations. Repeated assemblies use linked mesh data.
    places=[]
    if ship:
        layouts=[(3,.837,0.,.245,False,'SL'),(3,2.922,pi,.075,True,'RVAC')]
    else:
        layouts=[(3,.839,0.,.00,False,'Centre'),(10,2.171,pi/10,.016,False,'Middle'),(20,3.858,0.,.032,False,'Outer')]
    seq=0;prefix='S30' if ship else 'B12'
    cache={}
    for n,r,a0,bottom,vac,name in layouts:
        sub=collection(prefix+'  •  '+name+'  ×  '+str(n),c)
        for j in range(n):
            seq+=1
            a=a0+j*TAU/n;pos=C(a,r,bottom)
            tag=prefix+'  /  '+('RV' if vac else 'R')+'-'+str(seq).zfill(2)
            root=anchor(tag,sub,par,pos,(0,0,a),.19)
            root['component']='engine';root['engine_index']=seq;root['bell']='Vacuum' if vac else 'Sea level'
            places.append((a,r,bottom,vac,name))
            kind='vac' if vac else 'sl'
            if kind not in cache:
                prev=set(sub.objects.keys())
                H=nozzle(sub,root,tag,vac)
                powerhead(sub,root,tag,H,vac)
                dress(sub,root,tag,H)
                cache[kind]=[o for o in sub.objects if o.name not in prev]
            else:
                for o in cache[kind]:instance(o,tag+'  /  '+o.name.split('  /  ')[-1],sub,root)
            shell_kind='skirt' if name=='Outer' else 'flex'+kind
            if shell_kind not in cache:
                prev=set(sub.objects.keys())
                if name=='Outer':outer_skirt(sub,root,tag)
                else:flex_shield(sub,root,tag,vac,ship)
                cache[shell_kind]=[o for o in sub.objects if o.name not in prev]
            else:
                for o in cache[shell_kind]:instance(o,tag+'  /  '+o.name.split('  /  ')[-1],sub,root)
    mark(prefix+' • '+str(seq)+' independent engine stations')
    return places

def perforated_plate(m,outer,holes,z1,z2,ma):
    """Constrained triangulation keeps all nozzles open through the protective deck."""
    loops=[[(outer*a,outer*b) for a,b in circle(count(200,120))]]
    for x,y,r in holes:loops.append([(x+r*a,y+r*b) for a,b in circle(count(64,32))][::-1])
    verts=[];edges=[]
    for points in loops:
        k=len(verts)
        for j in range(len(points)):edges.append((k+j,k+(j+1)%len(points)))
        verts.extend(points)
    vs,es,fs,*_=delaunay_2d_cdt([V(pt) for pt in verts],edges,[],1,.0000003)
    lv=m.loop([(x,y,z1) for x,y in vs]);uv=m.loop([(x,y,z2) for x,y in vs])
    boundary={}
    for face in fs:
        x=sum(vs[i].x for i in face)/len(face)
        y=sum(vs[i].y for i in face)/len(face)
        if any((x-cx)**2+(y-cy)**2 < (rr-.0001)**2 for cx,cy,rr in holes):continue
        m.face([uv[i] for i in face],ma)
        m.face([lv[i] for i in face[::-1]],ma)
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in boundary:del boundary[j,i]
            else:boundary[i,j]=True
    for i,j in boundary:m.face([lv[i],lv[j],uv[j],uv[i]],'gunmetal')

def flight_deck(c,par,places,ship):
    k='S' if ship else 'B'
    deck=Mesh();panel=Mesh('carbon');rails=Mesh('rib');fix=Mesh()
    z=1.78 if ship else 1.269
    holes=[]
    # Collars, lines of flush bolts and an overlapping protective apron on each station.
    for a,r,bottom,vac,name in places:
        outer=name=='Outer'
        rr=.976 if vac else (.584 if outer else .577)
        q=C(a,r,z)
        holes.append((q.x,q.y,rr))
        trim='titan' if ship else 'ring'
        panel.ring(rr-.009,rr+(.017 if outer else .087),-.054,.048,trim,count(72,40),q,bevel=.006)
        panel.torus(rr+(.006 if outer else .017),.011 if outer else .016,-.064,'graph' if ship else 'gunmetal',count(64,32),6,q)
        if not g.WEB:
            num=36 if vac else (12 if outer else 22)
            for j in range(num):
                theta=TAU*j/num
                fix.bolt(q+C(theta,rr+(.005 if outer else .056),-.054),-Z,.010 if outer else .013)
        if not outer:
            for sg in [-1,1]:
                w=a+sg*.577
                to=q+C(w,rr+.085,-.13)
                fr=q+C(w,rr*.74,-.305)
                rails.rod(fr,to,.039,'ring',10)
                rails.rod(fr,fr.lerp(to,.52),.057,'titan',10)
                rails.box(to+Z*.052,(.146,.073,.166),'titan',basis(w))
                if not g.WEB:fix.bolt(to-Z*.031,-Z,.019)
        elif not g.WEB:
            # The shielding between adjacent engine bays.
            w=a+TAU/40
            u,v,_=basis(w)
            outline=[(3.337,-.058),(3.428,-.119),(3.498,-.117),(3.598,-.026),(4.116,-.031),(4.25,-.113),(4.411,-.093),(4.515,-.067),(4.515,.067),(4.412,.094),(4.25,.113),(4.116,.031),(3.598,.026),(3.498,.117),(3.428,.119),(3.337,.058)]
            rails.poly(outline,Z*(z-.123),u,v,Z*.072,'ring')
            for px in (3.433,4.328):
                for s in [-1,1]:
                    fix.bolt(C(w,px,z-.123)+v*(s*.061),-Z,.015)
    perforated_plate(deck,4.453 if ship else 4.695,holes,z,z+.121,'carbon' if ship else 'gunmetal')
    for i in range(3 if ship else 10):
        a=(i*TAU/3+pi/3 if ship else i*TAU/10)
        if ship:
            a=i*TAU/3
            # A six-sided central shield and pairs of riveted radial strips.
            def seam(u,v,span=.145):
                l=(v-u).length
                k=(v-u).normalized().cross(Z)
                rails.beam(u,v,span,.038,Z,'graph')
                rails.beam(u-Z*.020,v-Z*.020,.012,.005,Z,'nozzle')
                if not g.WEB:
                    steps=ceil(l/.148)
                    for sign in (-1,1):
                        for h in range(steps):
                            fix.bolt(u.lerp(v,(h+.5)/steps)+sign*k*(span*.355)-Z*.019,-Z,.0095)
            t=tangent(a)
            for sg in [-1,1]:
                p=C(a,1.56,z-.019)+t*(sg*.901)
                q=C(a,4.226,z-.019)+t*(sg*.901)
                seam(p,q,.199)
                if not g.WEB:
                    # Thin, dark reinforcement strips sit below the bolted rails.
                    rails.beam(p+Z*.005,q+Z*.005,.223,.016,Z,'tpsedge')
            for ang in [a,a+pi/3]:
                seam(C(ang-pi/6,1.802,z-.025),C(ang+pi/6,1.802,z-.025),.088)
            if not g.WEB:
                for sg in (-1,1):
                    p=C(a,3.864,z-.010)+t*(sg*.642)
                    panel.rod(p,p+Z*.02,.067,'titan',20)
                    panel.rod(p-Z*.015,p+Z*.01,.051,'graph',20)
                    panel.rod(p-Z*.02,p+Z*.01,.024,'cavity',12)
        else:
            p=C(a,1.43,z-.031);q=C(a,3.060,z-.031)
            rails.beam(p,q,.093,.064,Z,'titan')
            for sg in [-1,1]:
                b=a+sg*pi/20
                rails.beam(q,C(b,3.41,z-.031),.08,.077,Z,'gunmetal')
                rails.bent([C(b,3.41,z-.041),C(b,3.212,z-.141),C(b,2.89,z-.137),C(a+sg*.046,2.67,z-.116),C(a+sg*.046,2.38,z-.052)],.026,'copper' if sg==1 else 'hose',9,.075)
            if not g.WEB:
                for j in range(10):fix.bolt(p.lerp(q,.1*j+.05)-Z*.032,-Z,.012)
    for r in ([4.222] if ship else [1.525,2.99,3.065,4.555]):
        panel.torus(r,.027,z-.05,'titan',count(144,88),8)
    deck.finish(k+'61   Recessed heat shield • cut-through apertures',c,par)
    panel.finish(k+'62   Engine bay collars',c,par)
    rails.finish(k+'63   Radial reinforcements & fairings',c,par,bevel=.006)
    fix.finish(k+'64   Deck fasteners',c,par)
    # Concealed structural webs. They show around the edges at oblique viewing angles.
    if not g.WEB:
        b=Mesh('inner')
        for j in range(36 if ship else 40):
            a=TAU*j/(36 if ship else 40)
            p=C(a,4.434,z+.11);q=C(a,4.28,4.53 if ship else 3.78)
            b.beam(p,q,.083,.141,radial(a),'inner')
            b.beam(p,C(a+.16,4.265,3.04 if ship else 2.4),.06,.088,radial(a),'rib')
        for h in (z+.15,z+.32,z+1.12):
            b.torus(4.275,.044,h,'gunmetal',128,8)
        b.finish(k+'65   Inner frame',c,par)

def skirt_truss(m):
    """Cut 24 X webs in the stiff mating flange. Shallow blackout tray above."""
    from mathutils.geometry import intersect_point_tri_2d
    n=360 if not g.WEB else 192
    edges=[];points=[];apertures=[]
    def loop(vs):
        m0=len(points)
        edges.extend((m0+i,m0+(i+1)%len(vs)) for i in range(len(vs)))
        points.extend(vs)
    for r in (4.512,4.16):
        loop([V((r*ca,r*sa)) for ca,sa in circle(n)])
    for j in range(12):
        a=(j+.5)*TAU/12
        for sg in (-1,1):
            b=a-pi/12+sg*.054
            x,y,_=basis(b)
            pos=C(b,4.332)
            for s in (-1,1):
                for tri in [[(-.084*s,-.206),(.084*s,-.206),(0,-.047)],
                             [(-.121*s,.156),(-.121*s,-.156),(-.035*s,0)]]:
                    if tri[2][0]==0:tri=[(u,v*s) for u,v in tri]
                    pts=[(pos+x*u+y*v).to_2d() for u,v in tri]
                    apertures.append(pts)
                    loop(pts)
    vs,_,fs,*_=delaunay_2d_cdt(points,edges,[],1,.0000003)
    ls=m.loop([(x,y,.003) for x,y in vs])
    hs=m.loop([(x,y,.116) for x,y in vs])
    rim=set()
    for face in fs:
        cent=sum((vs[k] for k in face),V((0,0)))/3
        if cent.length<4.15999 or any(intersect_point_tri_2d(cent,*t) for t in apertures):continue
        m.face([ls[k] for k in face[::-1]],'titan')
        m.face([hs[k] for k in face],'ring')
        for u,v in zip(face,face[1:]+face[:1]):
            if (v,u) in rim:rim.remove((v,u))
            else:rim.add((u,v))
    for u,v in rim:m.face([ls[u],ls[v],hs[v],hs[u]],'gunmetal',u<2*n and v<2*n)
    m.ring(4.199,4.468,.118,.142,'recess',n)

def ship_skirt(c,par):
    m=Mesh();truss=Mesh('ring')
    skirt_truss(m)
    m.ring(4.148,4.246,.076,.292,'ring',count(192,112),bevel=.008)
    m.ring(4.37,4.464,.102,.38,'nozzle',count(192,112))
    m.ring(4.1,4.49,1.67,1.725,'carbon',count(192,112))
    m.ring(4.241,4.466,.37,1.698,'graph',count(192,112))
    for j in range(72):
        a=TAU*j/72
        truss.rbox(a,4.264,1.016,(.082,.062,1.35),'titan')
    for j in range(12):
        a=(j+.50)*TAU/12
        if j%2==0:
            m.rbox(a,4.339,.012,(.195,.471,.019),'recess')
        for sg in [-1,1]:
            m.rbox(a,4.328,.005,(.147,.043,.009),'ring',sg*.225)
            if j%2==0:
                for z in (.293,.633,1.435):
                    truss.rbox(a,4.162,z,(.372,.097,.092),'gunmetal',sg*.298)
        if j%2==0:
            truss.rbox(a,4.222,.845,(.297,.487,1.33),'nozzle')
            truss.rbox(a,4.051,.827,(.054,.412,.604),'carbon')
        if not g.WEB:
            for k in (-1,1):
                ang=a-pi/12+k*.054
                for dd in (-.147,.147):
                    b=C(ang,4.332+dd,.003)
                    truss.rod(b,b-Z*.002,.012,'washer',6)
    m.finish('S66   Stage interface & thrust skirt',c,par)
    truss.finish('S67   Skirt trellis, lugs & pockets',c,par)

def engines(c,par,ship):
    ps=cluster(c,par,ship)
    sub=collection(('S30' if ship else 'B12')+'  •  Deck',c,8)
    flight_deck(sub,par,ps,ship)
    if ship:ship_skirt(sub,par)
