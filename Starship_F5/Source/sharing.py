"""Re-use byte-identical vertex/index buffers produced by applied modifiers.
This pass changes no vertex values. It only accepts static local GLBs emitted
by components.py. Distinct object names and node transforms are preserved.
"""
import json,struct
from pathlib import Path

def repack(path):
    path=Path(path)
    with path.open('rb') as f:
        header=f.read(20)
        doc=json.loads(f.read(struct.unpack_from('<I',header,12)[0]))
        if doc.get('images') or doc.get('skins') or doc.get('animations') or doc.get('extensionsUsed'):return
        buf=memoryview(f.read())[8:]
    assert len(doc['buffers'])==1 and not any('sparse' in a for a in doc['accessors'])
    def key(d):return json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False)
    def items(entries,getkey):
        unique=[];mapping=[];lookup={}
        for item in entries:
            k=getkey(item)
            if k not in lookup:lookup[k]=len(unique);unique.append(item)
            mapping.append(lookup[k])
        return unique,mapping
    def data(view):
        start=view.get('byteOffset',0)
        return buf[start:start+view['byteLength']]
    def descriptor(view):
        return key({k:v for k,v in view.items() if k!='byteOffset'}),data(view)
    views,vm=items(doc['bufferViews'],descriptor)
    if len(views)==len(doc['bufferViews']):return
    for a in doc['accessors']:a['bufferView']=vm[a['bufferView']]
    doc['accessors'],am=items(doc['accessors'],key)
    for m in doc['meshes']:
        for p in m['primitives']:
            assert not p.get('targets') and not p.get('extensions')
            p['indices']=am[p['indices']]
            p['attributes']={k:am[v] for k,v in p['attributes'].items()}
    doc['meshes'],mm=items(doc['meshes'],key)
    for n in doc['nodes']:
        if 'mesh' in n:n['mesh']=mm[n['mesh']]
    blocks=[];size=0
    for v in views:
        blocks.append(data(v))
        v['byteOffset']=size
        size+=v['byteLength']
        pad=(-size)%4
        if pad:blocks.append(b'\0'*pad);size+=pad
    doc['buffers'][0]['byteLength']=size
    doc['bufferViews']=views
    metadata=key(doc).encode('utf8')
    metadata+=b' '*((-len(metadata))%4)
    temp=path.with_suffix('.tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(metadata)+size,len(metadata),b'JSON'))
        f.write(metadata)
        f.write(struct.pack('<I4s',size,b'BIN\0'))
        for block in blocks:f.write(block)
    temp.replace(path)

