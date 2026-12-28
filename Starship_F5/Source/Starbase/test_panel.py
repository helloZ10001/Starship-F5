"""Exercise every site panel button in a separate, read-only Blender process."""
import sys,bpy,json
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import panel as p

ctx=bpy.context
def run(mode,i=0):
    assert bpy.ops.padf5.control(mode=mode,index=i)=={'FINISHED'},(mode,i)

def positions(key):
    run('HOME',key)
    sc=ctx.scene
    assert p.scene_num(sc)==key
    for f in range(1,241):
        sc.frame_set(f)
        a,b,theta=p.readout(sc)
        assert -.0001<=theta<13.5001
        if key in (12,14):
            assert -.0001<=a<=1.6361 and -.0001<=b<=.7911,(key,f,a,b)
            if 105<=f<=116:
                assert abs(a-1.636)<.0001 and abs(b-.791)<.0001
            if f in (1,240):
                assert max(abs(a),abs(b))<.0001 and abs(theta-2.55)<.0001
        else:
            if f==1:assert abs(a-8.65)<.0001
            if f<132:assert a>0,(f,a)
            else:assert a==0
            if f>=105:assert abs(theta)<.0001
            if f>=226:assert abs(b-118.312)<.0001
            if f<=132:assert abs(b-121.32)<.0001
    cue=p.STARTS if key in (12,14) else p.RETURNS
    for f,_ in cue:
        run('JUMP',f)
        assert ctx.scene.frame_current==p.settings(ctx).frame==f
    print('All positions checked',sc.name,flush=True)

def assemblies():
    s=p.settings(ctx)
    for key in (12,13,14,15):
        launch=key in (12,14)
        run('HOME',key)
        run('JUMP',46 if launch else 132)
        assert not ctx.space_data.local_view
        expected=[]
        for i in range(12):
            if (i==2 and launch) or (i in (0,1) and not launch):continue
            run('PART',i)
            assert p.scene_num(ctx.scene)==key
            assert ctx.space_data.local_view is not None
            members=p.group_members(ctx.scene,i,s.level)
            assert len(members)>0 and set(members)==set(ctx.selected_objects)
            codes=set(p.PARTS[i][1])
            assert {o.name.removeprefix('R • ')[:3] for o in members}==codes
            if i==11:assert len(members)==6
            run('EXIT')
            expected.append((i,len(members)))
        for i in ((12,13,14) if launch else (14,)):
            run('PART',i)
            assert ctx.space_data.local_view is not None
            chosen=ctx.selected_objects
            assert chosen and all(o.type=='MESH' for o in chosen)
            expected.append((i,len(chosen)))
            run('EXIT')
        if launch:assert sum(v for j,v in expected if j>=12)==651
        objects=p.coast(ctx.scene)
        assert len(objects)==3 and all(o.hide_get() for o in objects)
        run('COAST')
        assert all(not o.hide_get() and not o.hide_render for o in objects)
        run('COAST')
        assert all(o.hide_get() and not o.hide_render for o in objects)
        print('Real selections',key,expected,flush=True)
    run('HOME',12)
    s.isolate=False
    for level in range(1,25):
        s.level=level
        run('PART',11)
        assert not ctx.space_data.local_view
        assert len(ctx.selected_objects)==6
        assert all(o.name.endswith('%02d'%level) for o in ctx.selected_objects)
    s.isolate=True
    run('PART',2)
    assert p.scene_num(ctx.scene)==13
    run('PART',1)
    assert p.scene_num(ctx.scene)==12
    run('HOME',12)

def gallery():
    guide=json.loads((here/'gallery.json').read_text(encoding='utf-8'))
    assert list(guide.items())==[(n,t) for n,t,k in p.STILLS]
    before={k:p.capture(p.scene_for(k)) for k in p.TITLES}
    for n,(name,title,key) in enumerate(p.STILLS,1):
        run('SHOT',n)
        s=ctx.scene
        c=s.camera
        assert c.name==name and p.scene_num(s)==key
        assert (c['width'],c['height'],c['frame'])==(s.render.resolution_x,s.render.resolution_y,s.frame_current)
        assert ctx.space_data.region_3d.view_perspective=='CAMERA'
    for k in (13,12,14,15):
        run('HOME',k)
        run('JUMP',132)
        run('ORBIT')
        assert p.scene_num(ctx.scene)==15 and ctx.scene.camera.name==p.FILM
        assert ctx.scene.frame_current==(132 if k in (13,15) else 1)
        assert (ctx.scene.render.resolution_x,ctx.scene.render.resolution_y)==(1080,1920)
    for k in p.TITLES:
        run('HOME',k)
        run('RESTORE')
        assert p.capture(ctx.scene)==before[k]
    assert not p._SNAPSHOTS
    print('24 stills and moving camera, restore PASS',flush=True)

def test():
    assert bpy.app.background and ctx.scene.name[:2]=='12'
    assert not hasattr(bpy.types.WindowManager,'padf5_guide')
    txt=bpy.data.texts['01  发射场导航.py']
    assert not txt.use_module and not txt.filepath
    assert txt.as_string().rstrip()==(here/'panel.py').read_text(encoding='utf-8').rstrip()
    p.register()
    p.register()
    area=next(a for a in ctx.screen.areas if a.type=='VIEW_3D')
    win=next(r for r in area.regions if r.type=='WINDOW')
    with ctx.temp_override(area=area,region=win):
        assert p.PADF5_PT_overview.poll(ctx)
        for key in p.TITLES:positions(key)
        assemblies()
        gallery()
    p.unregister()
    assert not hasattr(bpy.types.WindowManager,'padf5_guide')
    assert all(not c.is_registered for c in p.CLASSES)
    print('Pad panel PASS',flush=True)

if __name__=='__main__':test()

