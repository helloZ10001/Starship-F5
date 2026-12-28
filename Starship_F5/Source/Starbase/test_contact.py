"""Audit on the actual evaluated geometry of two saved scenes."""
from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *


import argparse
from mathutils.bvhtree import BVHTree
from collections import defaultdict

EPS=.000045

def pose(m):
    a=np.asarray(m,dtype=np.float32)
    return a[:3,:3].copy(),a[:3,3].copy()

def xform(x,m):
    return x@m[0].T+m[1]

def overlaps(amin,amax,bmin,bmax,gap=0.):
    return bool(np.all((amin<=bmax+gap)&(amax+gap>=bmin)))

class Shape:
    def __init__(self,o,dep):
        self.ob=o;self.name=o.name
        obj=o.evaluated_get(dep)
        self.m=pose(obj.matrix_world)
        xyz=xform(np.asarray(obj.bound_box,dtype=np.float32),self.m)
        self.lo=xyz.min(axis=0);self.hi=xyz.max(axis=0)
        self.local=None;self.tris=None
        self.transform=None
        self.verts=None
        self.key=None
    def move(self,dep):
        obj=self.ob.evaluated_get(dep)
        m=pose(obj.matrix_world)
        if np.array_equal(m[0],self.m[0]) and np.array_equal(m[1],self.m[1]):return
        self.m=m
        xyz=xform(np.asarray(obj.bound_box,dtype=np.float32),self.m)
        self.lo=xyz.min(axis=0);self.hi=xyz.max(axis=0)
        self.verts=None
    def world(self,dep):
        if self.local is None:
            mesh=self.ob.evaluated_get(dep).data
            x=np.empty((len(mesh.vertices),3),dtype='f')
            mesh.vertices.foreach_get('co',x.ravel())
            t=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices',t.ravel())
            self.local=x;self.tris=t
        if self.verts is None:self.verts=xform(self.local,self.m)
        return self.verts
    def crop(self,lo,hi,dep):
        xyz=self.world(dep)
        # For each vertex encode the six planes of the other bounding box.
        # Bitwise AND provides a cheap conservative triangle filter.
        code=np.zeros(len(xyz),dtype=np.uint8)
        for i in range(3):
            code[xyz[:,i]<lo[i]-EPS]|=1<<(2*i)
            code[xyz[:,i]>hi[i]+EPS]|=2<<(2*i)
        a,b,c=self.tris.T
        keep=(code[a]&code[b]&code[c])==0
        if not keep.any():return
        t=self.tris[keep]
        keys,ids=np.unique(t.ravel(),return_inverse=True)
        tmp=xyz[keys];parts=ids.reshape(-1,3)
        return BVHTree.FromPolygons(tmp.tolist(),parts.tolist(),all_triangles=True),tmp,parts

def pair(a,b,d):
    low=np.maximum(a.lo,b.lo)
    high=np.minimum(a.hi,b.hi)
    if np.any(low-high>EPS):return
    q1=a.crop(low,high,d)
    if not q1:return
    q2=b.crop(low,high,d)
    if not q2:return
    hits=q1[0].overlap(q2[0])
    if not hits:return
    k,j=hits[0]
    corner1=q1[1][q1[2][k]];corner2=q2[1][q2[2][j]]
    x=np.maximum(corner1.min(0),corner2.min(0))
    y=np.minimum(corner1.max(0),corner2.max(0))
    return len(hits),((x+y)*.5).round(4).tolist()

def test(sc,returning,quick,strict,every=False):
    bpy.context.window.scene=sc
    order=[1,26,51,70,99,105,123,132,159,226] if returning else [1,36,46,62,75,89,104,117]
    if every:order=range(1,241)
    elif quick:order=[1,105,132] if returning else [1,46,103]
    sc.frame_set(order[0]);dep=bpy.context.evaluated_depsgraph_get()
    obj={o:Shape(o,dep) for o in sc.objects if o.type=='MESH' and not o.hide_render}
    vehicle=[obj[o] for o in next(q for q in sc.collection.children if q.name.startswith('01   /')).all_objects if o in obj]
    equipment=[x for x in obj.values() if x not in vehicle and x.name[:1] in 'MAUC' and x.name[1:3].isdigit()]
    fixed=[x for x in equipment if x.name.startswith('M')]
    moving=[x for x in equipment if not x.name.startswith('M')]
    print(sc.name, len(vehicle),'rocket meshes,',len(equipment),'interface meshes',flush=True)
    # Each edge event appears once per pair. Broad phase retains known coplanar contacts.
    found={};exceptions=set()
    def f1(objects,pattern):return next(i for i in objects if i.name.startswith(pattern))
    for fr in order:
        sc.frame_set(fr);dep=bpy.context.evaluated_depsgraph_get()
        for ob in obj.values():ob.move(dep)
        which=moving if returning or fr!=1 else equipment
        if returning:
            b=f1(vehicle,'R • B21')
            x=b.world(dep)
            rail=[i for i in moving if i.name.startswith('A06')]
            assert len(rail)==2
            for s in (-1,1):
                semiaxis=x[:,0]*s
                z=x[(semiaxis>4.73)&(semiaxis<5.038)&(np.abs(x[:,1])<.29)&(x[:,2]>91.)]
                z=z[z[:,2]>b.hi[2]-1.]
                t=next(t for t in rail if t.hi[0]*s>0).world(dep)
                gap=float(z[:,2].min()-t[:,2].max())
                if s==1 and (not every or fr in (1,32,105,132,144,159,226,240)):print('  Rail gap',fr,'%.6f m'%gap,flush=True)
                if strict:assert abs(gap)<EPS if fr>=132 else gap>0.
        elif fr==1:
            ring=f1(vehicle,'B42').world(dep)
            for av,bb,n,d0,z0 in [('S25','U09',P(sin(.065),cos(.065),0),4.92,UPPER),('B33','U12',Y,5.24,LOWER)]:
                ship=f1(vehicle,av).world(dep)
                ends=f1(moving,bb).world(dep)
                ship_r=ship@np.array(n,'f');ends_r=ends@np.array(n,'f')
                if av=='B33':ship_r=ship_r[(np.abs(ship[:,0])>.213)&(np.abs(ship[:,0])<.517)]
                gap=float(ends_r.min()-ship_r.max())
                print('  '+av+' interface gap',round(gap,6),'m',flush=True)
                if strict:assert abs(gap)<EPS
            seats=[i for i in fixed if i.name.startswith('M12')]
            assert len(seats)==20
            print('  Table gap',fr, round(float(ring[:,2].min()-seats[0].world(dep)[:,2].max()),6),flush=True)
            for p in seats:
                x=p.world(dep);low=ring[:,2].min()
                if strict:assert abs(float(low-x[:,2].max()))<EPS
        for e in which:
            if min(abs(e.lo[0]),abs(e.hi[0]))>9.7 and np.sign(e.lo[0])==np.sign(e.hi[0]):continue
            if e.lo[1]>9.:continue
            for v in vehicle:
                if not overlaps(e.lo,e.hi,v.lo,v.hi,EPS):continue
                cp=pair(e,v,dep)
                if not cp:continue
                key=(e.name,v.name)
                allowed=(e.name.startswith('M12') and v.name.startswith('B42')) or (
                    returning and fr>=132 and e.name.startswith('A06') and v.name.startswith('R • B21')) or (
                    ((fr<=15 or fr>=226) and e.name.startswith('U09') and v.name.startswith('S25')) or (
                     (fr<=29 or fr>=212) and e.name.startswith('U12') and v.name.startswith('B33')))
                if not allowed:exceptions.add(key)
                if key not in found:
                    if not allowed or e.name[:3]!='M12':
                        print('  ','seat' if allowed else 'OVERLAP',fr,*key,cp[0],np.round(cp[1],3),flush=True)
                    found[key]=[fr,fr]
                else:found[key][1]=fr
        if not every or fr==1 or fr%20==0:mark('Audit frame %03d   /   %d distinct pairs of coincident surfaces'%(fr,len(found)))
    assert len(vehicle)>300 and len(equipment)>100
    if strict:assert not exceptions,exceptions
    print('Non-contact intersections: ',len(exceptions),flush=True)
    return exceptions

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--quick',action='store_true')
    p.add_argument('--strict',action='store_true');p.add_argument('--every',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    scenes=sorted([sc for sc in bpy.data.scenes if sc.name[:2] in ('12','13')],key=lambda sc:sc.name)
    assert len(scenes)==2
    results=[test(sc,i==1,a.quick,a.strict,a.every) for i,sc in enumerate(scenes)]
    mark('Done   /   %d non-contact pairs'%sum(len(j) for j in results))
