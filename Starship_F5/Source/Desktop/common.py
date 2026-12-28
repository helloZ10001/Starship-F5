"""Primitives for the 1:200 solid display model. All distances in mm.
The local +Z axis points toward the nose. The dark windward side faces -Y.
An angle of 0 is -Y, 90 is +X. Print-bed placement is a separate operation.
"""
import numpy as np
from math import sin,cos,pi,radians,sqrt,asin,ceil,hypot
import manifold3d as mf
import sys,time
from pathlib import Path
M=mf.Manifold
C=mf.CrossSection
ADD=mf.OpType.Add
SUB=mf.OpType.Subtract
INT=mf.OpType.Intersect
TOP=Path(__file__).resolve().parents[2]
SCALE=5.
R=22.5
D=pi/180
t0=time.monotonic()
B_SPLIT=(8.61+14*1.83)*5
B_HEIGHT=345.
S_SPLIT=(13*1.83)*5
S_BASE=355.
FIN_ANGLES=(60,120,240,300)
PIVOT=67.742*5
PIN_GAP=.25
TAB_GAP=.22

def say(*args):
    print('%8.2fs'%(time.monotonic()-t0),*args,flush=True)

def report(m,label='mesh'):
    e=m.status()
    if e!=mf.Error.NoError:raise ValueError((label,e))
    assert not m.is_empty(),label
    bb=np.array(m.bounding_box())
    say(label,'tri',m.num_tri(),'V %.2f'%m.volume(),'bounds',np.round(bb,3).tolist())
    return m

def united(*items):
    a=[]
    for o in items:
        if o is None:continue
        if isinstance(o,M):a.append(o)
        else:a.extend(x for x in o if x is not None)
    if not a:return M()
    if len(a)==1:return a[0]
    return M.batch_boolean(a,ADD)

def cut(m,*items):
    b=[]
    for o in items:
        if o is None:continue
        if isinstance(o,M):b.append(o)
        else:b.extend(x for x in o if x is not None)
    if not b:return m
    return M.batch_boolean([m]+b,SUB)

def poly(points):
    v=np.array(points,dtype=np.float64)
    if np.sum(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1))<0:v=v[::-1]
    return C(np.ascontiguousarray(v))

def box(center,size):
    return M.cube(tuple(size),True).translate(tuple(center))

def cyl(r,a,b,n=64,x=0,y=0,r2=None):
    assert b>a
    return M.cylinder(b-a,r,r2 if r2 is not None else r,n).translate((x,y,a))

def lathe(profile,n=192):
    return M.revolve(poly(profile),n)

def shell(profile,n=192):
    return lathe([(0,profile[0][1])]+profile+[(0,profile[-1][1])],n)

def ring(r0,r1,z0,z1,n=192,ch=0):
    if not ch:v=[(r0,z0),(r1,z0),(r1,z1),(r0,z1)]
    else:v=[(r0,z0),(r1-ch,z0),(r1,z0+ch),(r1,z1-ch),(r1-ch,z1),(r0,z1)]
    return lathe(v,n)

def at(part,angle):
    return part.rotate((0,0,angle))

def polar(a,r):
    return (sin(a*D)*r,-cos(a*D)*r)

def pad(a,r,z,wide,deep,height):
    return at(box((0,-r,z),(wide,deep,height)),a)

def hole(a,r,z,d1,d2,rad,n=24):
    return at(cyl(rad,d1,d2,n).rotate((90,0,0)).translate((0,-r,z)),a)

def axial(sect,u,v):
    return sect.extrude(v-u).translate((0,0,u))

def xz(profile,y0,y1):
    return poly(profile).extrude(y1-y0).rotate((90,0,0)).translate((0,y1,0))

def rounded(w,h,r,n=20):
    assert 0<r<.501*min(w,h)
    r=min(r,min(w,h)*.499)
    return C.square((w-2*r,h-2*r),True).offset(r,mf.JoinType.Round,2.,n)

def face(a,z,w,h,r,d0,d1,n=20,offset=0):
    loc=rounded(w,h,r,n).extrude(d1-d0).rotate((90,0,0))
    return at(loc.translate((offset,-d0,z)),a)

def rotbox(a,r,z,w,h,radius,depth):
    return face(a,z,w,h,radius,r-depth/2,r+depth/2)

def rib(a,stations):
    # Each station specifies Z, inner radius, outer radius, tangential width.
    def rect(z,r,s,w):
        return [(x,-y,z) for x in (-w/2,w/2) for y in (r,s)]
    return at(united(M.hull_points(np.array(rect(*p)+rect(*q),float)) for p,q in zip(stations,stations[1:])),a)

def beam(p,q,w,h):
    p,q=np.array(p),np.array(q)
    direction=q-p
    flat=direction.copy();flat[2]=0
    flat=flat/np.linalg.norm(flat)
    side=np.array([-flat[1],flat[0],0])
    pts=np.array([v+side*i*w/2+np.array([0,0,j*h/2]) for v in (p,q) for i in (-1,1) for j in (-1,1)])
    return M.hull_points(pts)

def assert_solid(m,name):
    report(m,name)
    p=m.decompose()
    if len(p)!=1:
        say('Disconnected',name,len(p),'volumes',[(round(k.volume(),5),np.round(k.bounding_box(),2).tolist()) for k in sorted(p,key=lambda k:abs(k.volume()),reverse=True)[:6]])
        raise ValueError('Expected one shell: '+name)
    assert m.volume()>0 and m.num_tri()>=4
    return m

def finish(m,*planes,tolerance=.002):
    """Return simplified surfaces with mating datums exactly planar."""
    m=m.simplify(tolerance)
    if not planes:return m
    def reface(points):
        v=np.array(points,copy=True)
        for z in planes:v[np.abs(v[:,2]-z)<.006,2]=z
        return v
    return m.warp_batch(reface).remove_degenerates()
