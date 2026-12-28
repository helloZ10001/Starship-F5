"""Create one high-detail, animated, self-contained GLB in metres.

Prerequisites: Components, Starship_F5.glb and Starship_3D.html. The latter
supplies the audited 651 part labels and the evaluated 18,350 tile mapping.
Motion is copied from the 300-sample assembly. No mesh decimation or Draco
decoder is involved. Run fields.py first to synthesize the embedded maps.
"""
import argparse,base64,gzip,time
from copy import deepcopy
from pathlib import Path
import numpy as np
from binary import BASE,STAGES,ARRAY,INDEX,Source,build_binary,manifest
from mapping import Library,finish,decode,project

def mesh_data(writer,source,library,mesh,node,part):
    output={'name':mesh['name'],'primitives':[]}
    labels=None
    cursor=0
    if part.get('tags'):
        labels=np.frombuffer(gzip.decompress(base64.b64decode(part['tags'])),'<u2')
        assert np.unique(labels).size==node['extras']['tile_count']
    count=0
    for prim in mesh['primitives']:
        base=source.g['materials'][prim['material']]
        surface,radial=finish(node['name'],base)
        pos,nor,ix,tags,interval=decode(source,prim,None if labels is None else labels[cursor:])
        cursor+=len(pos)
        attrs={}
        if surface:
            pos,nor,ix,tags,uv,t=project(pos,nor,ix,tags,interval,surface,radial)
            attrs['TEXCOORD_0']=writer.array(uv)
            attrs['TANGENT']=writer.array(t)
        attrs['POSITION']=writer.array(pos,ARRAY,True)
        attrs['NORMAL']=writer.array(nor)
        if tags is not None:attrs['_TPS_ID']=writer.array(tags)
        component='<u2' if len(pos)<=65535 else '<u4'
        indices=writer.array(ix.astype(component),INDEX)
        mat=library.material(base,surface)
        output['primitives'].append({'indices':indices,'attributes':attrs,'material':mat})
        count+=len(ix)//3
    if labels is not None:assert cursor==len(labels)
    assert count==part['tri'],(part['id'],count,part['tri'])
    return writer.append('meshes',output)

def add_stage(writer,source,library,parts,groups,reference,stage):
    g=source.g
    offset=len(writer.g['nodes'])
    meshes={}
    total=0
    for raw in g['nodes']:
        node=deepcopy(raw)
        if 'children' in raw:node['children']=[offset+j for j in raw['children']]
        if raw['name']==stage:
            origin=reference[stage]
            assert not {'matrix','translation','scale','rotation'}.intersection(raw)
            node.update({k:origin[k] for k in ('translation','scale','rotation') if k in origin})
        if 'mesh' in raw:
            part=parts[raw['name']]
            assert part['stage']==stage
            group=groups[part['group']]
            node.setdefault('extras',{}).update(part_id=part['id'],part_title=part['title'],
                stage=stage,group_id=part['group'],group_title=group['label'],triangles=part['tri'])
            m=raw['mesh']
            if m not in meshes:
                meshes[m]=mesh_data(writer,source,library,g['meshes'][m],raw,part)
            else:assert not part.get('tags')
            node['mesh']=meshes[m]
            total+=part['tri']
        writer.append('nodes',node)
    assert len(meshes)==len(g['meshes'])
    top=g['scenes'][g.get('scene',0)]['nodes']
    assert len(top)==1 and g['nodes'][top[0]]['name']==stage
    print(stage,len(g['nodes']),'nodes',len(meshes),'meshes',total,'triangles',flush=True)
    return offset+top[0]

def move(writer,light):
    g=light.g
    nodes={v['name']:i for i,v in enumerate(writer.g['nodes'])}
    assert len(nodes)==len(writer.g['nodes'])
    assert len(g['animations'])==1
    motion=deepcopy(g['animations'][0])
    assert len(motion['channels'])==10
    for c in motion['channels']:
        target=c['target']
        target['node']=nodes[g['nodes'][target['node']]['name']]
    for s in motion['samplers']:
        s['input']=writer.array(light.array(s['input']),None,True)
        s['output']=writer.array(light.array(s['output']),None)
    writer.append('animations',motion)

def assemble(out,maps):
    info=manifest()
    parts={p['name']:p for p in info['parts']}
    groups={g['group']:g for g in info['groups']}
    assert len(parts)==651 and len(groups)==72
    with Source(BASE/'Starship_F5.glb') as light,build_binary(out) as writer:
        base=light.g
        reference={n['name']:n for n in base['nodes']}
        scene=base['scenes'][base.get('scene',0)]
        root=deepcopy(base['nodes'][scene['nodes'][0]])
        library=Library(writer,maps,base)
        stages={}
        for stage,filename in STAGES.items():
            with Source(BASE/'Components'/(filename+'.glb')) as source:
                stages[stage]=add_stage(writer,source,library,parts,groups,reference,stage)
        root['children']=[stages[base['nodes'][j]['name']] for j in root['children']]
        root['extras'].update(model='2024-10-13 | S30 + B12',length_unit='metre',
                              indexed_parts=len(parts),thermal_tiles=18350,mesh_triangles=10642549)
        writer.append('scenes',{'name':scene['name']+'   •   HD','nodes':[writer.append('nodes',root)]})
        move(writer,light)
        assert len(writer.g['images'])==18 and len(writer.g['meshes'])==247
        print(' / '.join(str(len(v))+' '+k for k,v in writer.g.items() if isinstance(v,list)),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('maps',type=Path,help='directory populated by fields.py')
    p.add_argument('--out',type=Path,default=BASE/'Starship_F5_HD.glb')
    args=p.parse_args()
    assert args.out.resolve() not in {q.resolve() for q in BASE.rglob('*.glb') if q.name!='Starship_F5_HD.glb'}
    start=time.perf_counter()
    assemble(args.out,args.maps)
    print('Done after %.2f s'%(time.perf_counter()-start))
if __name__=='__main__':main()
