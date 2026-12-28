"""Material projection in local glTF (Y up) coordinates.
Each input primitive is indexed independently. Split only UV discontinuities.
The base position, vertex normal and triangle order remain bit-exact.
"""
import numpy as np
from copy import deepcopy
from fields import PERIODS,REFERENCE,CHANNELS,TAU

SPOTS=(1,2,3,4)
TEMPER=(29,30,31,32,33,36,55)

def finish(name,material):
    slot=int(float(material['name'].split()[0]))
    if 'Rolled courses' in name and slot in SPOTS:return 'hull',True
    if 'Tangent ogive' in name and slot in (5,6):return 'satin',True
    if 'Bell & inner liner' in name and slot in TEMPER:return 'bell',True
    if 1<=slot<=8 or slot==51:return 'satin',False
    if slot in (9,10,11,12,13,27,28,29,32,36,38,43,44,46,48,49,50,54):return 'alloy',False
    if slot in (18,19,26):return 'felt',False
    if slot in (15,17,20,21,22,23,34,37,45,47,53,57):return 'ceramic',False
    return None,False

class Library:
    def __init__(self,stream,maps,reference):
        self.stream=stream
        self.maps=maps
        self.sources={m['name']:m for m in reference['materials']}
        self.ids={}
        self.textures={}
    def texture(self,surface,channel):
        key=surface+'_'+channel
        if key not in self.textures:
            data=(self.maps/(key+'.png')).read_bytes()
            assert data[:8]==b'\x89PNG\r\n\x1a\n'
            i=self.stream.append('images',{'name':key,'mimeType':'image/png','bufferView':self.stream.view(data)})
            self.textures[key]=self.stream.append('textures',{'name':key,'source':i,'sampler':0})
        return self.textures[key]
    def material(self,base,surface):
        key=(base['name'],surface)
        if key in self.ids:return self.ids[key]
        mat=deepcopy(self.sources.get(base['name'],base))
        assert mat.get('pbrMetallicRoughness')==base.get('pbrMetallicRoughness'),key
        mat['extras']={'source_finish':base['name']}
        if surface:
            mat['name']+=' · '+surface
            mat['extras']['field']=surface
            p=mat['pbrMetallicRoughness']
            c,r=REFERENCE[surface]
            tc,tm,tn=[{'index':self.texture(surface,ch)} for ch in CHANNELS]
            color=p.get('baseColorFactor',[1.,1.,1.,1.])
            p['baseColorFactor']=[min(1.,a/c) for a in color[:3]]+color[3:]
            p['roughnessFactor']=min(1.,p.get('roughnessFactor',1.)/r)
            p['baseColorTexture']=tc
            p['metallicRoughnessTexture']=tm
            mat['normalTexture']={**tn,'scale':.92}
        index=self.stream.append('materials',mat)
        self.ids[key]=index
        return index

def dot(a,b):return np.einsum('ij,ij->i',a,b)
def tangents(norm,du,dv):
    n=norm.astype('f8')
    n/=np.linalg.norm(n,axis=1)[:,None]
    u=du-n*dot(du,n)[:,None]
    small=dot(u,u)<1e-12
    if small.any():
        z=n[small]
        u[small]=np.cross(z,np.eye(3)[np.argmin(abs(z),axis=1)])
    u/=np.linalg.norm(u,axis=1)[:,None]
    result=np.empty((len(u),4),'<f4')
    result[:,:3]=u
    result[:,3]=np.where(dot(np.cross(n,u),dv)<0.,-1.,1.)
    return result

def decode(source,primitive,tile_list):
    a=primitive['attributes']
    raw=source.array(a['POSITION'])
    norm=source.array(a['NORMAL'])
    indices=source.array(primitive['indices'])
    assert len(raw)==len(norm) and indices.size%3==0 and primitive.get('mode',4)==4
    # First-appearance order is used by Viewer/asset.cjs for tile links.
    ids,first,ix=np.unique(indices,return_index=True,return_inverse=True)
    tags=None
    if tile_list is not None:
        tags=np.empty(len(ids),dtype='<f4')
        tags[np.argsort(first)]=tile_list[:len(ids)]
        one=tags[ix.reshape(-1,3)]
        assert np.all(one==one[:,0:1])
    interval=source.g['accessors'][a['POSITION']]
    return raw[ids],norm[ids],ix,tags,(interval['min'][1],interval['max'][1])

def project(position,normal,ix,labels,interval,surface,cylinder):
    p=position.astype('f8')
    faces=ix.reshape(-1,3)
    tri=p[faces]
    fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    # 0,1,2 are planar mappings. Use the same plane for the three
    # corners, including sloped and filleted faces, to avoid stretching.
    plane=np.abs(fn).argmax(axis=1)
    if cylinder:
        azimuth=np.arctan2(p[:,0],p[:,2])/TAU+.5
        radial=fn[:,0]**2+fn[:,2]**2
        side=radial>fn[:,1]**2*.00004
        plane[side]=3
        angles=azimuth[faces]
        crosses=side & (np.ptp(angles,axis=1)>.5)
    corners=np.repeat(plane,3)
    if cylinder:
        corners[np.repeat(crosses,3)&(azimuth[ix]<.5)]=4
    # Re-index only those vertices which span projection boundaries.
    keys,new_ix=np.unique(ix*5+corners,return_inverse=True)
    src=keys//5
    kind=keys%5
    xyz=p[src]
    axis=np.minimum(kind,2)
    du=np.eye(3)[[2,0,0]][axis]
    dv=-np.eye(3)[[1,2,1]][axis]
    uv=np.column_stack([dot(xyz,du),dot(xyz,dv)])/PERIODS[surface]
    if cylinder:
        k=kind>=3
        repeats={'bell':3,'hull':6,'satin':12}[surface]
        uv[k,0]=(azimuth[src[k]]+(kind[k]==4))*repeats
        du[k,0]=xyz[k,2]
        du[k,1]=0
        du[k,2]=-xyz[k,0]
        du[k]/=np.maximum(1.e-12,np.linalg.norm(du[k],axis=1)[:,None])
        if surface=='bell':
            bottom,top=interval
            uv[k,1]=.005+.99*(top-xyz[k,1])/(top-bottom)
    if labels is not None:
        labels=labels[src]
        # Irrational offsets decorrelate the grain in adjacent tiles.
        uv+=(labels.astype('f8')[:,None]*[.61803398875,.41421356237])%1.
    nrm=normal[src]
    return position[src],nrm,new_ix,labels,uv.astype('<f4'),tangents(nrm,du,dv)
