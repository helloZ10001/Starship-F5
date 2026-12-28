"""Assemble a self-contained, opt-in Blender Text Editor script.
Project-specific labels are emitted as ordinary, inspectable Python literals.
No runtime files, install steps or executable data blobs are required.
"""
from pathlib import Path
import csv,argparse,json,itertools
here=Path(__file__).resolve().parent
root=here.parents[1]

def read(name):
    with (root/name).open('r',encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        next(rows)
        return list(rows)

def emit(name,items):
    return name+'=(\n'+''.join('    '+repr(row)+',\n' for row in items)+')\n'

def catalogue():
    groups={}
    parts=[]
    for i,r in enumerate(read('Parts_index.csv'),1):
        assert r[0]=='P%03d'%i
        key=(r[1],r[2])
        k=groups.setdefault(key,len(groups))
        low,high=map(float,r[7:10]),map(float,r[10:13])
        dims=tuple(round(b-a,4) for a,b in zip(low,high))
        parts.append((r[0],k,r[3],r[4],int(r[6]),dims))
    assert len(parts)==651 and len(groups)==72
    tiles=read('Tile_index.csv')
    assert len(tiles)==18350 and all(int(row[0])==i for i,row in enumerate(tiles,1))
    zones=[]
    for name,batch in itertools.groupby(tiles,lambda r:r[2]):
        rows=list(batch)
        assert all(int(row[3])==i for i,row in enumerate(rows,1))
        counts=tuple((int(k),sum(1 for j in v)) for k,v in itertools.groupby(rows,lambda r:r[7]))
        zones.append((name,int(rows[0][0]),int(rows[-1][0]),counts))
    assert len(zones)==27 and len({z[0] for z in zones})==27
    shots=[]
    for n,(name,title) in enumerate(json.loads((here.parent/'Viewer/gallery.json').read_text(encoding='utf-8')),1):
        assert name.startswith('%02d_'%n)
        scene=6 if n in [25,26,27,28,46,47] else 7 if 29<=n<=32 else 8 if 37<=n<=40 else 5
        shots.append((n,name,scene,title))
    assert len(shots)==48
    return '\n'.join(emit(k,a) for k,a in [('GROUPS',list(groups)),('PARTS',parts),('ZONES',zones),('SHOTS',shots)])

def stamp(file):
    source=(here/'panel.py').read_text(encoding='utf-8')
    token='# EMBED_CATALOGUE'
    assert source.count(token)==1
    body=source.replace(token,catalogue())
    compile(body,str(file),'exec')
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(body,encoding='utf-8',newline='\n')
    print('Created',file,file.stat().st_size,'bytes')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=root/'星舰导航.py')
    args=p.parse_args()
    stamp(args.out)
