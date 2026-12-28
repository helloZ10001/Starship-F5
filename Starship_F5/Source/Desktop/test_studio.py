"""Check the assembled 1:200 photography rig against the actual exported solids."""
import bpy,os,sys,json
from pathlib import Path
import numpy as np
from mathutils import Matrix,Vector
def main():
    folder=Path(__file__).resolve().parent
    sys.path.insert(0,str(folder))
    from meshes import read_stl
    root=folder.parents[1]/'Desktop_1-200'
    if '--' in sys.argv:root=Path(sys.argv[sys.argv.index('--')+1])
    meta=json.loads((root/'Layout.json').read_bytes())
    scenes=sorted(list(bpy.data.scenes),key=lambda x:x.name)
    assert len(scenes)==3
    sc=scenes[0];bpy.context.window.scene=sc
    assert sc.camera.name.startswith('0') and sc.frame_current==1
    assert len([o for o in sc.objects if 'Part' in o])==14
    assert len([o for o in scenes[1].objects if o.type=='MESH' and o.data.name.startswith('1-200')])==4
    assert len([o for o in scenes[2].objects if o.type=='MESH' and o.data.name.startswith('1-200')])==2
    data={m.name.split('/   ')[-1]:m for m in bpy.data.meshes if m.name.startswith('1-200')}
    assert len(data)==14
    for name,f in meta['parts'].items():
        p,t=read_stl(root/f,False)
        m=data[name]
        assert len(p)==len(m.vertices) and len(t)==len(m.polygons)
        v=np.empty_like(p);ix=np.empty_like(t)
        m.vertices.foreach_get('co',v.ravel())
        m.loops.foreach_get('vertex_index',ix.ravel())
        assert np.max(abs(v.astype(float)*1000.-p))<3.e-5,name
        assert np.array_equal(ix,t),name
    print('Vertex and index check passed for all 14 unique STL files',flush=True)
    objects=sorted([o for o in sc.objects if 'Part' in o],key=lambda o: (o['Part'],float(o.name.rsplit(' ',1)[-1]) if o['Part']==6 else 0))
    def pose(o):
        m=np.array(o.matrix_world)
        m[:3,3]*=1000.;return m
    for f in [1,320]:
        sc.frame_set(f)
        for o,(name,m) in zip(objects,meta['positions']['Assembly_1-200.3mf']):
            assert o['STL']==name+'.stl'
            assert np.max(abs(pose(o)-np.array(m)))<.0001,(f,o.name,pose(o),m)
    print('STL registration, initial and final poses agree with 3MF',flush=True)
    for sc,items in ((scenes[0],objects),(scenes[1],[o for o in scenes[1].objects if o.type=='MESH' and o.data.name.startswith('1-200')])):
        bpy.context.window.scene=sc
        limits=[]
        corners={o:np.array([list(c)+[1] for c in o.bound_box]).T for o in items}
        for f in range(sc.frame_start,sc.frame_end+1):
            sc.frame_set(f)
            p=np.array(sc.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),
                       x=sc.render.resolution_x,y=sc.render.resolution_y)@sc.camera.matrix_world.inverted())
            world=np.hstack([np.array(o.matrix_world)@corners[o] for o in items])
            assert np.min(world[2])>=-.00001,(sc.name,f,np.min(world[2]))
            ndc=p@world
            assert ndc[3].min()>0.
            uv=ndc[:2]/ndc[3]
            limits.append(np.max(np.abs(uv)))
        print('Maximum projected box',sc.name,int(np.argmax(limits))+1,round(float(max(limits)),5),flush=True)
        assert max(limits)<.999,sc.name
    print('PASS  3 studio scenes and 450 animation frames',flush=True)
if __name__=='__main__':main()
