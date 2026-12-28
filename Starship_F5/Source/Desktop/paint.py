"""Shared per-triangle paint indices for the printed kit. All positions in mm."""
import numpy as np

def finish(i,p,f):
    # Face paint only. No smoothing operation moves or adds a single STL vertex.
    q=p[f].astype(float);v=q.mean(axis=1)
    x,y,z=v.T;r=np.hypot(x,y);a=np.abs(np.degrees(np.arctan2(x,-y)))
    result=np.zeros(len(f),dtype='i4')
    if i in (1,2):
        result[(r>22.512)&(r<22.655)]=1
        result[(r>22.65)&(r<22.82)]=6
        result[r>23.8]=1
        if i==1:
            result[(z>5.84)&(z<15.05)&(r>22)]=5
            result[(z>5.95)&(z<7.23)&(r>23.25)]=1
            result[(z>7.34)&(z<13.6)&(r>24.10)]=8
            result[(z<5.85)]=4
            result[z<.47]=5
            result[(z>4.51)&(z<5.83)]=5
            result[(z<5.96)&(z>5.84)&(r<22.32)]=2
            result[(z>30.0)&(r>28.82)]=0
            result[(z>27.0)&(r>29.27)]=6
        else:
            result[(z>146.)&(r>22.73)]=1
            result[(z>159.)&(r>23.34)]=5
            result[(z>171.5)&(r>22.65)&(r<22.86)]=6
        result[z>(171.16 if i==1 else 173.86)]=10
    if i==3:
        result.fill(5)
        result[(r>22.54)|(r<21.15)]=1
        result[(r>22.6)&(z>9.1)]=6
        result[z>10.001]=10
    if i in (4,5):
        zz=z+(118.95 if i==5 else 0.)
        knots=np.array([(0,87.2),(9.04,87.2),(9.13,115),(11.94,115),(14.64,103.3),
            (26.52,103.3),(26.62,105.2),(28.53,105.2),(28.64,103.3),
            (33.55,103.3),(33.70,130.6),(34.55,130.6),(37.45,109.5),
            (37.61,89.1),(41.,89.1),(41.17,128.8),(45.3,122.6),
            (47.65,130.5),(48.20,153),(48.61,180),(50,180)])
        d=np.interp(zz/5,knots[:,0],knots[:,1])
        tip=249.68;t=4.425;b=183.
        g=((tip-b-t)**2+22.5**2-t*t)/(2*(22.5-t))
        j=b+g*(tip-b-t)/(g-t)
        dist=np.where(zz<j,np.hypot(r+g-22.5,np.maximum(zz-b,0))-g,
                      np.hypot(r,zz-tip+t)-t)
        result[(dist>.09)&(a>140)]=1
        result[(dist>.38)&(a>140)]=5
        result[(a<d+1.)&(dist>-.25)]=2
        result[(a<d+2.5)&(dist>.18)&(dist<.3)]=3
        result[(a<d+2.5)&(dist>.32)&(y<-.1)]=2
        result[zz>246.6]=2
        result[(zz>150.)&(zz<160.)&(a>132.)&(dist<.17)]=5
        if i==4:
            result[(r<21.35)&(z<8.5)]=5
            socket=np.minimum(np.hypot(x,y+14.),np.hypot(x-7*np.sqrt(3.),y-7.))
            result[(z>.00001)&(z<9.)&(socket<3.73)]=10
            result[z>118.96]=10
    if i==6:
        result.fill(5)
        result[z>2.36]=1;result[z>2.69]=6
        result[x<-.16]=10
    if i in (7,8,9,10,14):
        result[z>2.16]=2;result[z>2.452]=3
        result[np.abs(x)<1.289]=5
        sg=-1 if i in (7,9) else 1
        result[(x*sg<-1.47) & ((q[:,:,0]*sg).max(axis=1)<-1.42)]=10
    if i==11:
        result.fill(7)
        result[(z<3.27)|(z>5.91)]=8
        result[(z>4.21)&(z<=4.90)&(y<-46)]=5
        result[(z>4.90)&(y<-46)]=9
        result[(z>3.69)&(z<4.14)&(r>41)&(r<44.8)]=9
        result[(z>20.1)&(z<22.92)]=7
        result[(z>24.72)|(z>6.16)&(z<6.42)&(r<31.4)]=9
        result[(z>18.80)&(z<19.8)&(r>28.5)]=6
        result[(z>9.1)&(z<11.1)&(r>34.)]=9
    if i==12:
        result.fill(8)
        result[z>2.801]=10
    if i==13:
        result.fill(12)
        result[(y<-15.77)&(z>3.76)&(z<6.81)&(np.abs(x)<1.5)]=10
    return result


def main():
    from pathlib import Path
    from meshes import read_stl
    import json,sys
    src=Path(sys.argv[1]);meta=json.loads((src/'Layout.json').read_bytes())
    for k,(name,path) in enumerate(meta['parts'].items(),1):
        p,f=read_stl(src/path,False)
        colors=finish(k,p,f).astype(np.uint8)
        sys.stdout.buffer.write(colors.tobytes())
if __name__=='__main__':main()
