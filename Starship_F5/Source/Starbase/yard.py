"""Common drawing tools for the Starbase Pad A study.
All measurements are visual proportions in metres. Static and moving assemblies
share the same origin beneath the rocket. +Y points towards the lattice tower.
"""
from pathlib import Path
import geometry as g
from geometry import *
from finishes import tone
import numpy as np
TOP=Path(__file__).resolve().parents[2]
# Coordinates of the miniature set in the same 1:1 metre convention as scene 05.
DECK=19.90                 # support surface below B12's silver skirt band
GROUND=DECK-1.171          # lower nozzle plane in the assembled view
TG=32.65                   # tower axis
TOWER=Y*TG
PITCH=5.102
POST=11.62
EDGE=POST*.5
DIAG=POST/sqrt(2)
Z0=10.10
HEAD=Z0+24*PITCH
ROOF=HEAD+4.55
MAST=146.3
CONTACT=67.039             # Z of two small wear faces, read from the master
XEYE=4.883
HY=21.66
HX=2.52
PARK=125.82
LAND=121.32
UPPER=GROUND+72.195
LOWER=GROUND+6.140
DARK='graphite'
FAST=False

def P(x=0,y=0,z=0):return V((x,y,z))
def project_xy(v):return P(v[0],v[1],0)
def unit(v):
    v=V(v);assert v.length>1e-6
    return v.normalized()
def lerps(a,b,n,include=True):
    return [lerp(a,b,i/n) for i in range(n+(1 if include else 0))]
def axis(v):
    axis=unit(v);u=axis.orthogonal().normalized()
    return (u,axis.cross(u),axis)
def segment(m,a,b,width,depth,mat='rail',up=Z):
    m.beam(a,b,width,depth,up,mat)
def rolled(m,a,b,w,h,up=Z,ma='web',edge=None,ratio=.085):
    """Built-up girder. Height lies in the plane of the span and up vector."""
    a,b=V(a),V(b)
    u=unit(b-a);v=V(up).cross(u)
    if v.length<.01:v=u.orthogonal()
    v.normalize();k=u.cross(v)
    ax=(u,v,k);p=(a+b)*.5;L=(b-a).length
    if g.WEB and w<.38:m.box(p,(L,w,h),ma,ax);return
    t=min(w,h)*ratio
    m.box(p,(L,t*1.08,h-t*1.96),ma,ax)
    for s in (-1,1):m.box(p+k*s*(h*.5-t*.5),(L,w,t),edge or ma,ax)
def boxrail(m,a,b,w,h,up=Z,ma='rail',edge='weld'):
    a,b=V(a),V(b);u=unit(b-a);v=V(up).cross(u)
    if v.length<.01:v=u.orthogonal()
    v.normalize();k=u.cross(v)
    ax=(u,v,k);p=(a+b)*.5;L=(b-a).length
    m.box(p,(L,w,h),ma,ax)
    if not g.WEB:
        for s in (-1,1):
            for t in (-1,1):
                m.box(p+v*(s*w*.482)+k*(t*h*.492),(L-.018,.051,.041),edge,ax)
def sleeve(m,p,q,r,d=.05,t=.06,ma='rail',n=14):
    k=unit(V(q)-V(p));mid=(V(p)+V(q))*.5
    m.rod(mid-k*t*.5,mid+k*t*.5,r+d,ma,n)
def pipe(m,points,r,ma='pipe',elbow=None):
    m.bent([V(p) for p in points],r,ma,8 if g.WEB else 12,elbow if elbow is not None else r*2,2 if g.WEB else 4)
def coupling(m,p,normal,r,mat='pipe',bolts=10):
    p=V(p);d=unit(normal)
    m.rod(p-d*r*.82,p+d*r*.82,r*1.05,mat,count(18))
    m.rod(p-d*r*.08,p+d*r*.08,r*1.28,'graphite',count(24))
    for s in (-1,1):m.flange(p+d*(.3*r*s),d*s,1.47*r,r*.23,'titan',count(24),bolts)
def tread(m,center,size,ax=XYZ,ma='steel',cross=False):
    p=V(center);w,l,t=size;x,y,z=ax
    if g.WEB or max(w,l)>30:
        m.box(p,(w,l,t),ma,ax);return
    for j in (-1,1):
        m.box(p+y*j*(l/2-.023),(w,.046,t),ma,ax)
        m.box(p+x*j*(w/2-.023),(.046,l-.082,t),ma,ax)
    if cross:w,l,x,y=l,w,y,x
    n=max(2,int(w/.095))
    for a in range(1,n):m.box(p+x*((a/n-.5)*w),(.023,l-.09,t*.76),ma,(x,y,z))
    for b in lerps(-l*.44,l*.44,max(1,int(l/.61))):m.box(p+y*b-z*t*.33,(w-.08,.027,t*.31),'rail',(x,y,z))
def guard(m,a,b,h=1.08,step=1.46,mat='rail',paint='rail',kick=True):
    """Twin rails and kick plate along a straight platform or flight of stairs."""
    a,b=V(a),V(b)
    n=max(1,ceil((b-a).length/step))
    for i in range(n+1):
        p=a.lerp(b,i/n)
        m.rod(p,p+Z*h,.024,mat,8)
        if not g.WEB:m.cyl(.046,p.z-.026,p.z+.072,'graphite',8,p.xy)
    m.rod(a+Z*h,b+Z*h,.027,paint,8)
    m.rod(a+Z*(h*.523),b+Z*(h*.523),.019,mat,6)
    if kick:m.beam(a+Z*.09,b+Z*.09,.026,.17,Z,mat)
def ladder(m,a,b,normal,r=.31,cage=True):
    a,b=V(a),V(b);h=b.z-a.z
    side=unit(Z.cross(normal));d=unit(normal)
    for i in (-1,1):
        p=a+side*i*r
        m.rod(p,p+Z*h,.026,'rail',8)
        for v in lerps(0,h,max(1,ceil(h/2.27))):
            m.rod(p-d*.355+Z*v,p+Z*v,.026,'web',8)
    for j in range(1,max(2,round(h/.294))):
        p=a+Z*(h*j/round(h/.294));m.rod(p-side*r,p+side*r,.017,'titan',7)
    if not cage or h<2.15:return
    v0=.95
    angles=[D*f for f in range(-120,121,20)]
    for t in lerps(v0,h-.1,max(1,ceil((h-v0)/1.14))):
        path=[a+Z*t+d*(.22+.455*cos(q))+side*.455*sin(q) for q in angles]
        for p,q in zip(path,path[1:]):m.beam(p,q,.022,.044,Z,'rail')
    for q in angles[::3]:
        p=a+d*(.22+.455*cos(q))+side*.455*sin(q)
        m.box(p+Z*(h+v0)*.5,(.02,.031,h-v0),'rail',(d,side,Z))
def flood(m,p,normal,size=.38,mat='lamp'):
    p=V(p)
    w=unit(normal);u=w.cross(Z)
    if u.length<.1:u=X.copy()
    u.normalize();v=w.cross(u);ax=(u,v,w)
    m.box(p,(size,size*.64,size*.49),'graphite',ax)
    m.box(p+w*size*.243,(size*1.022,size*.686,size*.10),'titan',ax)
    m.box(p+w*size*.294,(size*.9,size*.57,size*.04),mat,ax)
    if not g.WEB:
        for j in range(-3,4):m.box(p+u*(size*j*.123)-w*size*.259,(.017,size*.597,.075),'rail',ax)
def beacon(m,p):
    p=V(p)
    m.cyl(.126,p.z,p.z+.088,'rail',14,p.xy)
    m.cyl(.08,p.z+.083,p.z+.277,'beacon',14,p.xy)
    m.cyl(.093,p.z+.277,p.z+.298,'graphite',14,p.xy)
def weldstrip(m,a,b,normal,face='rail',bars=4):
    a,b=V(a),V(b);v=unit(normal);u=unit(b-a)
    m.box((a+b)*.5,((b-a).length,.121,.037),face,(u,v.cross(u),v))
    if g.WEB:return
    for u in np.linspace(.088,.912,bars):m.bolt(a.lerp(b,float(u))+v*.019,v,.026)
def gusset(m,p,q,d,xaxis,yaxis,shape,t,ma='gusset'):
    m.poly(shape,V(p)+V(q),xaxis,yaxis,d*t,ma)
def stripe(m,p,basis,w,h,mat='hazard'):
    u,v,n=basis
    p=V(p)
    m.box(p,(w,h,.026),'soot',basis)
    for a in np.arange(-w/2-h,w/2+.002,h*1.14):
        quad=[(a,-h*.5),(a+h*.55,-h*.5),(a+h*1.21,h*.5),(a+h*.66,h*.5)]
        poly=clip(quad,-1,0,w*.5-.003)
        if poly:poly=clip(poly,1,0,w*.5-.003)
        if len(poly)>=3:m.poly(poly,p+n*.013,u,v,n*.005,mat)
def channel(ob,attr,index,pairs):
    for f,value in pairs:
        getattr(ob,attr)[index]=value;ob.keyframe_insert(data_path=attr,index=index,frame=f,group='Pad motion')
def mirror_keys(pairs,end=240):
    return pairs+[(end+1-f,v) for f,v in reversed(pairs)]

def mat(key,h,r,m=0,grain=.2,size=.67,amount=0.28,emit=0.,stretch=1.):
    a=bpy.data.materials.new('GSE    /    '+key)
    a.diffuse_color=tone(h);a.metallic=m;a.roughness=r
    nodes=a.node_tree.nodes;link=a.node_tree.links.new
    b=nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=a.diffuse_color
    b.inputs['Metallic'].default_value=m
    b.inputs['Roughness'].default_value=r
    if emit:
        b.inputs['Emission Color'].default_value=tone(h)
        b.inputs['Emission Strength'].default_value=emit
    if grain>.0:
        def n(kind,x,y):
            o=nodes.new('ShaderNode'+kind);o.location=(x,y);return o
        t=n('TexCoord',-1170,110)
        v=n('VectorMath',-943,130);v.operation='MULTIPLY'
        v.inputs[1].default_value=(1,1,stretch);link(t.outputs['Object'],v.inputs[0])
        cloud=n('TexNoise',-713,190)
        cloud.inputs['Scale'].default_value=size
        cloud.inputs['Detail'].default_value=5.
        cloud.inputs['Roughness'].default_value=.74
        link(v.outputs[0],cloud.inputs['Vector'])
        hue=n('ValToRGB',-448,238);lo,hi=hue.color_ramp.elements
        lo.position=.275;hi.position=.672
        lo.color=tuple(float(c*(1-amount)) for c in tone(h)[:3])+(1.,)
        hi.color=tuple(float(c*(1+amount*.48)) for c in tone(h)[:3])+(1.,)
        link(cloud.outputs['Fac'],hue.inputs[0]);link(hue.outputs['Color'],b.inputs['Base Color'])
        rough=n('MapRange',-410,-56)
        rough.inputs[3].default_value=max(.09,r-.12);rough.inputs[4].default_value=min(.96,r+.14)
        link(cloud.outputs['Fac'],rough.inputs[0]);link(rough.outputs[0],b.inputs['Roughness'])
        if not g.WEB:
            tex=n('TexNoise',-695,-364);tex.inputs['Scale'].default_value=37
            tex.inputs['Detail'].default_value=2.5;tex.inputs['Roughness'].default_value=.58
            link(t.outputs['Object'],tex.inputs['Vector'])
            bump=n('Bump',-350,-370);bump.inputs['Strength'].default_value=grain
            bump.inputs['Distance'].default_value=.0021
            link(tex.outputs['Fac'],bump.inputs['Height']);link(bump.outputs['Normal'],b.inputs['Normal'])
    M[key]=a
    return a
def make_palette():
    # Construction paint, soot film, sun-bleached mill scale and hot zinc.
    for name,args in {
       'graphite':('222930',.50,.35,.14), 'soot':('17191c',.66,.13,.21),
       'steel':('959898',.38,.65,.22,.82,.48,.0,.49),
       'titan':('c5c9c9',.288,.79,.08,1.45,.21), 'pipe':('a8b1b7',.31,.64,.12,1.30,.29),
       'rib':('6e777d',.43,.54,.25,.91,.34), 'rail':('68737a',.391,.52,.11,.76,.37),
       'web':('535e65',.433,.53,.15,.57,.43), 'weld':('777f81',.40,.62,.05),
       'wash':('3f464b',.48,.51,.19), 'gusset':('879296',.404,.63,.23,1.26,.27),
       'post':('8b8b86',.52,.51,.22,1.07,.78,.0,.126),
       'shield':('514d46',.601,.44,.31,1.18,.82,.0,.09),
       'table':('70675c',.54,.51,.23,1.25,.76,.0,.181),
       'faded':('a0927f',.61,.36,.29,1.34,.71,.0,.215),
       'arm':('2c353b',.45,.57,.13,.81,.54), 'armTop':('48545c',.34,.56,.21),
       'bogie':('20262c',.41,.44,.18,1.63,.54), 'joint':('636466',.355,.61,.18),
       'bolt':('b8b7b3',.31,.7,.06), 'washer':('3f4140',.48,.6,.03),
       'hazard':('f2a328',.47,.27,.11), 'red':('bb4326',.402,.29,.08),
       'railYellow':('ca8b28',.451,.40,.11), 'oxide':('95593d',.57,.33,.28),
       'concrete':('9b9a90',.76,.05,.46,.683,.46), 'lightcrete':('b5b3a8',.71,.07,.38,.98,.4),
       'scorched':('484540',.77,.11,.48,1.39,.75), 'matte':('262526',.81,.06,.17),
       'pan':('303a42',.46,.33,.14,1.18,.36), 'door':('9da29e',.501,.27,.15),
       'lamp':('fff1cc',.23,.16,0.,1.,0.,2.26),'cool':('d4ebff',.20,.23,0.,1.,0.,2.46),
       'beacon':('ff3318',.23,.18,0.,1.,0.,9.1),'stripe':('dfdac5',.61,.10,.13),
       'blue':('496880',.38,.33,.09),'padmark':('bc8651',.73,.09,.34)
    }.items():mat(name,*args)
