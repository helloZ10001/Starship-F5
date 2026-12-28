"""Mesh construction for the Flight 5 display model. Distances in metres, Z up.
Azimuth zero is the centre of the black windward side. Local axes at azimuth a
are outward, tangential, vertical. Parts are batched by assembly, not fused.
"""
from math import pi, sin, cos, sqrt, atan2, radians, ceil, hypot, asin, acos, tan
from mathutils import Vector, Matrix, Euler
import bpy, math, random, time
from functools import lru_cache

V = Vector
O = V((0,0,0))
X,Y,Z = (V(e) for e in ((1,0,0),(0,1,0),(0,0,1)))
XYZ=(X,Y,Z)
TAU=2*pi
D=pi/180
WEB=False
TEST=False
M={}
t0=time.time()
def mark(s):
    print('   %6.1fs    %s' % (time.time()-t0,s),flush=True)

def count(hi,lo=None):
    return (lo or max(6,round(hi*.5))) if WEB else hi

def clamp(t,low=0,high=1):
    return max(low,min(high,t))
def lerp(a,b,x):return a+(b-a)*x
def curve(data,h):
    for (a,x),(b,y) in zip(data,data[1:]):
        if h<=b:return lerp(x,y,clamp((h-a)/(b-a)))
    return data[-1][1]

def radial(a): return V((sin(a),-cos(a),0))
def tangent(a): return V((cos(a),sin(a),0))
def C(a,r,z=0):return V((r*sin(a),-r*cos(a),z))
def basis(a):return radial(a),tangent(a),Z
def turn(ax,ang):
    R=Matrix.Rotation(ang,3,ax)
    return tuple(R@v for v in XYZ)
@lru_cache(None)
def circle(n):
    return [(cos(i*TAU/n),sin(i*TAU/n)) for i in range(n)]

def collection(name, parent=None, color=0):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    if color:c.color_tag='COLOR_%02d'%color
    return c
def object_at(name, data, c, parent=None, loc=O, rot=None):
    ob=bpy.data.objects.new(name,data)
    c.objects.link(ob)
    if parent:ob.parent=parent
    ob.location=loc
    if rot is not None:ob.rotation_euler=rot
    return ob
def anchor(name,c,parent=None,loc=O,rot=None,size=.35):
    ob=object_at(name,None,c,parent,loc,rot)
    ob.empty_display_type='PLAIN_AXES'
    ob.empty_display_size=size
    return ob
def instance(obj,name,c,parent,loc=O,rot=None):
    new=obj.copy();new.name=name
    c.objects.link(new);new.parent=parent
    new.location=loc
    if rot is not None:new.rotation_euler=rot
    return new
def flat_rect(x0,x1,y0,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def round_rect(cx,cy,w,h,r,steps=3):
    r=min(r,w*.499,h*.499)
    result=[]
    for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(steps+1):
            a=(i+j/steps)*pi*.5
            result.append((cx+x*(w*.5-r)+r*cos(a),cy+y*(h*.5-r)+r*sin(a)))
    return result

def clean2(poly,eps=.00001):
    p=[]
    for x,y in poly:
        if not p or hypot(x-p[-1][0],y-p[-1][1])>eps:p.append((x,y))
    if len(p)>1 and hypot(p[-1][0]-p[0][0],p[-1][1]-p[0][1])<eps:p.pop()
    return p
def area2(poly):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))*.5
def clip(poly,A,B,C0):
    """Intersect 2-D polygon with A x + B y <= C0."""
    if not poly:return []
    out=[]
    x,y=poly[-1];d=x*A+y*B-C0
    for u,v in poly:
        f=u*A+v*B-C0
        if (d>0)!=(f>0):
            t=d/(d-f)
            out.append((lerp(x,u,t),lerp(y,v,t)))
        if f<=0:out.append((u,v))
        x,y,d=u,v,f
    return out
def clip_poly(poly,limit):
    if area2(limit)<0:limit=limit[::-1]
    for (x,y),(u,v) in zip(limit,limit[1:]+limit[:1]):
        poly=clip(poly,v-y,x-u,x*v-y*u)
        if not poly:break
    return clean2(poly)
def inset(poly,d):
    limit=poly
    if area2(limit)<0:limit=limit[::-1]
    for (x,y),(u,v) in zip(limit,limit[1:]+limit[:1]):
        poly=clip(poly,v-y,x-u,x*v-y*u-d*hypot(u-x,v-y))
    return clean2(poly)

class Mesh:
    """Small mesh builder. Closed loops are CCW as seen from the upper cap."""
    def __init__(self,mat='steel'):
        self.v=[];self.f=[];self.ids=[];self.sm=[]
        self.default=mat
        self.palette={}
    def face(self,inds,mat=None,s=False):
        self.f.append(tuple(inds))
        self.ids.append(self.palette.setdefault(mat or self.default,len(self.palette)))
        self.sm.append(bool(s))
    def loop(self,pts):
        i=len(self.v)
        self.v.extend(pts)
        return list(range(i,len(self.v)))
    def patch(self,pts,mat=None,s=False):
        self.face(self.loop(pts),mat,s)
    def bridge(self,a,b,mat=None,s=False,closed=True):
        n=len(a)
        for i in range(n if closed else n-1):
            j=(i+1)%n
            self.face((a[i],a[j],b[j],b[i]),mat,s)
    def loft(self,loops,mat=None,s=False,caps=True,closed=True,wrap=False,bandmats=None,capmat=None):
        first=prev=self.loop(loops[0])
        for k,line in enumerate(loops[1:]):
            nxt=self.loop(line)
            self.bridge(prev,nxt,bandmats[k] if bandmats else mat,s,closed)
            prev=nxt
        if wrap:self.bridge(prev,first,mat,s,closed)
        elif caps:
            self.face(first[::-1],capmat or mat)
            self.face(prev,capmat or mat)
        return first,prev
    def extrude(self,pts,vec,mat=None,s=False,capmat=None):
        pts=[V(p) for p in pts]
        vec=V(vec)
        if sum((p.cross(q) for p,q in zip(pts,pts[1:]+pts[:1])),V((0,0,0))).dot(vec)<0:
            pts.reverse()
        self.loft([pts,[p+vec for p in pts]],mat,s,capmat=capmat)
    def poly(self,poly,base,u,v,d,mat=None,s=False,capmat=None):
        self.extrude([V(base)+u*a+v*b for a,b in poly],V(d),mat,s,capmat)
    def box(self,p,size,mat=None,axes=XYZ):
        a,b,c=[u*(x*.5) for u,x in zip(axes,size)]
        p=V(p)
        if a.cross(b).dot(c)<0:c=-c
        pts=[p-a-b,p+a-b,p+a+b,p-a+b]
        self.loft([[q-c for q in pts],[q+c for q in pts]],mat)
    def rbox(self,a,r,z,size,mat=None,t=0):
        self.box(C(a,r,z)+tangent(a)*t,size,mat,basis(a))
    def rod(self,p,q,r,mat=None,n=16,r2=None,caps=True,s=True,capmat=None):
        p,q=V(p),V(q)
        z=q-p
        if z.length_squared<1e-16:return
        z.normalize()
        x=z.orthogonal().normalized();y=z.cross(x)
        pts=[x*a+y*b for a,b in circle(n)]
        self.loft([[p+u*r for u in pts],[q+u*(r2 if r2 is not None else r) for u in pts]],mat,s,caps,capmat=capmat)
    def cyl(self,r,z0,z1,mat=None,n=64,center=(0,0),r2=None,caps=True):
        x,y=center
        self.rod((x,y,z0),(x,y,z1),r,mat,n,r2,caps)
    def lathe(self,profile,mat=None,n=96,base=O,axes=XYZ,wrap=False,caps=True,s=True,bandmats=None,capmat=None,phase=0):
        base=V(base); u,v,w=axes
        uv=[u*a+v*b for a,b in circle(n)] if not phase else [u*cos(phase+i*TAU/n)+v*sin(phase+i*TAU/n) for i in range(n)]
        self.loft([[base+t*r+w*z for t in uv] for r,z in profile],mat,s,caps,wrap=wrap,bandmats=bandmats,capmat=capmat)
    def ring(self,ri,ro,z0,z1,mat=None,n=96,base=O,axes=XYZ,bevel=0):
        b=min(bevel,(z1-z0)*.4,(ro-ri)*.4)
        if b>.000001:
            profile=[(ro-b,z0),(ro,z0+b),(ro,z1-b),(ro-b,z1),(ri+b,z1),(ri,z1-b),(ri,z0+b),(ri+b,z0)]
            self.lathe(profile,mat,n,base,axes,True)
            return
        u,v,w=axes
        base=V(base)
        uv=[u*a+v*b for a,b in circle(n)]
        loops=[self.loop([base+t*r+w*z for t in uv]) for r,z in ((ro,z0),(ro,z1),(ri,z1),(ri,z0))]
        for i in range(4):self.bridge(loops[i],loops[(i+1)%4],mat,i%2==0)
    def torus(self,R,r,z,mat=None,n=72,m=8,base=O,axes=XYZ):
        self.lathe([(R+r*a,z+r*b) for a,b in circle(m)],mat,n,base,axes,True)
    def donut(self,p,axis,R,r,mat=None,n=32,m=8):
        w=V(axis).normalized();u=w.orthogonal().normalized()
        self.torus(R,r,0,mat,n,m,p,(u,w.cross(u),w))
    def arc(self,a0,a1,ri,ro,z0,z1,mat=None,n=12):
        """Curved plate concentric with Z."""
        ls=[]
        for j in range(n+1):
            a=lerp(a0,a1,j/n)
            ls.append([C(a,r,z) for r,z in ((ro,z0),(ri,z0),(ri,z1),(ro,z1))])
        loops=[self.loop(l) for l in ls]
        for x,y in zip(loops,loops[1:]):
            for i in range(4):
                j=(i+1)%4
                self.face((x[i],x[j],y[j],y[i]),mat,i%2==1)
        self.face(loops[0][::-1],mat);self.face(loops[-1],mat)
    def sleeve(self,a,r,z,w,h,thick,mat=None,k=12):
        self.arc(a-w/(2*r),a+w/(2*r),r,r+thick,z-h/2,z+h/2,mat,k)
    def bent(self,path,r,mat=None,n=10,bend=0,steps=4,caps=True):
        pts=[V(p) for p in path]
        if bend:
            rounded=[pts[0]]
            for a,b,c in zip(pts,pts[1:],pts[2:]):
                u,v=a-b,c-b
                d=min(bend,u.length*.47,v.length*.47)
                q,t=b+u.normalized()*d,b+v.normalized()*d
                for i in range(steps+1):
                    f=i/steps
                    rounded.append(q*(1-f)**2+b*(2*f*(1-f))+t*f**2)
            pts=rounded+[pts[-1]]
        ls=[];x=None
        for i,p in enumerate(pts):
            z=((p-pts[i-1]).normalized() if i else O)+((pts[i+1]-p).normalized() if i<len(pts)-1 else O)
            z.normalize()
            if x is None:x=z.orthogonal().normalized()
            else:x=(x-z*x.dot(z)).normalized()
            y=z.cross(x)
            ls.append([p+(x*a+y*b)*r for a,b in circle(n)])
        self.loft(ls,mat,True,caps)
    def beam(self,p,q,w,h,up=Z,mat=None):
        p,q=V(p),V(q); u=(q-p).normalized()
        v=V(up).cross(u).normalized()
        if v.length<.1:v=u.orthogonal().normalized()
        self.box((p+q)/2,((q-p).length,w,h),mat,(u,v,u.cross(v)))
    def flange(self,p,axis,r,w,mat=None,n=32,bcount=0,steel='bolt'):
        p=V(p);v=V(axis).normalized();u=v.orthogonal().normalized();t=v.cross(u)
        self.rod(p-v*w,p,r,mat,n)
        if bcount and not WEB:
            for a,b in circle(bcount):
                c=p+(u*a+t*b)*r*.81
                self.rod(c,c+v*min(.014,r*.08),min(.022,r*.1),steel,6,s=False)
    def bolt(self,p,normal,r=.012,mat='bolt'):
        d=V(normal).normalized()
        p=V(p)
        self.rod(p,p+d*.38*r,r*1.26,'washer',8,s=False)
        self.rod(p+d*.36*r,p+d*1.1*r,r,mat,6,s=False)
    def finish(self,name,c,parent=None,loc=O,rot=None,bevel=0,segments=2,origin=O,props=None):
        if not self.f:return None
        data=bpy.data.meshes.new(name)
        verts=self.v if not origin.length else [V(x)-origin for x in self.v]
        data.from_pydata(verts,[],self.f)
        for key in self.palette:data.materials.append(M[key])
        if len(self.palette)>1:data.polygons.foreach_set("material_index",self.ids)
        data.polygons.foreach_set("use_smooth",self.sm)
        data.update()
        ob=object_at(name,data,c,parent,loc,rot)
        if props:
            for k,v in props.items():ob[k]=v
        if bevel>0 and not WEB:
            b=ob.modifiers.new("Edge finish","BEVEL")
            b.width=bevel;b.segments=segments;b.limit_method='ANGLE';b.angle_limit=.58
            b.harden_normals=True;b.use_clamp_overlap=True
            b.show_expanded=False
            w=ob.modifiers.new("Face weighted normals","WEIGHTED_NORMAL")
            w.keep_sharp=True;w.show_expanded=False
        return ob

