"""Audit the native flight project, part identities, poses and framing in Blender."""
from pathlib import Path
import sys,csv,json,itertools,math
import numpy as np
import bpy
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent)]
from geometry import mark,Z
import shots,air

def neutral(ob):
    if ob.get('component') in ('ship','booster','ring'):
        return Matrix.Translation((0,0,ob['datum_m']))
    basis=ob.matrix_basis.copy()
    if ob.get('component')=='flap':
        assert max(abs(ob.rotation_euler[i]) for i in (0,1))<1.e-6
        basis=Matrix.Translation(ob.location)
    return neutral(ob.parent)@ob.matrix_parent_inverse@basis

def points(m,v):
    m=np.asarray(m,'f')
    return np.einsum('ij,kj->ki',m[:3,:3],v)+m[:3,3]

def geometry(sc,k,info,quality):
    anchors={}
    objects={o['P_id']:o for o in sc.objects if 'P_id' in o}
    ids={i for i,r in info.items() if not k or r[1]=='S30'}
    assert ids==objects.keys(),(ids-objects.keys(),objects.keys()-ids)
    assert len(ids)==len([o for o in sc.objects if 'P_id' in o])
    assert all(ob.type!='MESH' or ob.get('flight_fx') or 'P_id' in ob for ob in sc.objects)
    assert len([o for o in sc.objects if o.get('component')=='engine'])==(6 if k else 39)
    deps=bpy.context.evaluated_depsgraph_get()
    cache={};tris=0
    dirs=list(itertools.product([-1,0,1],repeat=3))[14:]
    for i,ob in objects.items():
        assert not ob.hide_render and ob.type=='MESH' and not ob.constraints
        anchor=ob
        while anchor.get('component') not in ('ship','booster','ring','flap'):
            anchor=anchor.parent
        r=info[i]
        m=ob.evaluated_get(deps).data
        assert int(r[6])==len(m.loop_triangles),(i,r[6],len(m.loop_triangles))
        tris+=int(r[6])
        # Evaluate every distinct local mesh. Check each placement against
        # the reference AABB. Pose bounds below use directional support samples.
        key=(ob.data.name,len(m.vertices),len(m.loop_triangles))
        if key not in cache:
            coords=np.empty((len(m.vertices),3),'f')
            m.vertices.foreach_get('co',coords.ravel())
            assert np.all(np.isfinite(coords))
            if quality:
                v=[]
                for d in dirs:
                    dst=np.einsum('ki,i->k',coords,np.asarray(d,'f'))
                    v.extend((int(np.argmin(dst)),int(np.argmax(dst))))
                support=coords[sorted(set(v))]
            else:support=np.asarray(ob.bound_box,'f')
            cache[key]=(coords,support)
        v,sup=cache[key]
        pristine=points(neutral(ob),v)
        box=np.r_[pristine.min(axis=0),pristine.max(axis=0)]
        ref=np.asarray(r[7:13],'f')
        assert np.max(abs(box-ref))<.00121,(i,ob.name,box,ref)
        to_local=anchor.matrix_world.inverted()@ob.matrix_world
        anchors.setdefault(anchor,[]).append(points(to_local,sup))
    mark('%d  %d meshes  %d evaluated triangles  %d unique data'%(k+16,len(ids),tris,len(cache)))
    return {a:np.concatenate(l) for a,l in anchors.items()}

def poses(sc,k,anchors,draft):
    cams=sorted([o for o in sc.objects if o.type=='CAMERA'],key=lambda c:c.name)
    assert len(cams)==len(sc.timeline_markers)==4
    assert sc.render.fps==30 and sc.frame_start==1 and sc.frame_end==300
    assert [sc.render.resolution_x,sc.render.resolution_y]==[shots.W,shots.H]
    assert len([a for a in anchors if a.get('component')=='flap'])==4
    ship=next(a for a in anchors if a.get('component')=='ship')
    if k==0:
        booster=next(a for a in anchors if a.get('component')=='booster')
        hsr=next(a for a in anchors if a.get('component')=='ring')
        assert booster.parent==hsr.parent
    previous=-.01
    for j,cam in enumerate(cams):
        start=j*75+1;idx=4*k+j
        label=cam['plate']
        mode='wide' if idx in (0,3,4,7,8,11) else 'detail'
        frames=[];error=0.
        for f in range(start,start+75):
            sc.frame_set(f)
            assert sc.camera==cam,(sc.name,f,sc.camera.name,cam.name)
            assert cam.data.lens>0 and cam.data.clip_start>0 and not cam.hide_render
            mat=cam.matrix_world
            assert abs(mat.to_3x3().determinant()-1)<.0001
            p,q,r,b=shots.body(k,f)
            obs=ship.matrix_world
            delta=(p-obs.translation).length
            error=max(error,delta)
            assert delta<.022 and abs(obs.to_quaternion().dot(q))>.99999,(f,p,obs.translation,q)
            if not k:
                assert (hsr.matrix_world.translation-booster.matrix_world.translation).length-69.<.001
                assert (booster.matrix_world.inverted()@hsr.matrix_world.translation-69.*Z).length<.001
                top=hsr.matrix_world@(2.*Z)
                gap=(obs.translation-top).dot(obs.to_quaternion()@Z)
                assert gap>=previous-.00035 and (f>120 or abs(gap)<.019),(f,gap,previous)
                previous=gap
            for a in anchors:
                if a.get('component')=='flap':
                    angle=shots.angles(k,f)[0 if a['fore'] else 1]*a['side'] if k else 0.
                    assert abs(math.degrees(a.rotation_euler.z)-angle)<.021,(a.name,f,angle,a.rotation_euler.z)
            pos,ori,dist=shots.aim(idx,f)
            target=(mat.inverted()@pos)
            assert math.hypot(target.x,target.y)<.015 and abs(target.z+dist)<.022,(f,target,dist)
            tx=cam.data.sensor_width*.5/cam.data.lens
            view=(mat.inverted())
            allpts=np.concatenate([points(view@a.matrix_world,v) for a,v in anchors.items()])
            zmin=float(-allpts[:,2].max())
            rel=allpts[:,:2]/np.maximum(-allpts[:,2:3],.02)/tx
            rel[:,1]*=shots.W/shots.H
            rel=.5*rel+.5
            edges=np.r_[rel.min(axis=0),1.-rel.max(axis=0)]
            if mode=='wide':
                assert zmin>cam.data.clip_start
            frames.append(edges)
        corners=np.asarray(frames)
        bound=corners.min(axis=0)
        mark('%s %s, edges %s  plate %s   motion err %.4f'%(label[:3],mode,np.round(bound,3),np.round(corners[37],3),error))
        if not draft:
            if mode=='wide':assert np.min(bound)>.019 and np.min(corners[37])>.04,(label,bound)
            else:assert np.max(bound)<1.

def main():
    draft='--draft' in sys.argv
    with (ROOT/'Parts_index.csv').open(encoding='utf-8-sig',newline='') as fp:
        rows={r[0]:r for r in list(csv.reader(fp))[1:]}
    rec=json.loads(Path(bpy.data.filepath).with_name('Timeline.json').read_text(encoding='utf-8'))
    assert len(rows)==651
    scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
    assert not bpy.data.libraries.keys()
    if not draft:
        assert len(scenes)==3 and len(rec['shots'])==12
        assert '01  飞行导航.py' in bpy.data.texts
    assert len([im for im in bpy.data.images if im.name.startswith('F')])==2*len(scenes)
    for sc in scenes:
        k=sc['stage']-16
        bpy.context.window.scene=sc
        sc.frame_set(1);bpy.context.view_layer.update()
        for n in sc.world.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                im=n.image
                assert im.packed_file and im.size[1]==2048
                assert np.max(im.pixels[:3])>0.
        for row in rec['shots']:
            if row['scene']!=sc.name:continue
            cam=sc.objects[row['camera']]
            assert cam['plate']==row['stem'] and cam['frame']==row['frame']
        anchors=geometry(sc,k,rows,True)
        poses(sc,k,anchors,draft)
    mark('Validated %d scenes  /  %d frames'%(len(scenes),300*len(scenes)))
if __name__=='__main__':main()
