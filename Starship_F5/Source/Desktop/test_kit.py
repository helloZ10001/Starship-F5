"""Read the distributed 3MF and STL files independently. No package rewrites."""
from build_kit import *
from xml.parsers import expat
import zipfile
from meshes import CORE

class Reader:
    def __init__(self,source):
        self.source=source
        self.names={}
        self.items=[]
        self.counts={}
        self.model=False
    def start(self,el,att):
        tag=el.removeprefix(CORE+' ')
        if tag=='model':
            assert att['unit']=='millimeter'
            self.model=True
        if tag=='object':
            assert att['type']=='model'
            name=att['name'];idx=int(att['id'])
            assert idx>0 and idx not in self.names and name not in self.counts
            self.names[idx]=name;self.name=name
            p,f=self.source[name]
            self.p=np.empty_like(p);self.f=np.empty_like(f)
            self.i=0;self.j=0
        if tag=='vertex':
            self.p[self.i]=(att['x'],att['y'],att['z']);self.i+=1
        if tag=='triangle':
            self.f[self.j]=(att['v1'],att['v2'],att['v3']);self.j+=1
        if tag=='item':
            pose=np.eye(4)
            pose[:3,:]=np.fromstring(att['transform'],sep=' ').reshape(4,3).T
            assert np.max(np.abs(pose[:3,:3].T@pose[:3,:3]-np.eye(3)))<1.e-10
            assert np.linalg.det(pose[:3,:3])>.999999
            self.items.append((self.names[int(att['objectid'])],pose))
    def end(self,el):
        if el==CORE+' object':
            p,f=self.source[self.name]
            assert len(p)==self.i and len(f)==self.j
            assert np.array_equal(self.p,p) and np.array_equal(self.f,f),self.name
            self.counts[self.name]=(self.i,self.j)
            del self.p,self.f
    def read(self,filename):
        parser=expat.ParserCreate(namespace_separator=' ')
        parser.StartElementHandler=self.start
        parser.EndElementHandler=self.end
        with zipfile.ZipFile(filename) as archive:
            assert sorted(archive.namelist())==['3D/3dmodel.model','[Content_Types].xml','_rels/.rels']
            for path in ('[Content_Types].xml','_rels/.rels'):
                expat.ParserCreate().Parse(archive.read(path),True)
            with archive.open('3D/3dmodel.model') as fp:parser.ParseFile(fp)
        assert self.model and set(self.names.values())=={n for n,p in self.items}
        return self.items

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--out',type=Path,default=TOP/'Desktop_1-200')
    root=args.parse_args().out.resolve()
    meta=json.loads((root/'Layout.json').read_bytes())
    assert meta['scale']==200 and meta['unit']=='mm' and len(meta['parts'])==14
    stack='Assembly_1-200.3mf'
    assert set(meta['positions'])==set(BED)|{stack,'Fit'}
    data={};solids={};layout={}
    for i,name in NAME.items():
        assert meta['parts'][name]==path_for(i)
        p,f=read_stl(root/path_for(i))
        assert p[:,2].min()==0 and p[:,2].max()<=180.
        data[name]=(p,f)
        m=assert_solid(recover(p,f),name)
        assert m.genus()=={3:144,6:84}.get(i,0)
        solids[name]=m
    for file,poses in meta['positions'].items():
        if file=='Fit':
            layout[file]=[(name,np.array(t)) for name,t in poses]
            continue
        items=Reader(data).read(root/file)
        assert len(items)==len(poses)
        for (name,pose),(expected,t) in zip(items,poses):
            assert name==expected and np.allclose(pose,t,atol=1e-10,rtol=0.)
        say('3MF matches STL',file,len(items),'instances')
        layout[file]=items
        if file!=stack:
            bounds=[]
            assert [n for n,p in items]==[NAME[k] for k,x,y in BED[file]]
            for n,m in items:
                v=apply(m,data[n][0])
                lo,hi=v.min(axis=0),v.max(axis=0)
                assert min(lo)>=-1.e-6 and max(hi)<=180. and abs(lo[2])<1.e-6
                for a,b in bounds:assert max(np.maximum(a[:2]-hi[:2],lo[:2]-b[:2]))>4.
                bounds.append((lo,hi))
    assert sorted(n for n,p in layout[stack])==sorted(n for b in BED if b.startswith('Plates/') for n,t in layout[b])
    test_world(solids,layout)
    say('PASS  14 STL  5 3MF  14 assembled pieces  4 samples for the test fit')
if __name__=='__main__':main()
