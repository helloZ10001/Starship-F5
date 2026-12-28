"""Narrow GLB 2.0 reader/writer for the static stage assets and their motion.
The binary payload stays file-backed, including during the final GLB write.
"""
from pathlib import Path
from contextlib import contextmanager
from tempfile import TemporaryFile,NamedTemporaryFile
import json,mmap,hashlib,shutil,struct
import numpy as np

BASE=Path(__file__).resolve().parents[2]
STAGES={'S30':'S30_Ship','HSR':'HSR_Interstage','B12':'B12_SuperHeavy'}
F='<f4'
TYPES={5121:'u1',5123:'<u2',5125:'<u4',5126:F}
NAMES={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}
ARRAY,INDEX=34962,34963

def manifest():
    token=b'id="manifest">'
    with (BASE/'Starship_3D.html').open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
        start=b.find(token)
        if start<0:raise ValueError('Build the inspection page first')
        start+=len(token)
        end=b.find(b'</script>',start)
        return json.loads(b[start:end])

class Source:
    def __init__(self,file):
        self.path=Path(file)
        self.f=self.path.open('rb')
        fmt,version,size,n,tag=struct.unpack('<4sIII4s',self.f.read(20))
        assert fmt==b'glTF' and version==2 and tag==b'JSON' and size==self.path.stat().st_size
        self.g=json.loads(self.f.read(n))
        count,tag=struct.unpack('<I4s',self.f.read(8))
        self.start=self.f.tell()
        assert tag==b'BIN\0' and self.start+count==size
        assert len(self.g['buffers'])==1 and count-3<=self.g['buffers'][0]['byteLength']<=count
    def __enter__(self):return self
    def __exit__(self,*unused):self.f.close()
    def view(self,i):
        v=self.g['bufferViews'][i]
        assert not v['buffer'] and not v.get('byteStride')
        self.f.seek(self.start+v.get('byteOffset',0))
        data=self.f.read(v['byteLength'])
        assert len(data)==v['byteLength']
        return data
    def array(self,i):
        a=self.g['accessors'][i]
        assert not a.get('sparse') and not a.get('normalized')
        t=a['type']
        w=1 if t=='SCALAR' else int(t[-1])
        assert NAMES[w]==t
        v=self.g['bufferViews'][a['bufferView']]
        assert not v['buffer'] and not v.get('byteStride')
        k=a.get('byteOffset',0)
        data_type=np.dtype(TYPES[a['componentType']])
        n=a['count']*w*data_type.itemsize
        assert k+n<=v['byteLength']
        self.f.seek(self.start+v.get('byteOffset',0)+k)
        result=np.frombuffer(self.f.read(n),data_type)
        assert result.size==a['count']*w
        return result if w==1 else result.reshape(-1,w)

class Binary:
    def __init__(self,stream):
        self.file=stream
        self.views={}
        self.accessors={}
        self.g={'asset':{'version':'2.0','generator':'Starship Flight 05 | high detail exchange'},
                'scene':0,'scenes':[],'nodes':[],'meshes':[],'materials':[],'images':[],
                'textures':[],'samplers':[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],
                'animations':[],'accessors':[],'bufferViews':[]}
    def append(self,key,what):
        items=self.g[key]
        tok=len(items)
        items.append(what)
        return tok
    def view(self,data,target=None):
        key=target,len(data),hashlib.sha256(data).digest()
        if key not in self.views:
            offset=self.file.tell()
            assert len(data) and offset%4==0
            info={'buffer':0,'byteOffset':offset,'byteLength':len(data)}
            if target is not None:info['target']=target
            self.file.write(data)
            self.file.write(b'\0'*(-len(data)%4))
            self.views[key]=self.append('bufferViews',info)
        return self.views[key]
    def array(self,values,target=ARRAY,bounds=False):
        a=np.ascontiguousarray(values)
        assert a.ndim in (1,2) and len(a)>0
        if a.dtype.kind=='f':assert np.isfinite(a).all()
        width=a.shape[1] if a.ndim>1 else 1
        fmt=next(k for k,v in TYPES.items() if np.dtype(v)==a.dtype)
        view=self.view(memoryview(a).cast('B'),target)
        key=view,fmt,width,bounds
        if key not in self.accessors:
            info={'bufferView':view,'count':len(a),'componentType':fmt,'type':NAMES[width]}
            if bounds:
                info['min']=a.reshape(-1,width).min(axis=0).tolist()
                info['max']=a.reshape(-1,width).max(axis=0).tolist()
            self.accessors[key]=self.append('accessors',info)
        return self.accessors[key]
    def save(self,path):
        self.g['buffers']=[{'byteLength':self.file.tell()}]
        exts=sorted(set(k for mat in self.g['materials'] for k in mat.get('extensions',{})))
        if exts:self.g['extensionsUsed']=exts
        meta=json.dumps(self.g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
        meta+=b' '*(-len(meta)%4)
        length=self.file.tell()
        self.file.seek(0)
        with NamedTemporaryFile(prefix='HD_',dir=path.parent,delete=False) as f:
            tmp=Path(f.name)
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+length,len(meta),b'JSON'))
            f.write(meta)
            f.write(struct.pack('<I4s',length,b'BIN\0'))
            shutil.copyfileobj(self.file,f,4*1024**2)
            assert f.tell()==28+len(meta)+length
        tmp.replace(path)
        print(path,path.stat().st_size,'bytes',flush=True)

@contextmanager
def build_binary(out):
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryFile(dir=out.parent) as tmp:
        writer=Binary(tmp)
        yield writer
        writer.save(out)
