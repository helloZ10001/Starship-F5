"""Generate raised tile relief using the model's own ceramic perimeter vertices.
Fine edge returns and flexible seals are represented by the solid wing bearings.
"""
from common import *
import json,struct
from functools import lru_cache
START=183.
TIP=249.68
TIP_R=4.425
L=TIP-TIP_R-START
OGIVE=(L*L+R*R-TIP_R*TIP_R)/(2*(R-TIP_R))
JOIN=asin(L/(OGIVE-TIP_R))
ZJ=START+OGIVE*sin(JOIN)
ZC=TIP-TIP_R

def radius(z):
    if z<=START:return R
    if z<ZJ:return R-OGIVE+sqrt(OGIVE**2-(z-START)**2)
    return sqrt(max(0.,TIP_R**2-(z-ZC)**2))

def skin_coordinates(p):
    r=np.hypot(p[:,0],p[:,1]);z=p[:,2]
    # Return each local normal and signed distance to the ideal steel surface.
    h=np.maximum(z-START,0.)
    q=np.where(z>=ZJ,r,r+OGIVE-R)
    w=np.where(z>=ZJ,z-ZC,h)
    l=np.hypot(q,w)
    off=l-np.where(z>=ZJ,TIP_R,OGIVE)
    return np.column_stack((p[:,0]/r*q/l,p[:,1]/r*q/l,w/l)),off

@lru_cache(None)
def tiles():
    buf=(TOP/'Starship_F5.glb').read_bytes()
    length=struct.unpack_from('<I',buf,12)[0]
    doc=json.loads(buf[20:20+length])
    def array(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        shape=3 if a['type']=='VEC3' else 1
        dt={5125:'<u4',5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]
        start=28+length+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(buf,dtype=dt,count=a['count']*shape,offset=start).reshape(-1,shape)
    data={}
    for node in doc['nodes']:
        name=node['name']
        if not name.startswith('TPS  /  '):continue
        if 'Body' in name:group='tube'
        elif 'Nose ' in name and 'cap' not in name:group='cone'
        elif 'blade' in name:group=name.split('/')[1].strip().split()[0]
        else:continue
        for prim in doc['meshes'][node['mesh']]['primitives']:
            if not doc['materials'][prim['material']]['name'].startswith('21.'):continue
            attr=prim['attributes'];v=array(attr['POSITION'])
            numbers=array(attr['_TPS_ID']).ravel().astype(np.int32)
            ix=array(prim['indices']).reshape(-1,3)
            e=np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]).astype(np.int64)
            _,i,c=np.unique(e.min(axis=1)*len(v)+e.max(axis=1),return_index=True,return_counts=True)
            boundary=e[i[c==1]]
            ids=numbers[boundary[:,0]]
            order=np.argsort(ids);ids=ids[order]
            first=np.concatenate(([0],np.flatnonzero(np.diff(ids))+1,[len(ids)]))
            for a,b in zip(first[:-1],first[1:]):
                uid=int(ids[a])
                edges=boundary[order[a:b]]
                adj=dict(edges)
                assert len(adj)==len(edges)
                path=[edges[0,0]]
                while adj[path[-1]]!=path[0]:
                    path.append(adj[path[-1]])
                    assert len(path)<=len(edges)
                assert len(path)==len(edges)
                p=np.array(v[path][:,[0,2,1]],float)*[5.,-5.,5.]
                if '.' in group:p[:,0]=np.abs(p[:,0])
                assert uid not in data
                data[uid]=(group,p)
    say('Ceramic source',len(data),'outward polygons')
    return data

@lru_cache(None)
def faces(n):
    t=[]
    for i in range(n):
        j=(i+1)%n
        for offset in (0,n):
            t.extend([(i+offset,j+offset,j+n+offset),(i+offset,j+n+offset,i+n+offset)])
    for i in range(1,n-1):
        t.append((0,i+1,i));t.append((2*n,2*n+i,2*n+i+1))
    return np.array(t,dtype=np.uint64)

def relief(kind):
    wing='.' in kind
    coords=[];tri=[];k=0;skipped=0
    for uid,(group,v) in tiles().items():
        if not wing and group=='tube':
            group='tube1' if v[:,2].mean()<S_SPLIT else 'tube2'
        if group!=kind:continue
        p=v.copy()
        if wing:p[:,1]=-1.0
        if group in ('tube1','tube2'):
            low,high=(.16,S_SPLIT-.28) if group=='tube1' else (S_SPLIT+.28,999.)
            z=p[:,2]
            a,b=z.min(),z.max()
            if a<low or b>high:
                z[:]=np.interp(z,[a,b],[max(a,low),min(b,high)])
        center=p.mean(axis=0)
        span=p-center
        n=len(p)
        normal=np.cross(span,np.roll(span,-1,axis=0)).sum(axis=0)
        if np.linalg.norm(normal)<.075:
            skipped+=1;continue
        if wing:
            if normal[1]>0:span=span[::-1]
        elif np.dot(normal,[center[0],center[1],max(center[2]-START,0.)])<0:span=span[::-1]
        # Existing gap plus physical relief, with a small bevel around the top.
        rings=np.vstack([center+span*shrink for shrink in (.817,.877,.79)])
        if wing:
            rings[:,1]=-np.repeat([.65,1.205,1.264],n)
        else:
            vector,height=skin_coordinates(rings)
            rings+=vector*(np.repeat([-.31,.196,.266],n)-height).reshape(-1,1)
        coords.append(rings);tri.append(faces(n)+k);k+=n*3
    m=M(mf.Mesh64(np.vstack(coords),np.vstack(tri)))
    say('Relief',kind,len(coords),'plates;',skipped,'small returns suppressed')
    assert m.status()==mf.Error.NoError,m.status()
    return m
