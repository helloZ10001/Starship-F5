"""Independent check of full GLB triangle streams, transforms, tags and motion.
Uses NumPy and the two CSV indexes. Does not read the web manifest or call
any of the remapping, projection or texture generation code.
"""
from pathlib import Path
import struct,time,csv,argparse
import numpy as np
from binary import BASE,STAGES,Source

def rows(file):
    with (BASE/file).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f)
        next(reader)
        return list(reader)

def matrix(obj):
    if 'matrix' in obj:return np.array(obj['matrix'],float).reshape(4,4).T
    x,y,z,w=obj.get('rotation',[0,0,0,1])
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                       [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                       [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]) @ np.diag(obj.get('scale',[1,1,1]))
    m[:3,3]=obj.get('translation',[0,0,0])
    return m

def graph(g):
    coords={}
    def visit(idx,mat):
        node=g['nodes'][idx]
        name=node['name']
        assert name not in coords
        m=mat@matrix(node)
        coords[name]=m
        for j in node.get('children',[]):visit(j,m)
    zup=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],float)
    for i in g['scenes'][g['scene']]['nodes']:visit(i,zup)
    assert len(coords)==len(g['nodes'])
    return coords

def test_motion(target):
    g=target.g
    with Source(BASE/'Starship_F5.glb') as light:
        assert len(g['animations'])==1
        a,b=light.g['animations'][0],g['animations'][0]
        assert len(a['channels'])==len(b['channels'])==len(b['samplers'])==10
        for ca,cb in zip(a['channels'],b['channels']):
            na=light.g['nodes'][ca['target']['node']]
            nb=g['nodes'][cb['target']['node']]
            assert na['name']==nb['name'] and ca['target']['path']==cb['target']['path']
            # Separate assembly and stage exports round two forward flap
            # pivot translations differently by about 3.1 micrometres.
            # Keep the HD stage's own rest transforms exactly (see stage()).
            prop=ca['target']['path']
            assert na.get(prop)==nb.get(prop)
            assert np.max(abs(matrix(na)-matrix(nb)))<4e-6
            sa=a['samplers'][ca['sampler']]
            sb=b['samplers'][cb['sampler']]
            assert sa['interpolation']==sb['interpolation']
            for key in ('input','output'):
                orig=light.array(sa[key])
                dest=target.array(sb[key])
                assert np.array_equal(orig,dest) and len(orig)==300
    print('Motion: 3,000 keys match across 10 channels',flush=True)

def test_images(target,maps):
    g=target.g
    assert len(g['textures'])==len(g['images'])==18
    used=set()
    dims={}
    for m in g['materials']:
        if 'field' not in m['extras']:continue
        p=m['pbrMetallicRoughness']
        for ch,tex in [('Normal',m['normalTexture']),('Albedo',p['baseColorTexture']),('MR',p['metallicRoughnessTexture'])]:
            k=g['textures'][tex['index']]['source']
            used.add(k)
            assert g['images'][k]['name']==m['extras']['field']+'_'+ch
    assert used==set(range(18))
    for im in g['images']:
        png=target.view(im['bufferView'])
        assert png[:8]==b'\x89PNG\r\n\x1a\n' and png[-8:]==b'IEND\xaeB\x60\x82'
        w,h,bits,kind=struct.unpack_from('>IIBB',png,16)
        assert w==h and 0<w<=4096 and bits==8 and kind==2
        if maps:assert png==(maps/(im['name']+'.png')).read_bytes()
        dims[w]=dims.get(w,0)+1
    print('Embedded PNG textures:',dims,flush=True)

def primitive(a,b,source,target,has_tags):
    ix=source.array(a['indices'])
    jx=target.array(b['indices'])
    assert len(ix)==len(jx) and len(jx)%3==0
    out=b['attributes']
    mat=target.g['materials'][b['material']]
    assert mat['extras']['source_finish']==source.g['materials'][a['material']]['name']
    p=target.array(out['POSITION'])
    n=target.array(out['NORMAL'])
    assert len(p)==len(n) and len(np.unique(jx))==len(p)
    for key,v in (('POSITION',p),('NORMAL',n)):
        u=source.array(a['attributes'][key])
        assert np.array_equal(u[ix].view('<u4'),v[jx].view('<u4')),key
    assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.0003
    assert ('_TPS_ID' in out)==has_tags
    if 'normalTexture' in mat:
        t=target.array(out['TANGENT'])
        uv=target.array(out['TEXCOORD_0'])
        assert np.isfinite(uv).all() and np.isfinite(t).all() and len(t)==len(uv)==len(p)
        assert np.all(abs(t[:,3])==1)
        assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<.000001
        assert np.max(abs(np.sum(n*t[:,:3],axis=1)))<.000001
        if mat['extras']['field'] in ('hull','bell'):
            # Edges crossing an uncorrected 0/1 cylindrical seam would
            # span multiples of the circumference.
            assert np.ptp(uv[jx,0].reshape(-1,3),axis=1).max()<1.0
    else:assert 'TANGENT' not in out and 'TEXCOORD_0' not in out
    tags=None
    if has_tags:
        tags=target.array(out['_TPS_ID'])
        assert len(tags)==len(p) and tags.min()>=1 and tags.max()<=18350
        assert np.array_equal(tags,np.rint(tags))
        f=tags[jx].reshape(-1,3)
        assert np.all(f==f[:,:1])
    return p,tags,jx

class Audit:
    def __init__(self,source):
        self.parts={r[4]:r for r in rows('Parts_index.csv')}
        self.tiles=rows('Tile_index.csv')
        self.by_id=np.array([r[4:7] for r in self.tiles],float)
        self.ids=[int(r[0]) for r in self.tiles]
        assert len(self.parts)==651 and self.ids==list(range(1,18351))
        self.centres=np.full((18350,3),np.nan)
        self.zones=0
        self.visited=set()
        self.target=source
        self.graph=graph(source.g)
        self.nodes={n['name']:n for n in source.g['nodes']}
        self.triangles=0
        self.mapped=0
        self.min=np.full(3,np.inf)
        self.max=-self.min
    def check_tiles(self,obj,positions,alltags,indices,mat):
        ids=np.concatenate(alltags).astype(np.int32)-1
        selected=np.unique(ids)
        assert len(selected)==obj['extras']['tile_count']
        assert np.isnan(self.centres[selected]).all()
        assert all(self.tiles[i][2]==obj['name'] for i in selected)
        # Merge material splits, UV seams and flat normals by exact local
        # position and tile id. Every oriented edge must have its reverse.
        points=np.column_stack((positions,ids.astype('<f4')))
        _,reverse=np.unique(points.view('V16').reshape(-1),return_inverse=True)
        triangles=reverse[indices].reshape(-1,3).astype(np.int64)
        k=int(reverse.max())+1
        a=triangles.ravel()
        b=triangles[:,[1,2,0]].ravel()
        assert (a!=b).all() and np.array_equal(np.sort(a*k+b),np.sort(b*k+a))
        xyz=positions@mat[:3,:3].T+mat[:3,3]
        lo=np.full_like(self.centres,np.inf)
        hi=-lo
        np.minimum.at(lo,ids,xyz)
        np.maximum.at(hi,ids,xyz)
        self.centres[selected]=(hi[selected]+lo[selected])*.5
        self.zones+=1
    def stage(self,stage,source):
        points={}
        for node in source.g['nodes']:
            name=node['name']
            obj=self.nodes[name]
            children=[self.target.g['nodes'][j]['name'] for j in obj.get('children',[])]
            assert children==[source.g['nodes'][j]['name'] for j in node.get('children',[])]
            if name!=stage:assert np.array_equal(matrix(node),matrix(obj))
            if 'mesh' not in node:
                assert 'mesh' not in obj
                continue
            assert name not in self.visited
            self.visited.add(name)
            part=self.parts[name]
            extra=obj['extras']
            assert (extra['part_id'],extra['stage'],extra['group_title'],extra['part_title'])==tuple(part[:4])
            assert stage==part[1] and int(part[6])==extra['triangles']
            mat=self.graph[name]
            key=node['mesh'],obj['mesh']
            if key not in points:
                pa=source.g['meshes'][node['mesh']]['primitives']
                pb=self.target.g['meshes'][obj['mesh']]['primitives']
                assert len(pa)==len(pb)
                upto=count=mapped=0
                arrays=[];tags=[];data=[]
                for a,b in zip(pa,pb):
                    p,t,jx=primitive(a,b,source,self.target,'tile_count' in extra)
                    arrays.append(p)
                    if t is not None:
                        tags.append(t)
                        data.append(jx.astype(np.int64)+upto)
                    upto+=len(p)
                    count+=len(jx)//3
                    if 'TANGENT' in b['attributes']:mapped+=len(jx)//3
                xyz=np.concatenate(arrays)
                if tags:self.check_tiles(obj,xyz,tags,np.concatenate(data),mat)
                points[key]=xyz,count,mapped
            pos,count,mapped=points[key]
            assert count==int(part[6])
            self.triangles+=count
            self.mapped+=mapped
            xyz=pos@mat[:3,:3].T+mat[:3,3]
            lo,hi=xyz.min(axis=0),xyz.max(axis=0)
            self.min=np.minimum(lo,self.min)
            self.max=np.maximum(hi,self.max)
            assert np.max(abs(np.r_[lo,hi]-np.asarray(part[7:13],float)))<.000001,name
        print(stage,'verified',len(points),'meshes',flush=True)
    def finish(self):
        assert self.visited==set(self.parts) and self.triangles==10642549 and self.zones==27
        delta=np.linalg.norm(self.centres-self.by_id,axis=1)
        print('Bounds in metres (Z up):',self.min.round(6),self.max.round(6))
        print(len(self.visited),'parts,',self.triangles,'triangles,',self.mapped,'with detail textures')
        print('Watertight TPS: 18,350 ids. Median & maximum centre deltas (mm):',
              round(1000*np.median(delta),6),round(1000*np.max(delta),6),'worst',1+np.argmax(delta))
        assert np.all(delta<.0015)
        assert abs(self.min[2])<.002 and abs(self.max[2]-121)<.002

def validate(file,maps=None):
    with Source(file) as hd:
        assert len(hd.g['meshes'])==247 and len(hd.g['nodes'])==714
        test_motion(hd)
        test_images(hd,maps)
        audit=Audit(hd)
        for stage,path in STAGES.items():
            with Source(BASE/'Components'/(path+'.glb')) as original:
                audit.stage(stage,original)
        audit.finish()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',nargs='?',type=Path,default=BASE/'Starship_F5_HD.glb')
    p.add_argument('--maps',type=Path)
    args=p.parse_args()
    start=time.perf_counter()
    validate(args.file,args.maps)
    print('PASS after %.2f s'%(time.perf_counter()-start))
