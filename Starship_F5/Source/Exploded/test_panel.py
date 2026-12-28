"""Verify the optional study panel in an isolated Blender process."""
from pathlib import Path
import bpy,sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import panel as p

ctx=bpy.context
def act(mode,i=0):
    result=bpy.ops.viewf5.action(mode=mode,index=i)
    assert result=={'FINISHED'},(mode,i)

def inspect():
    assert bpy.app.background and p.key(ctx.scene)==1
    assert not hasattr(bpy.types.WindowManager,'viewf5_options')
    txt=bpy.data.texts['01  拆解导航.py']
    assert not txt.use_module and not txt.filepath
    assert txt.as_string().rstrip()==(here/'panel.py').read_text(encoding='utf-8').rstrip()
    p.register()
    p.register()
    win=next(a for a in ctx.screen.areas if a.type=='VIEW_3D')
    area=next(r for r in win.regions if r.type=='WINDOW')
    with ctx.temp_override(area=win,region=area):
        ids=set()
        for i in range(1,9):
            act('HOME',i)
            sc=ctx.scene
            assert p.key(sc)==i and p.VIEWF5_PT_view.poll(ctx)
            assert ctx.space_data.region_3d.view_perspective=='CAMERA'
            assert ctx.space_data.camera==sc.camera
            for f in (1,75,150,300,150):
                act('FRAME',f)
                assert p.controller(ctx).scene_frame==f
            n=len(p.layer_data(sc))
            assert n in (6,7,8),(n,sc.name)
            count=0
            act('LINES')
            assert p.helpers(sc).hide_render and all(o.hide_get() for o in p.helpers(sc).objects)
            act('LINES')
            assert not p.helpers(sc).hide_render and all(not o.hide_get() for o in p.helpers(sc).objects)
            for j in range(1,n+1):
                group=p.stage(ctx,j)
                batch={o for o in group.objects if o.type=='MESH'}
                assert batch
                count+=len(batch)
                ids.update(int(o['part_id'][1:]) for o in batch)
                act('TOGGLE',j)
                assert group.hide_render and all(o.hide_get() for o in batch)
                act('PICK',j)
                assert not group.hide_render and set(ctx.selected_objects)==batch
                act('ONLY',j)
                assert ctx.space_data.local_view is not None and set(ctx.selected_objects)==batch
                act('EXIT')
                assert not ctx.space_data.local_view
            assert count==sc['part_count']
            act('ALL')
            print('Layers checked',sc.name,count,flush=True)
        assert len(ids)==502
        targets=sorted(ids) if '--every' in sys.argv else [125,160,28,641,37,63,274,205]
        for i in targets:
            act('LOOKUP',i)
            assert ctx.active_object['part_id']=='P%03d'%i and len(ctx.selected_objects)==1
            assert ctx.space_data.local_view is not None
        act('HOME',1)
        assert not ctx.space_data.local_view
        print('Checked',len(targets),'selections',flush=True)
    p.unregister()
    assert all(not c.is_registered for c in p.CLASSES)
    print('Exploded panel PASS',flush=True)
if __name__=='__main__':inspect()
