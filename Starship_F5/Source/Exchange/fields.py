"""Original tileable material fields for the high-detail glTF assembly.
All maps are synthesized directly from deterministic functions. No external
source images, colour profiles, renderers or image libraries are needed.
The normal channels are tangent-space, the other data map is glTF metallic
roughness (G roughness, B metalness). Base modulation is encoded as sRGB.
"""
import numpy as np
import time,struct,zlib,argparse
from pathlib import Path
from math import pi

F=np.float32
TAU=2*pi
SIZES={'hull':4096,'satin':2048,'ceramic':1024,'felt':1024,'bell':2048,'alloy':1024}
# dimensions spanned by one repeat of each material field
PERIODS={'hull':(TAU*4.5/6,48/9.84),'satin':(TAU*4.5/12,2.417),
         'ceramic':(.731,.731),'felt':(.144,.144),'alloy':(.583,.583),'bell':(1.29,1.92)}
# Constants cancel the average value of the modulating textures in the PBR factors.
REFERENCE={'hull':(.778,.649),'satin':(.805,.675),'ceramic':(.712,.721),
           'felt':(.826,.811),'alloy':(.84,.666),'bell':(.681,.656)}
CHANNELS=('Albedo','MR','Normal')
def clip(a):return np.clip(a,0.,1.)
def smooth(x):return x*x*(3.-2.*x)
def linear_to_srgb(x):return 1.055*np.power(np.maximum(.0031308,x),1./2.4)-.055
def lerp(x,y,t):return x+(y-x)*t

class Noise:
    """Integer lattice frequencies ensure seamless sampling at the borders."""
    def __init__(self,n,seed):
        self.rng=np.random.default_rng(seed)
        self.width=n;self.fields={}
        self.u=((np.arange(n+2,dtype=F)-.5)/n).reshape((1,-1))
    def strip(self,r,s):
        self.v=((np.arange(r-1,s+1,dtype=F)+.5)/self.width).reshape((-1,1))
    def field(self,tag,fx,fy,u=None,v=None):
        if tag not in self.fields:self.fields[tag]=self.rng.random((fy,fx),dtype=F)-.5
        t=self.fields[tag]
        x=(self.u if u is None else u)*fx
        y=(self.v if v is None else v)*fy
        ax=np.floor(x);ay=np.floor(y)
        a=ax.astype(np.int32)%fx;b=ay.astype(np.int32)%fy
        w=smooth(x-ax);h=smooth(y-ay)
        a2=(a+1)%fx;b2=(b+1)%fy
        return lerp(lerp(t[b,a],t[b,a2],w),lerp(t[b2,a],t[b2,a2],w),h)
    def fractal(self,k,a,b,levels=3,gain=.48):
        return sum(gain**i*self.field((k,i),a*(1<<i),b*(1<<i)) for i in range(levels))

def steel(g,welds):
    a=g.fractal('sheet',6 if welds else 4,7 if welds else 4,4,.423)
    b=g.fractal('draw',46,4,3,.527)
    brush=g.fractal('brushed',13,536,3,.482)
    fine=g.field('abrasions',46,1713)
    soft=g.fractal('halo',21,33)
    p=g.field('micron',789,1337)
    cloud=a*.18+b*.63+soft*.11+fine*.066+brush*.16
    colour=1.+cloud*.187
    rough=(1.+.411*b+.365*brush+.111*fine+.061*p+.061*soft)
    metal=1.-.061*np.maximum(0.,p-.172)
    relief=.00627*a+.000211*b+.000080*brush+.000021*fine+.000012*p
    tint=(colour+soft*.012,colour,colour+.013*b)
    if welds:
        # 96 pairs of dimples around each course, matched to the local Z
        # and angular convention used by the material in finishes.py.
        x=(np.abs((g.u*16)%1-.5)-.117)*19.
        y=((g.v*48)%1.-.5)*5.92
        r=x*x+y*y
        spot=clip(.518+1.07*(brush*.44+.5)-r)
        edge=clip(1.-r*.375)
        a1=clip((1.-np.abs(1.-r)*2.7))
        oxide=clip(edge*.188+.74*spot)
        tint=tuple(lerp(v,k+.13*p+.12*brush,oxide) for v,k in zip(tint,(.596,.343,.217)))
        metal=metal*(1.-.168*spot-.053*edge)
        rough=rough-.078+.31*edge+.302*spot
        relief=relief-.000925*spot+.00009*a1
    else:
        rough=rough*.965+.028
        relief=relief*.47
    return tint,rough,metal,relief

def ceramic(g):
    # A satin glaze with pores, dust and faint elongated handling marks.
    a=g.fractal('bloom',4,4,4,.537)
    d=g.fractal('marks',16,6,3,.536)
    p=g.fractal('grains',47,43,4,.633)
    q=g.field('grit',601,523)
    holes=smooth(clip((-q-.322)*5.62))
    streak=smooth(clip((d-.247)*3.651))
    dust=clip((q-.36)*7.45)*clip(p+.46)
    c=1.+.247*a+.087*p+.106*q-.138*streak-.193*holes+.281*dust
    r=1.+.161*p-.093*a+.117*q-.105*streak+.091*holes
    h=.00063*a+.000128*p+.000060*q-.000052*holes+.000038*dust
    return (c,c-.016*streak,c+.012*d),r,dust*-.21+1.,h

def felt(g):
    a=g.fractal('flock',5,8,4,.541)
    b=g.fractal('lint',61,54,3,.615)
    p=g.field('grit',733,642)
    # Alternating glass-fibre courses under the outer retention net.
    line=g.u*128+.15*a;cross=g.v*128+.147*b
    twist=np.cos(TAU*line);weft=np.cos(TAU*cross)
    k=(np.sin(pi*line)*np.sin(pi*cross)+1.)*.5
    weave=lerp(weft,twist,k)
    net=smooth(clip(1.-np.minimum(np.abs((g.u*32)%1.-.5),np.abs((g.v*32)%1.-.5))*14.))
    c=1.+.183*a+.081*b+.101*p+.061*weave-.131*net
    r=1.+.117*a-.058*weave+.147*b
    h=.00047*a+.000097*b+.000032*p+.000027*weave+.000077*net
    return (c+.02*b,c,c-.031*p),r,c*0.+1.,h

def alloy(g):
    a=g.fractal('tint',5,7,3,.513)
    b=g.fractal('grain',58,32,4,.625)
    p=g.field('cast',591,576)
    c=1.+.147*a+.076*b+.047*p
    r=1.+.307*a+.171*b+.114*p
    h=.000147*a+.000031*b+.000018*p
    return (c,c+.009*b,c+.012*a),r,1.-.031*clip(p+.007),h

def bell(g):
    c=g.fractal('temper',7,3,4,.627)
    a=g.fractal('lines',119,8,4,.525)
    b=g.fractal('heat',33,19,3,.532)
    p=g.field('bloom',737,862)
    brush=g.field('turned',9,477)
    r=np.abs((g.u*97)%1.-.5)
    lines=clip(1.-r*13.)
    thermal=np.sin(TAU*(g.v*5.+c*.15))
    wave=clip(.414*thermal+.075*c+.121*b+.157)
    rust=clip(-thermal*.59-.093*b+.211)
    c0=.998+.176*c+.205*a+.088*b+.076*brush+.056*p-.082*lines
    tint=(c0+.124*rust-.14*wave,c0-.031*(wave+rust),c0+.211*wave-.125*rust)
    rough=1.+.165*wave-.114*rust-.085*lines+.23*brush+.157*a+.065*p
    metal=1.-.072*rust-.027*wave
    h=.00068*b+.000327*a+.000179*lines+.000051*brush+.000022*p
    return tint,rough,metal,h

def code(data):
    return np.rint(clip(data)*255.).astype('u1')
def rgb(a,b,c):
    return np.stack([code(v) for v in (a,b,c)],axis=2)
def fields(surface,n):
    g=Noise(n,54730+list(SIZES).index(surface))
    sx,sy=PERIODS[surface]
    tint,roughness=REFERENCE[surface]
    signals={'hull':lambda z:steel(z,True),'satin':lambda z:steel(z,False),'ceramic':ceramic,
             'felt':felt,'bell':bell,'alloy':alloy}
    for r in range(0,n,64):
        g.strip(r,min(n,r+64))
        col,rough,metal,height=signals[surface](g)
        a,b,c=[linear_to_srgb(tint*v[1:-1,1:-1]) for v in col]
        x=(height[1:-1,2:]-height[1:-1,:-2])*(-.5*n/sx)
        y=(height[2:,1:-1]-height[:-2,1:-1])*(-.5*n/sy)
        l=.5/np.sqrt(1.+x*x+y*y)
        normals=rgb(.5+x*l,.5+y*l,.5+l)
        mr=rgb(np.ones_like(a),rough[1:-1,1:-1]*roughness,metal[1:-1,1:-1])
        yield (rgb(a,b,c),mr,normals)

def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
def create(folder,surface,n):
    # Stream PNG scanlines. A Sub predictor reduces file size without
    # quantizing the source geometry or introducing lossy texture compression.
    enc=[zlib.compressobj(level=5) for _ in CHANNELS]
    header=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',n,n,8,2,0,0,0))
    files=[(folder/(surface+'_'+k+'.png')).open('wb') for k in CHANNELS]
    means=np.zeros((3,3))
    for f in files:f.write(header)
    try:
        for batch in fields(surface,n):
            for j,(a,e,f) in enumerate(zip(batch,enc,files)):
                means[j]+=np.sum(a,axis=(0,1))
                scan=np.empty((len(a),3*n+1),dtype='u1')
                scan[:,0]=1
                scan[:,1:4]=a[:,0]
                scan[:,4:]=(a[:,1:]-a[:,:-1]).reshape(len(a),-1)
                data=e.compress(scan.tobytes())
                if data:f.write(chunk(b'IDAT',data))
        for e,f in zip(enc,files):
            f.write(chunk(b'IDAT',e.flush()));f.write(chunk(b'IEND',b''))
        print(surface,n,np.round(means/(n*n),2).tolist(),sum(f.tell() for f in files),'bytes',flush=True)
    finally:
        for f in files:f.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('maps',type=Path)
    p.add_argument('--max',type=int,default=4096)
    p.add_argument('--only',nargs='+',choices=list(SIZES))
    args=p.parse_args()
    args.maps.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    for surface in args.only or SIZES:
        create(args.maps,surface,min(SIZES[surface],args.max))
    print('Done after %.2f s'%(time.perf_counter()-start),flush=True)
if __name__=='__main__':main()
