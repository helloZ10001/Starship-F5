"""Binary STL, indexed solid validation, and 3MF Core writer. Units are mm."""
from pathlib import Path
import struct, zipfile
from xml.sax.saxutils import escape,quoteattr
import numpy as np

RECORD=np.dtype([('normal','<f4',3),('position','<f4',(3,3)),('color','<u2')])
assert RECORD.itemsize==50
CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
CT='''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml" />
</Types>'''
REL='''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="primary" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" />
</Relationships>'''

def translation(x=0.,y=0.,z=0.):
    m=np.eye(4)
    m[:3,3]=[x,y,z]
    return m

def rotation(angle,axis):
    a,b=np.cos(angle),np.sin(angle)
    m=np.eye(4);i=(axis+1)%3;j=(axis+2)%3
    m[i,i]=a;m[j,j]=a;m[i,j]=-b;m[j,i]=b
    return m

def apply(m,v):
    return v@m[:3,:3].T+m[:3,3]

def coordinates(m):
    data=m.to_mesh64()
    return (np.array(data.vert_properties[:,:3],dtype='<f4',order='C'),
            np.array(data.tri_verts,dtype='<i4',order='C'))

def face_data(p,f):
    a,b,c=(p[f[:,i]].astype(float) for i in range(3))
    n=np.cross(b-a,c-a)
    volume=np.einsum('ij,ij->',a,n)/6.
    length=np.linalg.norm(n,axis=1)
    if np.any(length==0):
        raise ValueError(('zero area',np.count_nonzero(length==0),a[length==0][:2]))
    return n/length[:,None],volume,length.sum()*.5

def audit(p,f,label):
    assert len(f)>3 and len(f)%2==0,label
    assert p.shape[1]==f.shape[1]==3 and np.isfinite(p).all(),label
    assert np.max(f)<len(p) and np.min(f)>=0,label
    # A closed triangulated oriented surface uses each edge once in each direction.
    a=f.reshape(-1).astype('i8')
    b=f[:,[1,2,0]].reshape(-1).astype('i8')
    e=a*len(p)+b
    if np.any(a==b):raise ValueError((label,'welded end points',np.count_nonzero(a==b)))
    e.sort()
    if np.any(e[1:]==e[:-1]):
        raise ValueError((label,'multiply used directed edges',np.count_nonzero(e[1:]==e[:-1])))
    if not np.array_equal(e,np.sort(b*len(p)+a)):raise ValueError(label+' open edges or inconsistent winding')
    del a,b,e
    normals,volume,area=face_data(p,f)
    assert volume>0. and area>0.,label
    return normals,float(volume),float(area)

def save_stl(out,p,f):
    out=Path(out)
    n,vol,area=face_data(p,f)
    assert vol>0,out
    record=np.empty(len(f),RECORD)
    record['normal']=n;record['position']=p[f];record['color']=0
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open('wb') as h:
        h.write(struct.pack('<80sI',('Starship F5 | 1:200 | mm | '+out.stem).encode('ascii'),len(f)))
        record.tofile(h)
    return vol,area

def read_stl(fn,check=True):
    fn=Path(fn)
    with fn.open('rb') as fp:
        label,length=struct.unpack('<80sI',fp.read(84))
        assert fn.stat().st_size==84+50*length,fn
        rows=np.fromfile(fp,dtype=RECORD,count=length)
    points=np.ascontiguousarray(rows['position'].reshape((-1,3)))
    # Unique by exact stored float32 triples. Normalize both signs of zero.
    points[points==0]=0
    v,ix=np.unique(points.view('V12').ravel(),return_inverse=True)
    p=v.view('<f4').reshape((-1,3))
    f=ix.reshape((-1,3)).astype('<i4')
    if check:
        n,vol,area=audit(p,f,fn.name)
        assert np.max(abs(n-rows['normal']))<1.e-6,fn
    return p,f

def solids_out(out,title,geometry,placements):
    """Place reusable single-material Core meshes using row-vector 3MF transforms."""
    out=Path(out)
    out.parent.mkdir(exist_ok=True,parents=True)
    ids={name:i+1 for i,name in enumerate(dict.fromkeys(n for n,m in placements))}
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('[Content_Types].xml',CT)
        z.writestr('_rels/.rels',REL)
        with z.open('3D/3dmodel.model','w') as dst:
            def put(s):dst.write(s.encode('UTF-8'))
            put('<?xml version="1.0" encoding="UTF-8"?>\n')
            put('<model unit="millimeter" xml:lang="en-US" xmlns="'+CORE+'">\n')
            put('<metadata name="Title">'+escape(title)+'</metadata>\n')
            put('<metadata name="Description">Starship Flight 5 / S30 + B12 / 1:200 solid display kit</metadata>\n<resources>\n')
            for name,id_ in ids.items():
                p,f=geometry[name]
                put('<object id="%d" type="model" name=%s><mesh><vertices>\n'%(id_,quoteattr(name)))
                for i in range(0,len(p),16384):
                    put(''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>'%tuple(v) for v in p[i:i+16384].tolist()))
                put('</vertices>\n<triangles>\n')
                for i in range(0,len(f),16384):
                    put(''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in f[i:i+16384].tolist()))
                put('</triangles></mesh></object>\n')
            put('</resources>\n<build>\n')
            for name,m in placements:
                mat=' '.join('%.17g'%(x if abs(x)>1.e-12 else 0.) for x in m[:3,:].T.ravel())
                put('<item objectid="%d" transform="%s"/>\n'%(ids[name],mat))
            put('</build>\n</model>')
