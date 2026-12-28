"""Offline Blender regression checks for the four pad scenes."""
from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *


import json,argparse
from collections import Counter
import skydome,arrival,service

def objs(sc,start):
    return [o for o in sc.objects if o.name.startswith(start)]
def pick(sc,start):
    os=objs(sc,start)
    assert len(os)==1,(sc.name,start,len(os))
    return os[0]

def select(sc,f):
    if bpy.context.scene!=sc:bpy.context.window.scene=sc
    sc.frame_set(f)
    return bpy.context.evaluated_depsgraph_get()

def details(sc,reference,specs,record):
    dep=select(sc,reference)
    assert (sc.frame_start,sc.frame_end,sc.render.fps)==(1,240,30)
    assert sc.unit_settings.scale_length==1 and sc.world and sc.render.engine=='CYCLES'
    assert sc.camera.name==specs[0][0]
    assert len(sc.timeline_markers)==6
    cameras=[o for o in sc.objects if o.type=='CAMERA']
    film=[o for o in cameras if o.get('F5 film')=='B12']
    assert len(specs)==len(cameras)-len(film)
    if film:
        assert sc.name.startswith('15') and len(film)==1
        cam=film[0]
        assert cam.animation_data and cam.animation_data.action
        assert cam.name=='Orbit   /   返场跟拍' and cam.data.lens==59.
        assert cam.data.sensor_fit=='HORIZONTAL' and cam.data.sensor_width==36.
        record['motion_camera']=dict(scene='15',name=cam.name,frames=240,ratio='9:16')
    for name,target,ax,span,w,h,roll,distance,f in specs:
        cam=pick(sc,name)
        assert (w,h,f)==tuple(cam[k] for k in ('width','height','frame'))
        v=cam.matrix_world.inverted()@V(target)
        assert math.hypot(v.x,v.y)<.00024
        assert abs(v.z+distance)<.00024
        assert cam.data.clip_start<distance<cam.data.clip_end
        assert abs(cam.data.sensor_width*distance/cam.data.lens-span)<.001
        record['views'].append(dict(scene=sc.name[:2],name=name,width=w,height=h,frame=f))
    sums=Counter()
    for k,v in [('A01   Catch',2),('A06   Contact',2),('A10   ',4),('M12   ',20),('M01   ',6),
                ('T08   ',24),('C05   ',1),('T22   ',1),('B12 QD   /   Slide',1),('S30 QD   /   Slide',1)]:
        assert len(objs(sc,k))==v,(k,len(objs(sc,k)),v)
    launch=sc.name[:2] in ('12','14')
    first=next(c for c in sc.collection.children if c.name.startswith('01   /'))
    for k,v in [('engine',39 if launch else 33),('ship',int(launch)),('booster',1),
               ('ring',int(launch)),('grid',4),('flap',4 if launch else 0)]:
        a=sum(o.get('component','')==k for o in first.all_objects)
        assert a==v,(k,a,v)
    assert len([o for o in sc.objects if o.type=='LIGHT'])>=1
    for ob in sc.objects:
        if ob.type!='MESH':continue
        ev=ob.evaluated_get(dep)
        assert np.isfinite(np.asarray(ev.matrix_world)).all() and ev.matrix_world.determinant()>0,ob.name
        assert len(ev.data.vertices)>0 and len(ev.data.polygons)>0,ob.name
        sums['mesh_instances']+=1
        sums['base_triangles']+=len(ob.data.loop_triangles)
        sums['evaluated_triangles']+=len(ev.data.loop_triangles)
        if ob.name in first.all_objects:
            sums['vehicle_meshes']+=1
            sums['vehicle_triangles']+=len(ev.data.loop_triangles)
    if launch and not args.preview:
        assert sums['vehicle_meshes']==651 and sums['vehicle_triangles']==10642549,sums
    stats=dict(frame=reference,objects=len(sc.objects),cameras=len(cameras),**sums)
    record['scenes'][sc.name]=stats
    print(sc.name,stats,flush=True)

def motion(sc,is_return):
    # Invariant checks on every frame, including non-linear interpolation.
    hinge=pick(sc,'C   /   Traveling carriage')
    cable=pick(sc,'C05   Hoist')
    qd1=pick(sc,'S30 QD   /   Slide')
    qd2=pick(sc,'B12 QD   /   Slide')
    bridge=pick(sc,'S30 QD   /   Sweep')
    left,right=map(lambda s:pick(sc,'Arm '+s+'   /   Yaw'),('L','R'))
    axes=objs(sc,'Ram   /   Rod axis')+objs(sc,'Ram   /   Barrel axis')
    assert len(axes)==4
    if is_return:body=pick(sc,'B12   /   Approach')
    initial=select(sc,1)
    start=qd1.location.copy()
    lengths=[];gap=[]
    for fr in range(1,241):
        dep=select(sc,fr)
        # The free cable span ends at the same guide throughout the lift.
        low=(cable.matrix_world@P(0.,0.,-1.)).z
        assert abs(low-hinge.matrix_world.translation.z+.303)<.000046,(fr,low)
        assert abs(left.rotation_euler.z+right.rotation_euler.z)<.000008
        if not is_return:
            if fr in (1,240):
                assert (qd1.location-start).length<.00002 and abs(qd2.location.y-5.361)<.00001
            if 105<=fr<=116:
                assert abs((qd1.location-start).length-1.636)<.00003
                assert abs(qd2.location.y-6.152)<.00001
                assert abs(bridge.rotation_euler.z-service.QPARK)<.000005
        else:
            clearance=body.matrix_world.translation.z+CONTACT-hinge.matrix_world.translation.z
            gap.append(clearance)
            if fr>=132:assert abs(clearance)<.000027
            if fr>=105:assert abs(right.rotation_euler.z)<.000006
        for src in axes:
            ob=src.evaluated_get(dep)
            target=src.constraints[0].target.evaluated_get(dep)
            unit_z=(ob.matrix_world.to_3x3()@Z).normalized()
            diff=target.matrix_world.translation-ob.matrix_world.translation
            lengths.append(diff.length)
            assert (diff.normalized()-unit_z).length<.000006,(src.name,fr)
    assert min(lengths)>8.7 and max(lengths)<15.179
    if is_return:assert abs(gap[0]-8.65)<.00005 and np.max(np.diff(gap))<.000023
    print(sc.name,'240 carriage samples, ram span',round(min(lengths),5),round(max(lengths),5),flush=True)

def fx(sc):
    flames=objs(sc,'F01   ');steam=objs(sc,'F05   ');soot=objs(sc,'F06   ')
    assert (len(flames),len(steam),len(soot))==(3,17,6)
    assert sorted(o.parent.get('engine_index',0) for o in flames)==[1,2,3]
    assert len({q.animation_data.action for q in steam+soot})==len(steam+soot)
    for f in [1,73,132,136,172,240]:
        dep=select(sc,f)
        assert len({tuple(o.location) for o in steam+soot})==len(steam+soot)
        for o in flames:
            assert o.hide_render==(f>=136), (f,o.name)
            assert abs((o.matrix_world.translation-o.parent.matrix_world.translation).length-.043)<.00004
        assert all((o.data.energy>0)==(f<136) for o in objs(sc,'F04   '))
    mark('FX tracks and three nozzle roots OK')

def validate(args):
    assert bpy.app.background
    ss=sorted(bpy.data.scenes,key=lambda x:x.name)
    assert [s.name[:2] for s in ss]==['12','13','14','15']
    assert bpy.context.scene==ss[0] and bpy.context.scene.frame_current==1
    assert len(bpy.data.libraries)==0
    assert not [x for x in bpy.data.images if x.source=='FILE' and x.filepath and not x.packed_file]
    assert any(t.name.startswith('00    START') for t in bpy.data.texts)
    for m in bpy.data.meshes:
        coords=np.empty(len(m.vertices)*3,dtype='f')
        m.vertices.foreach_get('co',coords)
        assert np.isfinite(coords).all() and m.users and len(m.polygons),m.name
    record=dict(units='metres',scenes={},views=[],unique_meshes=len(bpy.data.meshes),
                materials=len(bpy.data.materials),fps=30)
    for sc,specs in zip(ss,skydome.SHOTS+[arrival.IMAGES]):
        assert sc.frame_current==specs[0][-1]
        details(sc,specs[0][-1],specs,record)
    view_names=[cam['name'] for cam in record['views']]
    assert view_names==list(json.loads((HERE/'gallery.json').read_text(encoding='utf-8')))
    a,b,dusk,lit=ss
    for s,other in ((a,dusk),(b,lit)):
        assert all(o.name in other.objects for o in s.objects if o.type=='MESH' and not o.name.startswith(('L01','L02','L03')))
    originals={o.data for o in a.objects if o.type=='MESH'}
    assert all(o.data in originals for o in b.objects if o.type=='MESH' and not o.name.startswith(('L01','L02','L03')))
    assert any(slot.link=='OBJECT' for ob in b.objects if ob.name.startswith('R • ') for slot in ob.material_slots) or args.light
    assert not any(o.name.startswith('F0') for o in b.objects)
    fx(lit)
    motion(a,False);motion(b,True)
    if args.out:
        args.out.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    mark('4 scenes, %d cameras, %d meshes, %d materials verified'%(len(view_names),record['unique_meshes'],record['materials']))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preview',action='store_true')
    p.add_argument('--light',action='store_true')
    p.add_argument('--out',type=Path)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    validate(args)
