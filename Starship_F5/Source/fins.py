"""Super Heavy Block 1: four steel lattice fins, catch points and crown."""
from geometry import *
import geometry as g
import shell

FIN_ANGLES=[60,120,240,300]
PIVOT=67.742
def scallop(m,p1,p2,cells,outer=False,short=False):
    p1,p2=V(p1),V(p2)
    distance=(p2-p1).length
    u=(p2-p1).normalized();side=Z.cross(u)
    thick=.047 if outer else .024
    height=.23 if outer else .216
    down=-.232 if outer else -.219
    lp=[(distance,height),(0,height)]
    sub=10 if not g.WEB else 5
    pitch=distance/cells
    for i in range(cells):
        for j in range(sub):
            a=pi*j/sub
            x=pitch*(i+.5-.5*cos(a))
            z=down+(.132 if outer else .116)*sin(a)
            lp.append((x,z))
    lp.append((distance,down))
    m.poly(lp,p1-side*thick*.5,u,Z,side*thick,'grid')
    if outer:
        m.beam(p1+Z*(height-.018),p2+Z*(height-.018),thick+.015,.038,Z,'grid')
        if not g.WEB:
            for i in range(cells):
                t=(i+.5)/cells
                m.rod(p1.lerp(p2,t)+side*(thick*.52)+Z*.163,p1.lerp(p2,t)+side*(thick*.66)+Z*.163,.012,'gridedge',9)

def lattice(c,fin,tag):
    m=Mesh('grid')
    x0=.43;pitch=.398;nx,ny=8,6
    R=ny*pitch/2
    x1=x0+nx*pitch
    def pt(i,j):return V((x0+pitch*i,-R+pitch*j,0))
    for j in [0,ny]:scallop(m,pt(0,j),pt(nx,j),nx,True)
    for i in [0,nx]:scallop(m,pt(i,0),pt(i,ny),ny,True)
    for b in range(-nx+1,ny):
        i0=max(0,-b);i1=min(nx,ny-b)
        for f in [-1,1]:
            j0=i0+b if f==1 else ny-i0-b
            j1=i1+b if f==1 else ny-i1-b
            scallop(m,pt(i0,j0),pt(i1,j1),(i1-i0)*2)
    m.finish(tag+'  /  Diamond lattice & scalloped vanes',c,fin,bevel=.003,segments=2)
    r=Mesh('grid')
    # A triangular fork connects the full-width spar to the bearing spindle.
    for sg in [-1,1]:
        r.beam((.051,sg*.148,0),(x0,sg*R,0),.063,.395,Z,'grid')
        r.beam((-.024,sg*.082,-.18),(x0,sg*.674,-.20),.078,.089,Z,'gunmetal')
        r.beam((-.024,sg*.082,.18),(x0,sg*.674,.20),.078,.089,Z,'gunmetal')
        r.poly([(.018,-.106),(.129,-.236),(.483,-.234),(.487,.229),(.18,.225),(.018,.147)],Y*(sg*.105-.026),X,Z,Y*.052,'titan')
        r.rod((.315,sg*.133,-.13),(.315,sg*.288,-.13),.051,'bronze',16)
        r.poly([(.11,-.12),(.218,-.354),(.407,-.263),(.438,.1),(.19,.174)],Y*(sg*.285-.023),X,Z,Y*.046,'gunmetal')
        r.rod((.297,.261*sg,-.224),(.297,.323*sg,-.224),.051,'bolt',16)
        for x in [.27,.39]:
            for h in [-.13,.13]:r.bolt((x,sg*.134,h),Y*sg,.018)
    r.rod((-.219,0,0),(.338,0,0),.158,'gunmetal',32)
    r.rod((.152,0,0),(.303,0,0),.227,'grid',32)
    r.donut((.124,0,0),X,.169,.029,'bronze',40,7)
    r.finish(tag+'  /  Root fork & axle',c,fin,bevel=.007)
    m=Mesh('grid')
    if not g.WEB:
        for i in range(nx):
            for j in range(ny):
                q=pt(i+.5,j+.5)
                # Weld beads sit just below the top edge of alternate intersections.
                m.rod(q+Z*.147,q+Z*.213,.023,'grid',6)
        for sg in [-1,1]:
            for j in range(4):
                m.box((.426,sg*(.17+j*.271),.065),(.093,.058,.3),'titan')
                for z in [.141,-.02]:
                    m.bolt((.381,sg*(.17+j*.271),z),-X,.017)
    m.finish(tag+'  /  Joint welds',c,fin)

def make_fins(c,p,controls):
    fixed=Mesh('ring')
    template=[]
    for i,ang in enumerate(FIN_ANGLES):
        a=ang*D;u,v,_=basis(a)
        q=C(a,4.618,PIVOT)
        base=anchor('Fin axle  /  %03d°'%ang,c,p,q,(0,0,a-pi/2),.311)
        fin=anchor('Grid  /  %03d°'%ang,c,base,size=.54)
        fin['component']='grid';fin['azimuth']=ang;fin['side']=1 if i in [0,2] else -1
        fin['purpose']='Rotate local X about spindle'
        controls.append(fin)
        label='G%d'%(i+1)
        if not i:
            lattice(c,fin,label)
            template=[ob for ob in c.objects if ob.parent==fin]
        else:
            for ob in template:instance(ob,label+ob.name[2:],c,fin)
        fixed.flange(q-u*.091,u,.444,.167,'weld',40,16)
        fixed.flange(q-u*.044,u,.347,.093,'titan',40,14)
        fixed.flange(q+u*.015,u,.266,.082,'ring',40,12)
        fixed.donut(q+u*.019,u,.222,.018,'gunmetal',40,7)
        for sg in [-1,1]:
            v1=q+v*(.351*sg)-u*.039
            v2=q+v*(.112*sg)+u*.106-Z*.623
            fixed.beam(v1,v2,.083,.087,u,'titan')
            fixed.rod(v2-Z*.095,v2+Z*.094,.048,'ring',14)
            fixed.bolt(v2+u*.035,u,.035)
            # Motor enclosures live inside the crown.
            if not g.WEB:
                fixed.rbox(a,3.974,PIVOT+.082,(.793,.371,.547),'titan',sg*.323)
                fixed.rbox(a,3.526,PIVOT+.082,(.12,.295,.478),'ring',sg*.323)
                fixed.rod(C(a,3.851,PIVOT-.31)+v*sg*.35,C(a,3.851,PIVOT+.593)+v*sg*.35,.127,'gunmetal',24)
                fixed.bent([C(a,4.46,PIVOT-.76)+v*sg*.52,C(a,3.959,PIVOT-.55)+v*sg*.64,C(a,3.84,PIVOT-.141)+v*.64*sg,C(a,3.84,PIVOT-.141)+v*sg*.39],.041,'hose',9,.121)
    fixed.finish('B20   Bearing pedestals & actuators',c,p,bevel=.005)

def catch(c,p):
    m=Mesh();pins=Mesh();parts=Mesh()
    for a in (pi/2,pi*1.5):
        u,v,_=basis(a)
        z=67.319
        # Machined trunnion with shims, wear plate, box lugs and dark run-out ramps.
        for r,d,w,h,ma in [(4.459,.095,.802,1.21,'weld'),(4.547,.061,.665,1.093,'rib'),(4.60,.079,.522,.881,'titan')]:
            m.poly(round_rect(0,0,w,h,.165,7),C(a,r,z),v,Z,u*d,ma)
        # Tapered shoulder, milled cheeks and the underside of the projecting lug.
        def block(outline,t0,t1,ma):
            m.poly(outline,Z*z+v*t0,u,Z,v*(t1-t0),ma)
        shoulder=[(4.621,-.208),(5.016,-.208),(5.093,-.138),(5.093,.067),
                  (4.728,.245),(4.621,.245)]
        block(shoulder,-.191,.191,'rib')
        block([(4.667,-.158),(4.723,-.201),(5.002,-.201),(5.078,-.136),
               (5.082,.053),(4.713,.225),(4.667,.215)],-.202,.202,'titan')
        block([(4.625,-.168),(4.649,-.22),(4.719,-.265),(5.019,-.265),
               (5.073,-.20),(5.073,-.149)],-.211,.211,'gunmetal')
        m.rbox(a,4.865,z-.266,(.291,.392,.025),'ring')
        # The small front retainer is set on a metal face, never detached.
        m.rbox(a,5.089,z-.055,(.024,.368,.212),'gunmetal')
        m.rbox(a,5.106,z-.054,(.027,.313,.177),'graph')
        top0=C(a,4.703,z+.243)
        top1=C(a,5.108,z+.054)
        m.beam(top0,top1,.42,.038,Z,'ring')
        for s in (-1,1):
            block([(4.669,-.074),(4.674,.213),(4.73,.214),(5.065,.054),
                   (5.065,-.091),(5.027,-.131),(4.786,-.131)],s*.201,s*.214,'titan')
            m.beam(top0+v*s*.179,top1+v*s*.179,.018,.056,Z,'bright')
            m.rbox(a,5.113,z-.053,(.017,.018,.16),'ring',.148*s)
            for h in (-.108,.000):
                m.bolt(C(a,5.122,z+h)+v*.144*s,u,.009)
            if not g.WEB:
                for j in range(7):
                    q=top0.lerp(top1,(j+.4)/7)+v*.197*s+Z*.018
                    m.bolt(q,(u*.42+Z*.91).normalized(),.007)
                for j in (-1,1):
                    k=C(a,4.724,z+.303*j)+v*s*.146
                    m.rod(k-u*.069,k-u*.029,.034,'weld',18)
                    m.bolt(k-u*.028,u,.020)
                for i in range(8):
                    m.bolt(C(a,4.556,z-.466+i*.133)+v*.364*s,u,.009)
        if not g.WEB:
            for r in [.778,.944]:
                for s in [-1,1]:
                    m.rod(C(a,4+r,z-.271)+v*s*.143,C(a,4+r,z-.28)+v*s*.143,.016,'washer',12)
            m.rbox(a,4.681,z-.377,(.018,.154,.031),'darkink')
        for s in [-1,1]:
            m.rbox(a,4.761,z+.01,(.293,.068,.236),'titan',s*.213)
            m.bolt(C(a,4.761,z)+v*s*.248,v*s,.049)
            for j in range(6):
                m.bolt(C(a,4.611,z-.35+j*.139)+v*s*.278,u,.016)
        for k in [-5,-4,-3,-2,-1,1,2,3,4,5]:
            aa=a+k*TAU/96
            low=63.672+.028*abs(k)
            high=65.51
            pins.rbox(aa,4.591,(high+low)/2,(.126,.116,high-low),'protect')
            pins.rbox(aa,4.592,low-.052,(.097,.107,.098),'graph')
        # Mid-body guide shoe and six discrete dark slip ramps.
        z=40.84
        m.sleeve(a,4.491,z,1.96,.301,.103,'titan',12)
        m.sleeve(a,4.593,z,1.76,.192,.036,'ring',12)
        for j in [-3,-2,-1,1,2,3]:
            aa=a+j*TAU/96;u1,v1,_=basis(aa)
            h=[0,2.04,1.79,1.563][abs(j)]
            yz=[(-.083,-h/2),(.083,-h/2),(.107,-h/2+.133),(.107,-.218),(.058,-.137),(.058,.137),(.107,.218),(.107,h/2-.133),(.083,h/2),(-.083,h/2),(-.106,h/2-.133),(-.106,.218),(-.058,.137),(-.058,-.137),(-.106,-.218),(-.106,-h/2+.133)]
            parts.poly(yz,C(aa,4.493,z),v1,Z,u1*.167,'protect')
            for ss in [-1,1]:
                parts.rbox(aa,4.661,z+ss*.247,(.012,.061,.104),'graph')
                parts.bolt(C(aa,4.669,z+ss*.252),u1,.011)
        m.rbox(a,4.703,z,(.284,.283,.269),'gunmetal')
        m.rbox(a,4.818,z-.047,(.198,.305,.154),'graph')
        for sg in [-1,1]:
            m.rbox(a,4.806,z+.101,(.178,.065,.083),'ring',sg*.109)
            m.bolt(C(a,4.903,z+.095)+v*sg*.111,u,.015)
    m.finish('B21   Catch pins & stabilizer sockets',c,p,bevel=.01)
    pins.finish('B22   Black stringer extensions',c,p,bevel=.004)
    parts.finish('B23   Painted guide ramps',c,p,bevel=.009)

def crown(c,p):
    m=Mesh('rib');post=Mesh();fix=Mesh('ring')
    m.ring(4.162,4.505,68.89,68.996,'ring',count(192,96),bevel=.006)
    m.ring(4.15,4.23,68.696,68.958,'gunmetal',count(192,96))
    n=96
    for j in range(n):
        a=j*TAU/n
        L,H=64.651,68.917
        lift=j in (24,72)
        near_grid=min(abs(a-th*D) for th in FIN_ANGLES)
        sections=[(L,H)]
        if near_grid<.087:sections=[(L,67.268),(68.217,H)]
        if lift:sections=[(63.674,66.711),(68.012,H)]
        for z0,z1 in sections:
            u,v,_=basis(a)
            h=z1-z0;zc=(z0+z1)/2
            # Pressed Z-profile channels with a small open foot.
            if g.WEB:
                post.rbox(a,4.559,zc,(.131,.118,h),'rib')
            else:
                post.rbox(a,4.509,zc,(.023,.197,h),'skin')
                post.rbox(a,4.572,zc,(.115,.042,h),'titan')
                post.rbox(a,4.629,zc,(.025,.107,h),'ring')
                post.rbox(a,4.634,z1-.118,(.029,.129,.216),'rib')
                foot=C(a,4.578,z0)
                post.poly([(-.064,.001),(.064,.001),(.064,.062),(.010,.119),(-.064,.131)],foot-v*.05,u,Z,v*.10,'titan')
                for t in [-.077,.077]:
                    for f in [.081,.184,.312,.492,.667,.818,.925]:
                        q=C(a,4.521,z0+h*f)+v*t
                        fix.rod(q,q+u*.006,.011,'halo',6)
                fix.bolt(C(a,4.648,z1-.096),u,.013)
        if j%4==0:
            m.rbox(a,4.289,68.722,(.242,.113,.329),'rib')
            m.rbox(a,4.227,68.832,(.383,.128,.098),'ring')
        if not g.WEB:
            for b in [a-.013,a+.013]:
                fix.rod(C(b,4.389,68.993),C(b,4.389,68.998),.02,'washer',12)
                fix.rod(C(b,4.389,68.997),C(b,4.389,68.999),.015,'bolt',6)
    # Upper deck brackets, observation slots and removable-ring clamps.
    for i in range(12):
        a=i*TAU/12;u,v,_=basis(a)
        if any(abs(a-ang*D)<.01 for ang in FIN_ANGLES):
            continue
        m.rbox(a,4.202,67.73,(.281,.19,1.777),'titan')
        m.beam(C(a,4.209,68.748),C(a,3.416,66.785),.104,.124,v,'rib')
        m.rbox(a,3.708,66.952,(.717,.661,.141),'titan')
        if not g.WEB:
            for sg in [-1,1]:
                for j in (-.18,0,.18):
                    fix.bolt(C(a,3.65+j,67.024)+v*(sg*.246),Z,.016)
    for j in range(4):
        a=(.57,pi-.57,pi+.57,TAU-.57)[j]
        a2=j*pi/2+.29
        u,v,_=basis(a)
        shell.sensor(m,a,64.086,.801,.417,4.5,'lid',.138)
        shell.port(m,a,64.08,.117,4.574,True,.056,20)
        m.rbox(a2,4.632,68.598,(.215,.237,.386),'skin')
        shell.lens_box(m,a2,68.683,4.696,.70,.874)
    for j in range(4):
        a=pi/4+j*pi/2
        shell.port(m,a,68.253,.156,4.604,True,.188,24)
        u,v,w=basis(a)
        m.rod(C(a,4.704,68.228),C(a,4.845,68.12),.116,'gunmetal',20)
        m.rod(C(a,4.82,68.14),C(a,4.851,68.115),.093,'recess',20)
    m.finish('B24   Vents, crown deck & braces',c,p,bevel=.004)
    post.finish('B25   Forward skirt • 96 channel stations',c,p,bevel=.0026)
    fix.finish('B26   Crown attachment hardware',c,p)
    shell.raised_letters('B12  /  Barrel identification','B12',.287,pi-.30,63.94,4.506,p,c,False)
    shell.raised_letters('B12  /  Service mark','B12',.191,.308,63.84,4.506,p,c,False)

def forward_bay(c,p):
    """Visible only with the vented ring lifted. The deck is a visual study."""
    floor=Mesh('titan');posts=Mesh('rib');lines=Mesh('titan');fix=Mesh('bolt')
    def head(r):
        return 65.34+2.34*sqrt(max(0,1-(r/4.47)**2))
    def seat(a,r,off=0):
        return C(a,r,head(r)+off)
    def normal(a,r):
        return (radial(a)*((head(r-.01)-head(r+.01))/.02)+Z).normalized()
    for r in [2.84,3.545]:
        floor.torus(r,.035,head(r)+.094,'gunmetal',count(156,96),7)
        if not g.WEB:
            lines.torus(r-.057,.0155,head(r-.057)+.104,'ring',152,8)
    def mount(a,r,inc):
        n=normal(a,r)
        return seat(a,r,.095)+inc*n
    # Segmented inspection apron on the shoulder of the forward dome.
    for i in range(48):
        a=TAU/48*(i+.5)
        u,v,_=basis(a)
        k=pi/48-.0022
        centre=mount(a,3.195,0)
        n=normal(a,3.195)
        axis=v.cross(n)
        frame=(axis,v,n)
        pts=[]
        for j in range(5):
            ang=lerp(a-k,a+k,j/4)
            pts.append([mount(ang,rr,th) for rr,th in ((3.55,-.021),(2.85,-.021),(2.85,.017),(3.55,.017))])
        floor.loft(pts,('ring' if i%4==2 else 'titan'))
        if i%4 in (1,2) or i%7==0:
            floor.box(centre+n*.024,(.106,.314,.014),'graph',frame)
            floor.box(centre+n*.032,(.084,.292,.006),'recess',frame)
            if not g.WEB:
                for j in range(-3,4):posts.box(centre+n*.036+v*(j*.039),(.083,.007,.007),'nozzle',frame)
        if not g.WEB:
            for t in [-1,1]:
                for r in (2.905,3.498):
                    b=a+t*.045
                    fix.bolt(mount(b,r,.017),normal(b,r),.0094)
            posts.beam(mount(a+k,3.548,.019),mount(a+k,2.843,.021),.023,.020,n,'rib')
        if i%3==0:
            posts.rod(mount(a,3.45,-.136),mount(a,3.45,0),.043,'gunmetal',10)
    # Two lifting/inspection points, the top service cap and two runs of trunking.
    for a in [pi/2,pi*1.5]:
        n=normal(a,1.36)
        q=seat(a,1.36,.082)
        posts.flange(q,n,.254,.126,'ring',count(40,24),12)
        posts.donut(q+n*.014,n,.162,.026,'titan',32,8)
        posts.flange(q+n*.036,n,.134,.046,'gunmetal',count(32,16),6)
        for sign in (-1,1):
            route=[seat(a,r,.052)+tangent(a)*(.044*sign) for r in (1.49,1.83,2.08,2.32,2.61)]
            route+=[seat(a,2.744,.217)+tangent(a)*(.094*sign),seat(a,3.144,.222)+tangent(a)*(.094*sign),seat(a,3.55,.202)+tangent(a)*(.093*sign),seat(a,3.96,.555)+tangent(a)*(.237*sign)]
            lines.bent(route,.032 if sign==1 else .023,'ring' if sign==1 else 'hose',count(12,7),.113)
            if not g.WEB:
                for idx in [1,2,3,4]:
                    r=(1.49,1.83,2.08,2.32,2.61)[idx]
                    n2=normal(a,r);v=tangent(a)
                    posts.box(route[idx],(.052,.078,.087),'titan',(v.cross(n2),v,n2))
    for j in range(16):
        a=(j+.52)*TAU/16
        n=normal(a,2.28)
        point=seat(a,2.28,.013)
        if j%4!=0:
            floor.box(point,(.431,.109,.021),'graph',(tangent(a).cross(n),tangent(a),n))
            if not g.WEB:
                for sg in [-1,1]:
                    fix.bolt(point+tangent(a).cross(n)*.172*sg+n*.012,n,.01)
    pos=Z*(head(.52)+.086)
    posts.flange(pos,Z,.370,.087,'titan',count(72,32),18)
    posts.flange(pos+Z*.036,Z,.269,.052,'ring',count(56,32),8)
    posts.flange(pos+Z*.107,Z,.193,.098,'gunmetal',count(48,28))
    posts.donut(pos+Z*.092,Z,.184,.026,'bright',count(40,24),6)
    for a in [pi/4,5*pi/4]:
        lines.bent([seat(a,.17,.159),seat(a,.588,.20),seat(a,.867,.042),seat(a,1.18,.042),seat(a,1.54,.043),seat(a,1.97,.041),seat(a,2.42,.043),seat(a,2.795,.085)],.024,'titan',10,.081)
    # Grid fin drive covers are paired around the radial spindle.
    for ang in FIN_ANGLES:
        a=ang*D
        u,v,_=basis(a)
        q=C(a,3.784,PIVOT+.039)
        posts.rod(q-u*.468,q+u*.667,.199,'nozzle',count(40,20))
        posts.flange(q-u*.414,-u,.274,.116,'titan',count(40,20),14)
        posts.flange(q-u*.453,-u,.155,.071,'ring',count(36,20),8)
        for sg in (-1,1):
            ctr=q+sg*v*.359-u*.218
            posts.rbox(a,3.814,PIVOT+.417,(.448,.338,.165),'rib',sg*.348)
            posts.rbox(a,3.814,PIVOT+.459,(.393,.274,.105),'titan',sg*.348)
            posts.flange(ctr-u*.131,-u,.146,.108,'gunmetal',count(24,12),8)
            posts.flange(ctr-u*.161,-u,.108,.031,'ring',count(24,12),0)
            lines.bent([ctr-u*.163,ctr-u*.31,ctr-u*.316+v*sg*.248,ctr-u*.285+v*sg*.448-Z*.044,ctr+v*sg*.453-Z*.374,ctr+v*sg*.462+u*.844-Z*.563],.034,'hose',count(12,7),.178)
            for dy,dz in ((.462,.563),(.358,.381),(.437,.381)):
                posts.flange(ctr+v*sg*dy+u*.764-Z*dz,-u,.059 if dz>.5 else .041,.103,'ring',14,4)
            if not g.WEB:
                for k in range(5):
                    posts.rbox(a,3.814,PIVOT+.493,(.313,.015,.055),'ring',sg*(.348+(k-2)*.047))
                for sign in [-1,1]:
                    for dr in (-.166,.166):
                        fix.bolt(C(a,3.814+dr,PIVOT+.512)+v*sg*(.348+sign*.119),Z,.011)
                for dd in (.063,.142):
                    lines.bent([ctr+v*sg*.093,ctr+v*sg*(.255+dd),ctr+v*sg*(.295+dd)+u*.301,ctr+v*sg*(.295+dd)+u*.848-Z*.381],.015,'ring',9,.087)
    floor.finish('B27   Forward dome • radial service panels',c,p,bevel=.003)
    posts.finish('B28   Deck supports, drives & lifting bosses',c,p,bevel=.003)
    lines.finish('B29   Umbilicals & harness runs',c,p)
    fix.finish('B30   Dome cover fasteners',c,p)

def build(c,p,controls):
    make_fins(c,p,controls)
    crown(c,p)
    forward_bay(c,p)
    catch(c,p)
    mark('Crown and four grid fins ready')
