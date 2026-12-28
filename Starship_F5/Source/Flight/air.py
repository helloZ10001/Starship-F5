"""Precompute small radiance tables for the three high-altitude lighting rigs.

Distances within this module are kilometres. Directional lookup V is warped
on both sides of the true limb. Everything else in the scene uses metres.
Single-scattering and approximate diffuse fill, intended for illustration.
"""
import math
import numpy as np

R=6371.
TOP=128.
# altitude, elevation of sunlight, azimuth measured from +Y toward +X,
# irradiance scale, cloud seed, sun tint, ambient on vehicle underside
STAGES=[
    (73.,27.,122.,6.65,11.24,(1.,.933,.862),.88),
    (205.,32.,68.,7.8,14.62,(1.,.943,.878),.8),
    (79.,-3.6,-36.,5.35,22.76,(1.,.715,.553),.28),
]
RAY=np.array([.0058,.01355,.0331])
MIE=.0039
OZONE=np.array([.00064,.00188,.000085])
EXTINCTION=np.stack((RAY,np.full(3,MIE/.91),OZONE))

def sun(k):
    a,e=map(math.radians,(STAGES[k][2],STAGES[k][1]))
    return (math.cos(e)*math.sin(a),math.cos(e)*math.cos(a),math.sin(e))

def horizon(k):
    return -math.sqrt(1-(R/(R+STAGES[k][0]))**2)

def density(h):
    return np.stack((np.exp(-h/8.1),np.exp(-h/1.28),np.maximum(1-np.abs(h-25)/15,0)),axis=-1)

def quadrature(ro,mu,n):
    b=ro*mu
    top=np.sqrt(np.maximum((R+TOP)**2-ro*ro+b*b,0))
    earth=(b<0)&(b*b>=ro*ro-R*R)
    start=np.maximum(-b-top,0)
    stop=np.maximum(-b+np.where(earth,-np.sqrt(np.maximum(b*b+R*R-ro*ro,0)),top),0)
    gates=start[...,None]+(stop-start)[...,None]*(.5-.5*np.cos(np.linspace(0,math.pi,n+1)))
    ds=np.diff(gates,axis=-1)
    t=gates[...,:-1]+.5*ds
    r=np.sqrt((ro*ro)[...,None]+t*(2*b[...,None]+t))
    rho=density(np.maximum(0.,r-R))*ds[...,None]
    return earth,t,r,rho

def trans_sun(nh=440,nm=600):
    """Local transmittance as a function of sample altitude and solar zenith."""
    tab=np.empty((nh,nm,3),'f')
    m=np.linspace(-.23,1,nm)[None,:]
    for y in range(0,nh,32):
        r=R+TOP*np.linspace(0,1,nh)[y:y+32,None]**2
        block,_,_,rho=quadrature(r,m,64)
        tab[y:y+32]=np.exp(-rho.sum(axis=2)@EXTINCTION)*(~block)[...,None]
    return tab

def radiance(k,solar,w=320,h=2048,n=86):
    alt,elev,az,intensity,seed,col,_=STAGES[k]
    ro=np.float64(R+alt)
    sun_up=sun(k)[2]
    g=.79
    limb=horizon(k)
    v=np.linspace(-1,1,h)
    mu=limb+v*np.abs(v)*np.where(v<0,1+limb,1-limb)
    earth,t,r,rho=quadrature(ro,mu,n)
    tau=rho@EXTINCTION
    atten=np.exp(-np.cumsum(tau,axis=1)+tau*.5)
    vtrans=np.exp(-tau.sum(axis=1))*earth[:,None]
    out=np.zeros((h,w,3),dtype=np.float32)
    # U is relative azimuth. Cosine symmetry keeps the seam out of the sky.
    cosphi=np.cos(np.linspace(0,math.pi,w))
    scatterR=(atten*rho[:,:,[0]]*RAY).astype('f')
    scatterM=(atten*rho[:,:,[1]]*MIE).astype('f')
    nh,nm=solar.shape[:2]
    height=np.clip(np.sqrt(np.maximum(0,r-R)/TOP)*(nh-1),0,nh-1.0001)
    ix=height.astype('i')
    fy=(height-ix).astype('f')
    for a in range(0,h,20):
        sel=slice(a,a+20)
        if not np.any(tau[sel]):continue
        m=mu[sel,None]
        d=(m*sun_up+np.sqrt((1-sun_up**2)*np.maximum(0,1-m*m))*cosphi).astype('f')
        cosine=((ro*sun_up+t[sel,None,:]*d[:,:,None])/r[sel,None,:]).astype('f')
        pos=np.clip((cosine+.23)*((nm-1)/1.23),0,nm-1.001)
        j=pos.astype('i')
        frac=pos-j.astype('f')
        i=ix[sel,None,:]
        bet=fy[sel,None,:,None]
        lo=solar[i,j];hi=solar[i+1,j]
        lo+=(solar[i,j+1]-lo)*frac[...,None]
        hi+=(solar[i+1,j+1]-hi)*frac[...,None]
        light=lo+bet*(hi-lo)
        # Soft twilight in shadowed layers, with the same attenuation as the
        # first scatter. This is a colour approximation for the art rig.
        daylight=np.clip((cosine+.095)*8.65,0,1)
        light+=daylight[...,None]*np.array([.086,.148,.228],'f')
        phaseR=(3/(16*math.pi))*(1+d*d)
        phaseM=(1-g*g)/(4*math.pi)*(1+g*g-2*g*d)**-1.5
        out[sel]=(np.einsum('ynk,yxnk->yxk',scatterR[sel],light)*phaseR[:,:,None]+
                  np.einsum('ynk,yxnk->yxk',scatterM[sel],light)*phaseM[:,:,None])*intensity
    assert np.all(np.isfinite(out))
    return out,vtrans[:,None,:].astype('f')

def generate(dest,quick=False):
    from pathlib import Path
    dest=Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    solar=trans_sun()
    for k,section in enumerate(STAGES):
        light,tr=radiance(k,solar,**({'w':112,'h':896,'n':56} if quick else {}))
        np.savez_compressed(str(dest/('air%d.npz'%k)),sky=light,trans=tr,settings=np.array([*section[:5],*sun(k),horizon(k)]))
        print(k,'sun',sun(k),'peak',light.max(axis=(0,1)),'horizon',math.degrees(math.asin(horizon(k))),flush=True)

if __name__=='__main__':
    import sys
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    generate(args[0],'--quick' in args)
