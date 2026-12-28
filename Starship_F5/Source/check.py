"""Asset audit for a freshly built master and its two portable models.
Run in background mode on the original assembled scene. All tests are read-only.
Use --deep to examine each separate ceramic island and contact between zones.
Use --views after making the PNG gallery. Use --native-only without the GLBs.
"""
import sys,json,argparse,struct,math
from pathlib import Path
from collections import Counter
from itertools import combinations
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import build,render,showroom,thermal_sample,section
from geometry import mark

def near(a,b):
    assert abs(a-b)<.0001,(a,b)

def port(path,n):
    # Check the binary, animation channels, linked meshes and engine counts.
    raw=path.read_bytes()
    magic,version,num,chunk_len,kind=struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and num==len(raw) and kind==b'JSON'
    c=20+chunk_len
    doc=json.loads(raw[20:c])
    size,kind=struct.unpack_from('<I4s',raw,c)
    assert kind==b'BIN\x00' and c+8+size==len(raw)
    assert all('uri' not in b for b in doc['buffers'])
    assert not doc.get('images',[])
    assert len(doc['animations'])==1
    motion=doc['animations'][0]
    assert len(motion['channels'])==n
    def values(i):
        a=doc['accessors'][i]
        dim={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        view=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and view.get('byteStride',dim*4)==dim*4
        off=c+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,dtype='<f4',offset=off,count=a['count']*dim).reshape(-1,dim)
    for ch in motion['channels']:
        sm=motion['samplers'][ch['sampler']]
        t=values(sm['input']).ravel();v=values(sm['output'])
        assert np.all(np.diff(t)>0) and len(t)==len(v) and np.isfinite(v).all()
        near(float(t[-1]),10)
        assert np.allclose(v[0],v[-1],atol=.00001),ch
        target=doc['nodes'][ch['target']['node']]
        if target['name'] in ('S30','HSR'):
            lo,hi=(71,86) if target['name']=='S30' else (69,75.3)
            near(v[:,1].min(),lo);near(v[:,1].max(),hi)
        if ch['target']['path']=='rotation':
            assert np.allclose(np.linalg.norm(v,axis=1),1,atol=.0001)
    roles=Counter(o.get('extras',{}).get('component') for o in doc['nodes'])
    if n==10:
        assert roles['grid']==roles['flap']==4 and roles['engine']==39
        assert roles['ship']==roles['booster']==roles['ring']==1
        assert sum(o.get('extras',{}).get('tile_count',0) for o in doc['nodes'])==bpy.context.scene['Counted TPS elements']
    else:assert roles['petal']==6 and roles['coupon']==1 and roles['layer']==4
    mark('%s  /  %d meshes  /  %d channels  /  10 s'%(path.name,len(doc['meshes']),n))

def hardware(sc,tps):
    for k,count,vac in [('B12',33,0),('S30',6,3)]:
        engines=[o for o in sc.objects[k].children if o.get('component')=='engine']
        assert len(engines)==count and sum(e.get('bell')=='Vacuum' for e in engines)==vac
        assert sorted(o['engine_index'] for o in engines)==list(range(1,count+1))
        assert all(sum('Bell & inner liner' in child.name for child in e.children)==1 for e in engines)
        radii=Counter(round(math.hypot(o.location.x,o.location.y),3) for o in engines)
        assert sorted(radii.values())==([3,10,20] if k=='B12' else [3,3])
    assert sc.objects['S30']['tile_count_model']==tps
    controls=[o for o in sc.objects if o.get('component') in ('grid','flap')]
    for fr,sz,hz,deployed in [(1,71,69,False),(120,86,75.3,False),(166,86,75.3,True),(284,71,69,False),(300,71,69,False)]:
        sc.frame_set(fr)
        for name,z in [('S30',sz),('HSR',hz),('B12',0)]:near(sc.objects[name].matrix_world.translation.z,z)
        for ob in controls:
            grid=ob['component']=='grid'
            theta=24.5 if grid else (45 if ob['fore'] else 32)
            near(math.degrees(ob.rotation_euler[0 if grid else 2]),ob['side']*theta if deployed else 0.)
    sc.frame_set(1)
    test=bpy.data.scenes[thermal_sample.SCENE]
    bpy.context.window.scene=test
    layers=[o for o in test.objects if o.get('component')=='layer']
    center=next(o for o in test.objects if o.get('component')=='coupon')
    assert len(layers)==4 and sum(o.get('component')=='petal' for o in test.objects)==6
    for fr,k,theta in [(1,1,0),(76,0,0),(220,1,-2.04),(300,1,0)]:
        test.frame_set(fr)
        for ob in layers:near(ob.location.z,ob['rest_m']+k*ob['lift_m'])
        near(center.rotation_euler.x,theta)
    test.frame_set(1)
    bpy.context.window.scene=sc
    mark('Motion, clusters and layer poses passed')

def bvh(o):
    m=o.data
    verts=[o.matrix_world@v.co for v in m.vertices]
    return BVHTree.FromPolygons(verts,[p.vertices[:] for p in m.polygons])

def limits(o):
    pts=[o.matrix_world@Vector(u) for u in o.bound_box]
    return [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]

def overlap(a,b):
    return all(t[0]<=u[1] and u[0]<=t[1] for t,u in zip(a,b))

def islands(o,tree):
    bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        bm.faces.index_update()
        assert all(e.is_manifold for e in bm.edges),o.name
        labels=[None]*len(bm.faces)
        index=0
        for f in bm.faces:
            if f.tag:continue
            stack=[f]
            f.tag=True
            while stack:
                x=stack.pop()
                labels[x.index]=index
                for v in x.verts:
                    for q in v.link_faces:
                        if not q.tag:q.tag=True;stack.append(q)
            index+=1
        assert index==o['tile_count'],(o.name,index,o['tile_count'])
        assert not any(labels[i]!=labels[j] for i,j in tree.overlap(tree)),o.name
    finally:bm.free()
    return index

def tiles(sc,total):
    obs=[o for o in sc.objects if o.get('tile_count',0)>0]
    cache={};pieces=Counter()
    for f in (1,133,146,166):
        sc.frame_set(f)
        bounds={o:limits(o) for o in obs}
        def moves(ob):
            return ob.parent.get('component')=='flap'
        for ob in obs:
            if f>1 and not moves(ob):continue
            cache[ob]=bvh(ob)
            if f==1:pieces[ob['zone']]+=islands(ob,cache[ob])
        for a,b in combinations(obs,2):
            if f>1 and not (moves(a) or moves(b)):continue
            if not overlap(bounds[a],bounds[b]):continue
            assert not cache[a].overlap(cache[b]),(f,a.name,b.name)
        mark('TPS zone test at frame %d passed'%f)
    assert sum(pieces.values())==total
    print('Closed tile islands',dict(pieces),flush=True)
    sc.frame_set(1)

def surfaces(sc):
    cache={}
    for ship in ('S30','B12'):
        stations=[o for o in sc.objects[ship].children if o.get('component')=='engine']
        bells=[o for e in stations for o in e.children if 'Bell & inner liner' in o.name or 'Individual engine' in o.name]
        bounds={o:limits(o) for o in bells}
        cache={o:bvh(o) for o in bells}
        for a,b in combinations(bells,2):
            if a.parent==b.parent or not overlap(bounds[a],bounds[b]):continue
            assert not cache[a].overlap(cache[b]),(a.name,b.name)
    mark('Adjacent engine bell test passed')
    for first,second in [('HSR','B12'),('HSR','S30')]:
        group=lambda k:[t for t in sc.objects[k].children_recursive if t.type=='MESH']
        left,right=group(first),group(second)
        bounds={o:limits(o) for o in left+right}
        cache={}
        for a in left:
            for b in right:
                if not overlap(bounds[a],bounds[b]):continue
                for ob in (a,b):
                    if ob not in cache:cache[ob]=bvh(ob)
                assert not cache[a].overlap(cache[b]),(a.name,b.name)
    mark('Stage contact checks passed')

def axial(sc):
    # Sample a central ray and eight off-centre rays on each engine in a
    # separated pose. None should terminate on the outside of the housing.
    sc.frame_set(120)
    dg=bpy.context.evaluated_depsgraph_get()
    stations=[o for o in sc.objects if o.get('component')=='engine']
    total=0
    for e in stations:
        rim=.100 if e['bell']=='Sea level' else .125
        for j in range(9):
            a=j*math.pi/4
            p=e.matrix_world@Vector((rim*math.cos(a) if j else 0,rim*math.sin(a) if j else 0,.003))
            hit,point,normal,face,obj,mx=sc.ray_cast(dg,p,Vector((0,0,1)),distance=4)
            assert hit and obj.parent==e,(e.name,j,obj.name if obj else None)
            mesh=obj.evaluated_get(dg).data
            finish=mesh.materials[mesh.polygons[face].material_index].name
            assert 'Bell & inner liner' in obj.name and finish.startswith('52'),(e.name,j,obj.name,finish)
            total+=1
    sc.frame_set(1)
    mark('%d nozzle sight lines passed'%total)

def audit(args):
    assert bpy.app.background and bpy.data.filepath,'Open the .blend using Blender in background mode.'
    sc=bpy.context.scene
    assert sc.name.startswith('05') and sc.frame_current==1
    root=next(ob for ob in sc.objects if ob.get('component')=='assembly')
    out=Path(bpy.data.filepath).parent
    assert len(bpy.data.scenes)==4
    assert not len(bpy.data.libraries)
    assert not [a for a in bpy.data.images if a.source=='FILE' and a.filepath and not a.packed_file]
    for key in [sc.name,showroom.SCENE,thermal_sample.SCENE,section.SCENE]:
        stage=bpy.data.scenes[key]
        assert stage.camera and stage.render.engine=='CYCLES' and stage.world
        assert stage.unit_settings.system=='METRIC'
        near(stage.unit_settings.scale_length,1.)
    assert len(render.SHOTS)==48
    for i,row in enumerate(render.SHOTS,1):
        cam=bpy.data.objects.get(row[0])
        assert cam and cam.type=='CAMERA' and cam.name.startswith('%02d_'%i),row[0]
        assert (cam['width'],cam['height'],cam['frame'])==(row[4],row[5],row[-1])
        if args.views:
            f=out/'Views'/(row[0]+'.png')
            with f.open('rb') as png:
                header=png.read(24)
                assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:])==row[4:6],f
                png.seek(-12,2)
                assert png.read(12)[4:8]==b'IEND',f
    report=build.check(root,True)
    reference=json.loads((out/'ModelStats.json').read_text(encoding='utf8'))
    for key,val in reference.items():
        assert np.allclose(val,report[key],atol=.00001,rtol=0),(key,val,report[key])
    for mesh in bpy.data.meshes:
        assert len(mesh.polygons) and len(mesh.vertices) and len(mesh.materials),mesh.name
        assert all(m is not None for m in mesh.materials),mesh.name
        area=np.empty(len(mesh.polygons),dtype=np.float32)
        mesh.polygons.foreach_get('area',area)
        assert np.isfinite(area).all() and np.all(area>0),(mesh.name,int((area<=0).sum()))
    mark('Native geometry, dimensions and shot presets passed')
    hardware(sc,report['tps'])
    if not args.native_only:
        port(out/'Starship_F5.glb',10)
        port(out/'TPS_detail.glb',5)
    if args.deep:
        axial(sc)
        tiles(sc,report['tps'])
        surfaces(sc)
    mark('PASS • All selected asset checks complete')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--views',action='store_true')
    parser.add_argument('--native-only',action='store_true')
    parser.add_argument('--deep',action='store_true')
    audit(parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))



