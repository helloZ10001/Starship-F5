"""Built-up cylindrical courses, separate bulkheads and standard fittings."""
import geometry as g
from geometry import *

SHIP_BREAKS=[1.83*i for i in range(21)]
BOOST_BREAKS=[3.01+1.4*i for i in range(4)]+[8.61+1.83*i for i in range(34)]
assert abs(BOOST_BREAKS[-1]-69)<.0001
SHELL=4.50

def roll(c,parent,ship):
    key='S' if ship else 'B'
    br=SHIP_BREAKS if ship else BOOST_BREAKS
    r=SHELL
    rng=random.Random(3030 if ship else 1212)
    skin=Mesh()
    welds=Mesh('weld')
    inner=Mesh('inner')
    for i,(low,high) in enumerate(zip(br,br[1:])):
        mat=rng.choice(['steel','steel','warm','steel','light','cool','steel'])
        offset=rng.uniform(-.0011,.0011)
        ri,ro=r-.021,r+offset
        z0=low+.003;z1=high-.003
        n=count(256,128)
        # Each ring remains a separate linked island in Edit Mode.
        def course(rad,z):return skin.loop([(rad*a,rad*b,z) for a,b in circle(n)])
        p,q=course(ro,z0),course(ro,z1)
        u,v=course(ri,z0),course(ri,z1)
        skin.bridge(p,q,mat,True);skin.bridge(v,u,'inner',True)
        skin.bridge(q,v,'rib');skin.bridge(u,p,'rib')
        if not g.WEB:
            seam=(.973*i+(.15 if ship else 1.141))%TAU
            welds.arc(seam-.0022,seam+.0022,r-.009,r+.0025,z0,z1,'halo',2)
            welds.rod(C(seam,r+.001,z0),C(seam,r+.001,z1),.0048,'weld',6)
        if i>0:
            if g.WEB:
                welds.ring(4.47,4.509,low-.013,low+.013,'weld',128)
            else:
                welds.lathe([(r-.022,low-.014),(r+.0016,low-.017),(r+.004,low-.010),(r+.0071,low-.006),(r+.0072,low+.006),(r+.004,low+.010),(r+.0016,low+.017),(r-.022,low+.014)],'weld',256,wrap=True,
                bandmats=['rib','halo','weld','ring','weld','halo','rib'])
                inner.ring(4.435,4.486,low-.017,low+.017,'inner',144)
    skin.finish(key+'01   Rolled courses  /  '+str(len(br)-1)+' rings',c,parent,props={'courses':len(br)-1,'steel_diameter_m':9.0})
    welds.finish(key+'02   Circumferential & longitudinal welds',c,parent)
    if not g.WEB:
        inner.finish(key+'03   Internal hoops',c,parent)
        rails=Mesh()
        for i in range(96):
            a=(i+.5)*TAU/96
            rails.rbox(a,4.463,(br[0]+br[-1])/2,(.056,.028,br[-1]-br[0]-.07),'inner')
        rails.finish(key+'04   Stringers • inside shell',c,parent)

def ellipsoid(m,z,r,depth,mat='inner',n=128,k=20,hub=.22):
    prof=[]
    for i in range(k+1):
        a=(pi/2-asin(hub/r))*i/k
        prof.append((r*cos(a),z+depth*sin(a)))
    if depth<0:prof.reverse()
    m.lathe(prof,mat,n,caps=False)
    top=z+depth*sqrt(1-(hub/r)**2)
    m.cyl(hub+.012,top-.027,top+.027,'ring',max(24,n//3))
    m.ring(r-.082,r+.015,z-.05,z+.05,'rib',n)
    if not g.WEB:
        for i in range(16):
            a=i*TAU/16
            m.bent([C(a,r0,h) for r0,h in prof],.015,'weld',6)
        for t in [.38,.68]:
            m.torus(r*cos(t*pi/2),.016,z+depth*sin(t*pi/2),'titan',n,6)
    return top

def bulkheads(c,p,ship):
    k='S' if ship else 'B'
    if ship:
        dims=((5.52,-2.01),(16.46,2.37),(25.62,2.24))
    else:dims=((5.53,-2.10),(41.55,2.55),(65.34,2.34))
    for i,(z,d) in enumerate(dims):
        q=Mesh()
        tip=ellipsoid(q,z,4.47,d,n=count(160,64),k=count(26,12),hub=.52)
        q.ring(.40,.62,tip-.076,tip+.076,'titan',count(96,36))
        if not g.WEB:
            for j in range(24):
                a=TAU*j/24
                q.bolt(C(a,.548,tip+.076 if d>0 else tip-.076),Z if d>0 else -Z,.019)
        q.finish(k+str(5+i).zfill(2)+'   '+('Aft dome','Common dome','Forward dome')[i],c,p,props={'status':'Illustrative interior • approximate'})
    f=Mesh()
    start=dims[0][0]+dims[0][1];end=dims[1][0]+dims[1][1]
    r=.21 if ship else .355
    f.cyl(r,start,end,'titan',count(64,24))
    for j in range(1,round((end-start)/2)):
        z=start+2*j
        f.ring(r-.005,r+.055,z-.036,z+.036,'bright',48)
    if not ship:
        # Simplified return-tank volume for sectional display only.
        f.lathe([(1.22,3.85),(1.62,4.5),(1.62,8.6),(.80,9.48)],'inner',80)
        for z in [4.5,5.95,7.25,8.6]:f.torus(1.62,.04,z,'ring',80,6)
    f.finish(k+'08   Tank centre structure • study',c,p,props={'interior':True,'keep_in_section':True})

def belt(m,z,h,n=96,r=4.5,a0=0,a1=TAU,mat='rib',web=False):
    """Short external hat stringers at a skirt or dome station."""
    m.arc(a0,a1,r-.002,r+.021,z,z+.048,'weld',count(192,112))
    m.arc(a0,a1,r-.002,r+.018,z+h-.04,z+h,'ring',count(192,112))
    for i in range(n):
        a=(i+.5)*TAU/n
        if a<a0 or a>a1:continue
        h1=h-.044
        m.rbox(a,r+.035,z+h*.5,(.075,.074,h1),mat)
        if not (web or g.WEB):
            m.rbox(a,r+.012,z+h*.5,(.027,.125,h1),'skin')
            m.rbox(a,r+.071,z+h*.5,(.012,.046,h1-.012),'ring')
            for j in [-1,1]:
                m.rod(C(a,r+.073,z+h/2+j*(h1*.5-.061)),C(a,r+.082,z+h/2+j*(h1*.5-.061)),.016,'titan',8)

def port(m,a,z,r,rad=4.5,open=False,deep=.10,n=36):
    """Concentric cover plate or dark vent in a shallow flared housing."""
    u,v,w=basis(a);base=C(a,rad,z)
    ax=(v,w,u)
    m.rod(base-u*max(r*r/7.7,.035),base+u*.016,r*1.18,'weld',n)
    m.rod(base+u*.014,base+u*.029,r*1.11,'ring',n)
    m.ring(.80*r,.98*r,.025,deep,'titan' if open else 'rib',n,base,ax,.006)
    m.rod(base+u*.028,base+u*(deep*.71),.84*r,'recess' if open else 'lid',n)
    m.donut(base+u*deep,u,.896*r,.025*r,'ring',n,6)
    if not g.WEB:
        for ca,sa in circle(12 if r<.24 else 20):
            m.bolt(base+u*.029+(v*ca+w*sa)*(1.048*r),u,min(.011,r*.047))
        if not open:
            for t in [-.37,.37]:
                q=base+u*(deep*.71)+v*(t*r)
                m.bent([q-Z*r*.23,q-Z*r*.23+u*.044,q+Z*r*.23+u*.044,q+Z*r*.23],.012,'ring',8,.023)

def sensor(m,a,z,w,h,r=4.50,mat='sensor',rounded=.055):
    u,v,_=basis(a);base=C(a,r,z)
    for dw,dep,th,ma in [(.077,-.045,.063,'weld'),(.04,.016,.023,'black'),(0,.037,.016,mat)]:
        pts=round_rect(0,0,w+dw,h+dw,rounded,3)
        m.poly(pts,base+dep*u,v,Z,u*th,ma,True)
    if not g.WEB:
        for k in [-1,1]:
            for j in [-1,1]:m.bolt(base+u*.053+v*((w-.073)*.5*j)+Z*((h-.073)*.5*k),u,.009)

def cable_leg(m,a,z0,z1,ro=4.615,pitch=.67,r=.034,t=0,mat='ring',start=True):
    u,v,_=basis(a);off=v*t
    m.rod(C(a,ro,z0)+off,C(a,ro,z1)+off,r,mat,count(14,8))
    n=max(1,round((z1-z0)/pitch))
    for j in range(n):
        z=lerp(z0,z1,(j+.38)/n)
        q=C(a,ro,z)+off
        m.rod(q-Z*.029,q+Z*.029,r+.011,'titan',count(12,8))
        m.rbox(a,(4.485+ro)*.5,z,(ro-4.485,2*r+.043,.046),'rib',t=t)
        if not g.WEB:
            m.rbox(a,4.502,z,(.036,2*r+.134,.114),'weld',t=t)
            for s in [-1,1]:m.bolt(C(a,4.52,z)+v*(t+s*(r+.046)),u,.012)

def lens_box(m,a,z,r=4.50,tilt=0,scale=1):
    u,v,_=basis(a);base=C(a,r,z)
    m.rbox(a,r+.065*scale,z,(.152*scale,.221*scale,.246*scale),'ring')
    q=base+u*.128*scale
    axis=u*cos(tilt)+Z*sin(tilt)
    for i,(h,rr,ma) in enumerate(((.091,.101,'graph'),(.116,.082,'titan'),(.122,.065,'black'),(.128,.051,'lens'))):
        m.rod(q+axis*(h-.043)*scale,q+axis*h*scale,rr*scale,ma,24)

def raised_letters(name,txt,height,a,z,r,parent,c,vertical=True,mat='darkink',roll=0):
    """In-file Bfont outlined into mesh. Local +Z is the lettering normal."""
    curve=bpy.data.curves.new(name,'FONT')
    curve.body=txt;curve.extrude=.0015;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.resolution_u=7
    curve.size=height*1.41;curve.space_character=1.025
    t=object_at(name,curve,c,None)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    data=bpy.data.meshes.new_from_object(t.evaluated_get(deps))
    bpy.data.objects.remove(t,do_unlink=True)
    bpy.data.curves.remove(curve)
    for pt in data.vertices:
        x,y,h=pt.co
        if vertical:x,y=-y,x
        x,y=x*cos(roll)-y*sin(roll),x*sin(roll)+y*cos(roll)
        if callable(r):
            rr=r(z+y)
        else:rr=r
        pt.co=C(a+x/rr,rr+h,z+y)
    data.update();data.materials.append(M[mat])
    return object_at(name,data,c,parent)
