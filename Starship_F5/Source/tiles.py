"""Tangent ogive and a discrete thermal protection system.
A near-hexagonal Voronoi lattice is developed on local tangent cones. The row
population drops automatically as the tip is approached. Each ceramic piece is
its own closed island in the detailed model, grouped into maintenance zones.
"""
from geometry import *
import geometry as g
import shell

R0=4.5
START=36.60
TIP=49.936
TIP_R=.885
L=TIP-TIP_R-START
OGIVE=(L*L+R0*R0-TIP_R*TIP_R)/(2*(R0-TIP_R))
JOIN=asin(L/(OGIVE-TIP_R))
TRANS=START+JOIN*OGIVE
LIMIT=TRANS+(pi/2-JOIN)*TIP_R
ZJ=START+OGIVE*sin(JOIN)
def surf(s,off=0.):
    """Return radius, height, inward meridional slope angle at arc length s."""
    if s<=START:return R0+off,s,0.
    if s<=TRANS:
        t=(s-START)/OGIVE
        return R0-OGIVE+(OGIVE+off)*cos(t),START+(OGIVE+off)*sin(t),t
    t=JOIN+(s-TRANS)/TIP_R
    return (TIP_R+off)*cos(t),TIP-TIP_R+(TIP_R+off)*sin(t),t
def at_z(z):
    if z<=START:return z
    if z<ZJ:return START+OGIVE*asin((z-START)/OGIVE)
    return TRANS+TIP_R*(asin(clamp((z-TIP+TIP_R)/TIP_R,0,1))-JOIN)
def radius(z):
    return surf(at_z(z))[0]
def xyz(a,s,d=0.):
    r,z,t=surf(s,d)
    return (r*sin(a),-r*cos(a),z)
def shield_limit(z):
    # Distinctive steps at the forward fairing, payload bay and flap roots.
    return D*curve([(0,87.2),(9.04,87.2),(9.13,115),(11.94,115),(14.64,103.3),
                    (26.52,103.3),(26.62,105.2),(28.53,105.2),(28.64,103.3),
                    (33.55,103.3),(33.70,130.6),(34.55,130.6),(37.45,109.5),
                    (37.61,89.1),(41.0,89.1),(41.17,128.8),(45.3,122.6),
                    (47.65,130.5),(48.20,153),(48.61,180),(50,180)],z)
def cone(c,p):
    # The ogive is spun from multiple courses, with a rounded nose, not a cone primitive.
    br=[START,38.28,40.78,42.10,44.30,46.16,47.77,49.18,49.65,TIP]
    q=Mesh('satin');lines=Mesh('weld')
    for j,(a,b) in enumerate(zip(br,br[1:])):
        u,v=at_z(a),at_z(b)
        n=count(256,112)
        k=max(3,ceil((v-u)/(.21 if g.WEB else .102)))
        prof=[surf(lerp(u,min(LIMIT-.008,v),i/k))[:2] for i in range(k+1)]
        q.lathe(prof,'spun' if j in (2,5) else 'satin',n,caps=False)
        if a<49:
            lines.torus(radius(a),.011,a,'weld',n,6)
        if not g.WEB:
            # Panel seams on the gores at the upper end.
            nn=16 if a>=42.1 else 8
            for i in range(nn):
                angle=(i+.45)*TAU/nn
                if abs((angle+pi)%TAU-pi)<1.28:continue
                if b<49.65:lines.bent([C(angle,r,z) for r,z in prof],.0052,'weld',6)
    q.cyl(.012,TIP-.02,TIP,'satin',24)
    q.finish('S10   Tangent ogive • nine courses',c,p)
    lines.finish('S11   Gores & welds',c,p)
    if not g.WEB:
        frames=Mesh()
        for z in [36.56,38.27,40.73,42.1,44.24,46.08,47.70]:
            r=radius(z);frames.ring(r-.138,r-.018,z-.043,z+.043,'inner',112)
        for i in range(32):
            frames.bent([C(i*TAU/32,r-.06,z) for r,z in (surf(START+j*.28)[:2] for j in range(47))],.032,'inner',7)
        frames.finish('S12   Nose subframes',c,p)

PALETTE=[0,0,0,1,1,2,3,3,4,5,5,6,0,0,0,3,5,0,7]
def tile_id(rng):
    return 'tile'+str(rng.choice(PALETTE))
def put_tile(m,poly,mapper,mat,depth=.061,base=.013,gap=.004,edge=.0036,underside='mat',outline='tpsedge',curved=False):
    """A tile can be edited with L (Select Linked). Mapper uses surface coordinates."""
    if len(poly)<3:return False
    poly=clean2(poly,.0011)
    if len(poly)<3 or abs(area2(poly))<.00045:return False
    if area2(poly)<0:poly=poly[::-1]
    cx=sum(x for x,y in poly)/len(poly);cy=sum(y for x,y in poly)/len(poly)
    rad=sum(hypot(x-cx,y-cy) for x,y in poly)/len(poly)
    def loop(d,shrink):
        t=max(.38,1-shrink/rad)
        return m.loop([mapper(lerp(cx,x,t),lerp(cy,y,t),d) for x,y in poly])
    # Use the same closed, bevelled ceramic pieces in Blender and the viewer.
    b=loop(base,gap*.55)
    a=loop(depth-edge,gap*.52)
    t=loop(depth,gap*.52+edge)
    m.face(b[::-1],underside)
    m.bridge(b,a,underside)
    m.bridge(a,t,outline)
    if curved:
        center=m.loop([mapper(cx,cy,depth)])[0]
        for i in range(len(t)):m.face((t[i-1],t[i],center),mat,True)
    else:m.face(t,mat)
    return True


def witness(m,mid,u,v,seed):
    """Small chalk inspection strokes, indexed within this model only."""
    if g.WEB:return
    rng=random.Random(seed)
    # The marks follow the local ceramic face rather than a projected texture.
    theta=rng.randrange(6)*pi/3+rng.uniform(-.089,.089)
    x=(cos(theta)*u+sin(theta)*v).normalized()
    y=(-sin(theta)*u+cos(theta)*v).normalized()
    n=x.cross(y).normalized()
    start=mid+n*.00045-x*.027
    glyphs=('abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg')
    coords={'a':(0,2,1,2),'b':(1,2,1,1),'c':(1,1,1,0),'d':(0,0,1,0),'e':(0,1,0,0),'f':(0,2,0,1),'g':(0,1,1,1)}
    for j,num in enumerate(f'{seed%100:02d}-{(seed//111)%100:02d}'):
        p=start+x*(j*.012)+y*rng.uniform(-.0013,.0013)
        sx=.007;sy=.0076
        for ch in 'g' if num=='-' else glyphs[int(num)]:
            x1,y1,x2,y2=coords[ch]
            q=p+x*(x1+.16*y1)*sx+y*y1*sy
            r=p+x*(x2+.16*y2)*sx+y*y2*sy
            d=n.cross((r-q).normalized())*rng.uniform(.00058,.00088)
            m.patch([q-d,r-d,r+d,q+d],'whitecer')
    m.patch([start+x*.062,start+x*.065,start+x*.065+y*.006,start+x*.062+y*.005],'whitecer')

def inspection(m,a,z):
    n=radial(a);u=tangent(a)
    mid=C(a,4.5633,z)
    for sg in (-1,1):
        x=(u+sg*Z).normalized();y=(-sg*u+Z).normalized()
        r=mid+n*(.002+.0017*sg)
        m.box(r,(.142,.038,.0022),'gold',(x,y,n))
        m.box(r+n*.0013,(.127,.024,.0012),'warning',(x,y,n))
        for end in [-.057,.057]:
            t=r+x*end+n*.0025
            m.box(t,(.019,.032,.0017),'ring',(x,y,n))
            m.rod(t+n*.0008,t+n*.003,.005,'washer',8)

# The fixed hinge shoes and their upper fairing are separate from the skin.
# The following meridional profiles reserve a band for the seal underneath.
# Profiles use ship-local height, windward edge and leeward edge, in metres.
AFT_SEAT=[(.019,-.422,.411),(11.78,-.422,.411),(12.10,-.571,.477),
          (12.44,-.574,.493),(12.94,-.505,.429),(13.48,-.316,.241),
          (13.75,-.214,.146)]
FORE_SEAT=[(37.34,-.421,.413),(43.21,-.421,.413),(43.62,-.564,.489),
           (43.91,-.564,.489),(44.35,-.466,.395),(44.88,-.246,.172),
           (45.018,-.173,.099)]

def seat_edges(profile,z):
    for (a,lo,hi),(b,l1,h1) in zip(profile,profile[1:]):
        if z<=b:
            t=clamp((z-a)/(b-a),0,1)
            return lerp(lo,l1,t),lerp(hi,h1,t)
    return profile[-1][1:]

def trim_seat(poly,mapper,profile):
    # Clip the contact-side edges of the unwrapped polygon before giving
    # it thickness. Work on the local cone, keeping every retained tile closed.
    def wall(u,v):
        _,y,z=mapper(u,v,.038)
        return y,z
    y,z=wall(0,0)
    if z<profile[0][0]-.23 or z>profile[-1][0]+.23 or abs(y)>.88:return poly
    lo,hi=seat_edges(profile,z)
    sign=-1 if y<-.04 else 1
    side=0 if sign<0 else 1
    a,b=z-.149,z+.149
    k=(seat_edges(profile,b)[side]-seat_edges(profile,a)[side])/(b-a)
    edge=(lo if sign<0 else hi)+sign*.006
    def margins(u,v):
        y1,z1=wall(u,v)
        return (sign*(y1-edge-k*(z1-z)),profile[0][0]-z1,z1-profile[-1][0])
    # At either end of a seat make one clean transverse closing row.
    d=margins(0,0)
    j=max(range(3),key=lambda i:d[i])
    if d[j]>.209:return poly
    if d[j]<-.23:return []
    dx=(margins(.01,0)[j]-margins(-.01,0)[j])*50
    dy=(margins(0,.01)[j]-margins(0,-.01)[j])*50
    q=clean2(clip(poly,-dx,-dy,d[j]),.0038)
    if abs(area2(q))<.00116:return []
    return q

def seat_lining(c,p):
    """Recessed contoured strip and perimeter stitching beneath the bearing."""
    bed=Mesh('graph');rim=Mesh('felt');hardware=Mesh('titan')
    for sg in (-1,1):
        for profile in (AFT_SEAT,FORE_SEAT):
            def map_edge(z,u,off):
                # Parameterisation is shared with the cone, including surface normals.
                s=at_z(z); r,_,_=surf(s,.038)
                lo,hi=seat_edges(profile,z)
                y=lerp(lo,hi,u)
                a=sg*(pi*.5+asin(y/r))
                return V(xyz(a,s,off))
            zz=[profile[0][0]]
            for (a,*_),(b,*_) in zip(profile,profile[1:]):
                n=max(1,ceil((b-a)/(.21 if g.WEB else .085)))
                zz.extend(lerp(a,b,i/n) for i in range(1,n+1))
            # The underlay extends slightly beyond the joint. Its two edge
            # lines have different widths on the windward and leeward sides.
            for side in range(2):
                edge=side
                for u,r,finish in ((.014,.0104,'felt'),(.038,.0052,'graph')):
                    t=edge+u*(1-2*side)
                    rim.bent([map_edge(z,t,.041 if side==0 else .024) for z in zz],
                             r,finish,count(10,6))
            for a,b in zip(zz,zz[1:]):
                nx=8 if not g.WEB else 4
                for i in range(nx):
                    x=i/nx;y=(i+1)/nx
                    pts=[map_edge(z,u,.021 if u>.5 else .034) for u,z in ((x,a),(y,a),(y,b),(x,b))]
                    cover='graph' if a>=profile[1][0] or (profile==FORE_SEAT and b<37.66) else 'fps'
                    bed.patch(pts if sg>0 else pts[::-1],'mat' if x<.5 else cover,True)
            # End welt protects the exposed strip above the fairing tip.
            end=zz[-1]
            for dz,r in ((.018,.010),(.055,.007)):
                rim.bent([map_edge(end-dz,t/16,.037) for t in range(17)],r,'graph',count(10,6))
            if not g.WEB:
                start=zz[0]+.086;end=profile[1][0]-.04
                n=ceil((end-start)/.117)
                for j in range(n):
                    z=lerp(start,end,(j+.5)/n)
                    q=map_edge(z,.959,.022)
                    if abs(q.z-37.53)<.09:continue
                    normal=(map_edge(z,.959,.042)-q).normalized()
                    hardware.bolt(q,normal,.012)
                    a,b=[map_edge(z+x,.026,.039) for x in (-.018,.018)]
                    hardware.rod(a,b,.0054,'felt',6)
    bed.finish('S14   Recessed fairing seats',c,p)
    rim.finish('S15   Paired expansion seals',c,p)
    hardware.finish('S16   Lapped seams & edge pins',c,p)

def thermal(c,p):
    seat_lining(c,p)
    rng=random.Random(5413)
    pitch=TAU*4.56/118
    step=pitch*sqrt(3)/2
    last=LIMIT-.41
    pts=[i*step+.039 for i in range(math.floor((last-.039)/step)+1)]
    last=pts[-1]+.5*step
    rr=[surf(s,.062)[0] for s in pts]
    ns=[max(6,round(TAU*r/pitch)) for r in rr]
    counttotal=0
    held=0
    plate=Mesh();back=Mesh();marks=Mesh('whitecer');strips=Mesh('felt')
    for j,s in enumerate(pts):
        r,z,phi=surf(s,.062)
        n=ns[j]
        da=TAU/n
        k=sin(phi)
        alpha=shield_limit(z)
        for i in range(n):
            a=(i+.5*(j%2))*da
            if a>pi:a-=TAU
            if abs(a)>alpha:continue
            if s<START-step:
                P=pitch*.5
                poly=[(0,-step*2/3),(P,-step/3),(P,step/3),(0,step*2/3),(-P,step/3),(-P,-step/3)]
                if j==0:poly=clip(poly,0,-1,s-.018)
                def mapping(x,y,d):return xyz(a+x/r,s+y,d)
            else:
                # Project the neighbouring rings into a development of the local cone.
                # Small five- and seven-sided transition pieces absorb the lost columns.
                limit=da*r*.5
                poly=flat_rect(-pitch,pitch,-.29,.29)
                coneR=r/k if k>.000001 else 1.e8
                for jj in range(max(0,j-1),min(j+2,len(pts))):
                    ds=pts[jj]-s
                    ne=ns[jj];de=TAU/ne;offset=(jj%2)*.5
                    h=round(a/de-offset)
                    for ii in range(h-2,h+3):
                        ang=(ii+offset)*de-a
                        if abs(ang)<.00001 and j==jj:continue
                        if abs(ang)*r>.58:continue
                        if k>.000001:
                            xx=(coneR-ds)*sin(ang*k)
                            yy=ds+(coneR-ds)*(1-cos(ang*k))
                        else:xx,yy=ang*r,ds
                        poly=clip(poly,xx,yy,(xx*xx+yy*yy)/2)
                if j==len(pts)-1:poly=clip(poly,0,1,last-s)
                def mapping(x,y,d):
                    if k<.000001:return xyz(a+x/r,s+y,d)
                    return xyz(a+atan2(x,coneR-y)/k,s+coneR-hypot(x,coneR-y),d)
            if abs(abs(a)-pi*.5)<.296 and (z<14.1 or 37.05<z<45.4):
                poly=trim_seat(poly,mapping,AFT_SEAT if z<17 else FORE_SEAT)
            mat=tile_id(rng)
            h=.0618+rng.uniform(-.001,.0012)
            # Keep the underlay and the seam strips on the same de-duplicated
            # boundary as the ceramic, including at the nose lattice seam.
            poly=clean2(poly,.0011)
            ok=put_tile(plate,poly,mapping,mat,h,.0122,
                        .0047,.0035,'felt' if abs(a)>1.33 else 'mat')
            if ok:
                back.patch([mapping(x,y,.0118) for x,y in clean2(poly)],'mat' if abs(a)<1.34 else 'felt')
                if j==61 and i in (18,n-18):inspection(marks,a,z)
                if not g.WEB:
                    if ((12.01<z<13.54 and abs(abs(a)-1.28)<.063) or (43.83<z<45.53 and abs(abs(a)-1.24)<.068)):
                        centre=V(mapping(0,0,h))
                        witness(marks,centre,tangent(a),(V(mapping(0,.01,h))-centre).normalized(),(j+10)*451+i)
                    band=any(lo<z<hi for lo,hi in [(7.75,9.27),(16.26,16.69),(23.55,24.),(25.40,26.18),(27.19,27.61),(36.32,36.79)])
                    if band or (s>LIMIT-1.95):
                        cx=sum(x for x,y in poly)/len(poly);cy=sum(y for x,y in poly)/len(poly)
                        l1=strips.loop([mapping(x,y,.0559) for x,y in poly])
                        l2=strips.loop([mapping(lerp(x,cx,.078),lerp(y,cy,.078),.0567) for x,y in poly])
                        strips.bridge(l1,l2,'felt' if abs(a)>.94 else 'whitecer')
                counttotal+=1
                held+=1
        if (j+1)%19==0 or j==len(pts)-1 or j==173:
            section='Nose' if z>36.55 else 'Body'
            meter='%05.2f'%z
            plate.finish('TPS  /  '+section+'  ·  '+meter+' m  ·  '+str(held)+' tiles',c,p,props={'tile_count':held,'zone':section})
            back.finish('Insulation  /  '+section+'  ·  '+meter+' m',c,p)
            plate=Mesh();back=Mesh();held=0
    marks.finish('S12   Marks & witness targets • illustrative',c,p)
    strips.finish('S13   Felt seam fillers at tank welds',c,p)
    # The tip is a separate ceramic cap. Its apex is the 121 m datum.
    cap=Mesh('nose')
    arc=[surf(lerp(last-.016,LIMIT-.004,i/14),.064)[:2] for i in range(15)]
    arc.append((.002,50.0))
    cap.lathe(arc,'nose',84,caps=True)
    cap.finish('TPS  /  Nose cap',c,p,props={'tile_count':1,'zone':'Nose'})
    mark('Conformal body & ogive TPS: '+str(counttotal+1)+' separate pieces')
    return counttotal+1
