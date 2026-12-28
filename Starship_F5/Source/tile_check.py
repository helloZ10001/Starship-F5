"""Compare each portable ceramic island with the assembled Blender index.
No Blender context required. Uses NumPy only. Both glTF and CSV come from this
project. The baked coordinates of the GLB are converted to Blender's Z-up axes.
"""
from pathlib import Path
import argparse,csv,struct,json
import numpy as np

def compare(folder):
    buf=(folder/'Starship_F5.glb').read_bytes()
    header_len=struct.unpack_from('<I',buf,12)[0]
    doc=json.loads(buf[20:20+header_len])
    body=28+header_len
    def values(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
        count={'VEC3':3,'SCALAR':1}[a['type']]
        assert v.get('byteStride',count*np.dtype(dtype).itemsize)==count*np.dtype(dtype).itemsize
        offset=body+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(buf,dtype=dtype,offset=offset,count=a['count']*count).reshape(-1,count)
    def matrix(obj):
        if 'matrix' in obj:return np.asarray(obj['matrix'],dtype=float).reshape(4,4).T
        x,y,z,w=obj.get('rotation',[0,0,0,1])
        m=np.eye(4)
        m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
            [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
            [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]) @ np.diag(obj.get('scale',[1,1,1]))
        m[:3,3]=obj.get('translation',[0,0,0])
        return m
    with (folder/'Tile_index.csv').open(encoding='utf-8-sig',newline='') as f:
        data=csv.reader(f);next(data);rows=list(data)
    total=len(rows)
    assert total==18350 and [int(row[0]) for row in rows]==list(range(1,total+1))
    target=np.array([row[4:7] for row in rows],dtype=float)
    owners=np.array([row[2] for row in rows])
    counts=np.array([row[7] for row in rows],dtype=np.int32)
    hi=np.full((total,3),-np.inf);lo=np.full_like(hi,np.inf)
    vertices=np.zeros(total,dtype=np.int32)
    unique=0
    def visit(index,parent):
        nonlocal unique
        obj=doc['nodes'][index]
        mat=parent@matrix(obj)
        count=obj.get('extras',{}).get('tile_count',0)
        if count:
            unique+=1
            allpos=[];allids=[]
            for prim in doc['meshes'][obj['mesh']]['primitives']:
                ix=values(prim['indices']).reshape(-1,3)
                attr=prim['attributes']
                p=values(attr['POSITION'])
                n=values(attr['_TPS_ID']).ravel()
                assert (n==np.rint(n)).all()
                ids=n.astype(np.int32)-1
                assert ids.min()>=0 and ids.max()<total
                t=ids[ix]
                assert np.all(t[:,0]==t[:,1]) and np.all(t[:,1]==t[:,2])
                allpos.append(p[ix].reshape(-1,3));allids.append(t.ravel())
            # Weld only identical positions within the same numbered tile.
            pos=np.vstack(allpos)
            ids=np.concatenate(allids)
            uids=np.unique(ids)
            assert len(uids)==count and np.all(owners[uids]==obj['name']),obj['name']
            keys=np.column_stack((ids.astype(np.float32),pos))
            _,ix,rev=np.unique(keys,axis=0,return_index=True,return_inverse=True)
            vertices[:]+=np.bincount(ids[ix],minlength=total).astype(np.int32)
            triangles=rev.reshape(-1,3).astype(np.int64)
            n=len(ix)
            a=triangles.ravel();b=triangles[:,[1,2,0]].ravel()
            assert np.all(a!=b)
            assert np.array_equal(np.sort(a*n+b),np.sort(b*n+a)),('Unmatched edge',obj['name'])
            xyz=pos[ix]@mat[:3,:3].T+mat[:3,3]
            np.maximum.at(hi,ids[ix],xyz);np.minimum.at(lo,ids[ix],xyz)
        for i in obj.get('children',[]):visit(i,mat)
    zup=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
    for i in doc['scenes'][doc.get('scene',0)]['nodes']:visit(i,zup)
    delta=np.linalg.norm((hi+lo)*.5-target,axis=1)
    print('Objects',unique,'  IDs',total,'  unmatched vertex counts',int(np.count_nonzero(vertices-counts)))
    print('Max centre difference',float(delta.max()),'m   worst ID',int(np.argmax(delta)+1))
    assert np.array_equal(vertices,counts)
    assert np.all(delta<.00005) and unique==27
    print('PASS. Matched each closed GLB tile to the Blender object and centre.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',nargs='?',type=Path,default=Path(__file__).resolve().parents[1])
    compare(parser.parse_args().folder)

