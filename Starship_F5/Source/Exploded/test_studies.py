"""Verify all native exploded views against the model's part index."""
from pathlib import Path
import sys,argparse,json
import bpy,numpy as np
from mathutils import Vector,Quaternion
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base.parent)]
from plan import amount,END,HOLD,STUDIES
from build_studies import names,W,H

def scene_check(sc,doc,parts,every):
    bpy.context.window.scene=sc
    sc.frame_set(1)
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    assert sc.name[:3]==doc['code'] and sc.frame_end==300 and sc.frame_start==1
    assert sc.world and sc.render.engine=='CYCLES'
    assert sc.render.fps==30 and sc.unit_settings.scale_length==1.
    assert [sc.render.resolution_x,sc.render.resolution_y]==[W,H]
    assert sc.camera.data.type=='ORTHO' and sc.camera.data.sensor_fit=='HORIZONTAL'
    assert len(doc['framing'])==150
    actual={o['part_id']:o for o in sc.objects if o.type=='MESH'}
    carriers=[o for o in sc.objects if o.get('carrier')]
    assert len(carriers)==sum(len(g['carriers']) for g in doc['groups'])
    assert len(actual)==len(set(o for o in sc.objects if o.type=='MESH'))==doc['objects']
    assert len([o for o in sc.objects if o.type=='LIGHT'])>=5
    lo0=[];hi0=[];hubs=[];raw=[];offsets=[];timing=[]
    guides=[o for o in sc.objects if o.type=='CURVE']
    assert len(guides)==len(doc['guides']),(len(guides),len(doc['guides']))
    tri=0
    deviation=0.
    base=np.array(doc['base'])
    q=Quaternion(doc['basis'])
    rot=np.array(q.to_matrix())
    for j,g in enumerate(doc['groups'],1):
        for k in g['carriers']:
            root=sc.objects[k['name']]
            assert root['layer']==j and root.type=='EMPTY'
            assert sorted(o['part_id'] for o in root.children)==['P%03d'%v for v in sorted(k['ids'])]
            assert np.max(abs(np.array(root.matrix_world.translation)-k['pivot']))<.00001
            for i in k['ids']:
                row=parts[i]
                ob=actual['P%03d'%i]
                assert ob['source_name']==row['name'] and ob.parent==root
                assert not ob.hide_render and not ob.hide_viewport
                ev=ob.evaluated_get(dep)
                assert len(ev.data.loop_triangles)==row['tri']
                assert ev.matrix_world.determinant()>.99
                tri+=len(ev.data.loop_triangles)
                m=np.array(ev.matrix_world,'f')
                coords=np.empty((len(ev.data.vertices),3),dtype='f')
                ev.data.vertices.foreach_get('co',coords.ravel())
                xyz=np.einsum('ij,kj->ki',m[:3,:3],coords)+m[:3,3]
                bound=np.r_[xyz.min(axis=0)+base,xyz.max(axis=0)+base]
                error=np.max(abs(bound-row['bound']))
                assert error<.00125,(ob.name,error)
                deviation=max(error,deviation)
                p=np.einsum('ji,kj->ki',rot,xyz)
                lo0.append(p.min(axis=0))
                hi0.append(p.max(axis=0))
                raw.append(m[:3,3].copy())
                offsets.append(k['delta'])
                timing.append(g['delay'])
                hubs.append(ob)
    assert tri==doc['triangles']==sc['triangles'] and len(hubs)==sc['part_count']
    offsets=np.array(offsets)
    timing=np.array(timing,dtype='i')
    raw=np.array(raw)
    lo0=np.array(lo0)
    hi0=np.array(hi0)
    occupancy=0.
    max_err=0.
    for f in (range(1,301) if every else (1,13,47,75,121,150,186,234,295,300)):
        sc.frame_set(f)
        factors=np.array([amount(f,i) for i in range(4)])
        moves=factors[timing,None]*offsets
        expected=raw+moves
        observed=np.array([tuple(o.matrix_world.translation) for o in hubs])
        e=np.max(np.abs(expected-observed))
        assert e<.00004,(sc.name,f,e,hubs[np.argmax(abs(expected-observed))//3].name)
        max_err=max(max_err,e)
        val=doc['framing'][min(f,301-f)-1]
        world=np.array(sc.camera.matrix_world)
        assert np.max(abs(world[:3,:3]-rot))<.00001
        aim=world[:3,3]-world[:3,2]*135.
        assert np.max(abs(aim-val[:3]))<.00012,(f,aim,val[:3])
        width=sc.camera.data.ortho_scale
        assert abs(width-val[3])<.0001
        shift=(moves-aim)@rot
        outer=np.maximum(abs((lo0+shift).min(axis=0)),abs((hi0+shift).max(axis=0)))
        ratio=max(outer[0],outer[1]*W/H)*2./width
        assert .78<ratio<.915,(sc.name,f,ratio)
        occupancy=max(occupancy,ratio)
        for ob in guides:
            org,a,b=doc['guides'][ob['link_no']-1]
            assert (ob.location-Vector(org)).length<.00002
            keys=ob.data.shape_keys.key_blocks
            for key,d in (('Start',a),('End',b)):
                if key in keys:assert abs(keys[key].value-factors[d[3]])<.000008,(sc.name,f,d,keys[key].value)
                else:assert np.linalg.norm(d[:3])<.00001
    print('%s   %d pieces, %d triangles, %d guide curves, bounds max %.3f mm, pose max %.4f mm, screen fill %.2f%%'%
          (doc['code'],len(actual),tri,len(guides),deviation*1.e3,max_err*1.e3,100.*occupancy),flush=True)

def test(every):
    assert bpy.app.background and len(bpy.data.scenes)==8
    path=Path(bpy.data.filepath)
    assert len(bpy.data.libraries)==0,[(l.name,l.users) for l in bpy.data.libraries]
    assert not [o for o in bpy.data.user_map() if o.library]
    assert not [t for t in bpy.data.texts if t.use_module]
    assert bpy.context.scene.name[:3]=='E01' and bpy.context.scene.frame_current==150
    assert all(len(m.vertices)>0 and m.users for m in bpy.data.meshes)
    parts=names()
    doc=json.loads((path.parent/'Studies.json').read_text(encoding='utf-8'))
    assert len(doc['studies'])==8
    ids=set()
    for i,(sc,d,source) in enumerate(zip(sorted(bpy.data.scenes,key=lambda s:s.name),doc['studies'],STUDIES),1):
        ids.update(v for g in d['groups'] for v in g['ids'])
        assert sc.frame_current==HOLD
        assert len(d['groups'])==len(source['groups'])
        assert d['stem']==source['stem'] and d['base']==source['base'] and d['angle']==source['angle']
        for g,rule in zip(d['groups'],source['groups']):
            assert all(g[k]==v for k,v in rule.items())
        scene_check(sc,d,parts,every)
    assert len(ids)==502 and doc['distinct_objects']==len(ids)
    assert len(bpy.data.meshes)==doc['distinct_meshes']
    print('Native inspection studies PASS  •  %d unique P identifiers  •  %d checked scene frames'%(len(ids),2400 if every else 80),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--every',action='store_true')
    test(p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []).every)
