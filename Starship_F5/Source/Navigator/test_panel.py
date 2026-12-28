"""Background-only checks for the optional Chinese navigation panel.
No saving, window creation, preferences changes or renders.
"""
import bpy,bmesh,sys,importlib.util,argparse
from pathlib import Path
from types import SimpleNamespace
from mathutils import Vector
import numpy as np
sys.dont_write_bytecode=True
source=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(source))
import select_tile,render,showroom,thermal_sample
ctx=bpy.context

def load(path):
    spec=importlib.util.spec_from_file_location('test_s30_f5_nav',path)
    nav=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=nav
    spec.loader.exec_module(nav)
    return nav

def run(op,arg=0):
    r=bpy.ops.s30f5.navigate(op=op,arg=arg)
    assert 'FINISHED' in r,(op,arg)

class Layout:
    """Check that every button uses an existing icon, operator and property."""
    functions=bpy.types.UILayout.bl_rna.functions
    icons=functions['operator'].parameters['icon'].enum_items.keys()
    def __init__(self):self.labels=[]
    def operator(self,identifier,**opts):
        assert identifier in ('s30f5.navigate','s30f5.catalogue')
        assert opts.get('icon','NONE') in self.icons
        for prop in opts:assert prop in self.functions['operator'].parameters.keys()
        self.labels.append(opts['text'])
        return SimpleNamespace()
    def prop(self,target,key,**opts):
        assert key in target.bl_rna.properties.keys(),key
        for prop in opts:assert prop in self.functions['prop'].parameters.keys()
        if 'icon' in opts:assert opts['icon'] in self.icons
    def label(self,**opts):
        if 'icon' in opts:assert opts['icon'] in self.icons
        self.labels.append(opts['text'])
    def row(self,**opts):return self
    def column(self,**opts):return self
    def box(self,**opts):return self

def draw(nav):
    ui=Layout()
    for cls in nav.CLASSES:
        if issubclass(cls,bpy.types.Panel) and cls.poll(ctx):
            cls.draw(SimpleNamespace(layout=ui),ctx)
    assert '应用机位' in ui.labels
    return ui.labels

def test_search(nav,s):
    assert len(nav.GROUPS)==72 and len(nav.PARTS)==651
    assert sum(len(g) for g in nav.GROUP_MEMBERS)==651
    assert {o.name for o in ctx.scene.objects if o.type=='MESH'}==set(nav.OBJECTS)
    assert len(nav.OBJECTS)==651 and len(nav.SHOTS)==48
    for i,r in enumerate(nav.PARTS,1):
        s.query='p'+str(i)
        assert nav.results(s)==[r] and r[0]=='P%03d'%i
    s.stage='B12'
    s.query='r-01'
    assert len(nav.results(s))==11
    s.query='P161'
    assert nav.results(s)[0][0]=='P161'
    assert any('P161' in k for k in draw(nav))
    s.query='T12345'
    assert any('T12345' in k for k in draw(nav))
    s.query='焊'
    assert nav.results(s)
    s.query=''
    for stage,num in (('B12',440),('S30',204),('HSR',7),('ALL',651)):
        s.stage=stage
        assert len(nav.results(s))==num
        for k in range(len(nav.bands(s))):
            if k%nav.STEP==0:
                s.page=k//nav.STEP
                draw(nav)
    for j,group in enumerate(nav.GROUP_MEMBERS):
        assert bpy.ops.s30f5.catalogue(op='BAND',arg=j)=={'FINISHED'}
        assert nav.results(s)==list(group)
        draw(nav)
        bpy.ops.s30f5.catalogue(op='BACK')
        assert s.group==-1 and s.page==j//nav.STEP
    print('Search: all 651 records and 72 groups, stage filters and tiles PASS',flush=True)

def test_select(nav,s,all_items):
    s.isolate=True
    s.aim=True
    for p in (1,161,212,274,651):
        run('PART',p)
        assert len(ctx.selected_objects)==1
        ob=ctx.active_object
        assert ob.name==nav.PARTS[p-1][3] and ctx.space_data.local_view
        assert ctx.space_data.region_3d.view_distance>0
        draw(nav)
        run('LOCAL')
        assert not ctx.space_data.local_view
    s.isolate=False
    for k in (range(72) if all_items else (1,14,34,68)):
        run('GROUP',k)
        assert {o.name for o in ctx.selected_objects}=={r[3] for r in nav.GROUP_MEMBERS[k]}
        assert not ctx.space_data.local_view
    run('GROUP',nav.PARTS[124][1])
    run('LOCAL')
    assert ctx.space_data.local_view and len(ctx.selected_objects)==11
    run('WHOLE')
    assert not ctx.space_data.local_view
    print('Selection and native local view PASS',flush=True)

def test_tiles(nav,s,all_items):
    s.isolate=True
    s.aim=True
    s.frame=166
    assert ctx.scene.frame_current==166
    count=0
    for ob,start,end in select_tile.groups(ctx.scene):
        mesh=bmesh.new()
        try:
            mesh.from_mesh(ob.data)
            actual=nav.tps_index(ob,mesh)
            assert np.array_equal(np.asarray(actual),select_tile.numbers(ob,start))
            assert np.array_equal(np.unique(actual),np.arange(start,end+1))
            count+=end-start+1
        finally:mesh.free()
    assert count==18350
    tags=[1,11521,11522,12345,14952,14953,18350]
    if all_items:tags+=[(a+b)//2 for _,a,b,_ in nav.ZONES]
    for tag in tags:
        run('TILE',tag)
        ob=ctx.edit_object
        assert ctx.mode=='EDIT_MESH' and ctx.space_data.local_view
        assert nav.TILE_GROUPS[ob.name][1]<=tag<=nav.TILE_GROUPS[ob.name][2]
        assert ctx.space_data.region_3d.view_distance>0
        bm=bmesh.from_edit_mesh(ob.data)
        sel=[v for v in bm.verts if v.select]
        assert len(sel)>2
        xs=[ob.matrix_world@v.co for v in sel]
        rv=ctx.space_data.region_3d
        approx=sum(xs,Vector())/len(xs)
        assert (rv.view_location-approx).length<2.0
        s.tile=12
        run('READ')
        assert s.tile==tag
        draw(nav)
        if tag==12345:
            bm.select_mode={'VERT'}
            for v in bm.verts:v.select=False
            sel[0].select=True
            bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
            s.tile=1
            run('READ')
            assert s.tile==tag
    run('OBJECT')
    run('FIT')
    s.frame=1
    assert ctx.mode=='OBJECT' and not ctx.space_data.local_view
    print('Every vertex in 27 TPS groups matched all 18,350 IDs. Forward/reverse selection PASS',flush=True)

def state(sc):
    return (sc.name,sc.camera.name,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,
            sc.frame_current,{c.name:c.hide_render for c in sc.collection.children},
            {o.name:o.hide_render for o in sc.objects})

def test_shots(nav,all_items):
    before={i:state(nav.scene_for(i)) for i in nav.TITLES}
    shots=nav.SHOTS if all_items else [nav.SHOTS[j-1] for j in (10,14,25,27,30,31,37,47,48)]
    for n,name,k,label in shots:
        run('SHOT',n)
        sc=ctx.scene
        assert nav.scene_num(sc)==k and sc.camera.name==name
        assert sc.frame_current==sc.camera['frame']
        assert sc.render.resolution_x==sc.camera['width'] and sc.render.resolution_y==sc.camera['height']
        assert ctx.space_data.region_3d.view_perspective=='CAMERA'
        draw(nav)
        actual=state(sc)
        if k==5:render.isolate(n)
        elif k==6:showroom.isolate(sc,n)
        elif k==7:thermal_sample.isolate(sc,n)
        assert state(sc)==actual,name
        assert any(o.visible_get(viewport=ctx.space_data) for o in sc.objects if o.type=='MESH')
    for k in (8,7,6,5):
        run('SCENE',k)
        run('RESTORE')
        assert state(ctx.scene)==before[k]
    print('Verified',len(shots),'camera settings against the original shot scripts. Restore PASS',flush=True)

def test(file,full):
    if not bpy.app.background:raise RuntimeError('Use a dedicated Blender background process')
    nav=load(file)
    nav.register()
    nav.register()
    area=next(a for a in ctx.screen.areas if a.type=='VIEW_3D')
    region=next(r for r in area.regions if r.type=='WINDOW')
    with ctx.temp_override(area=area,region=region):
        s=nav.settings(ctx)
        assert ctx.scene.name.startswith('05')
        test_search(nav,s)
        test_select(nav,s,full)
        test_tiles(nav,s,full)
        test_shots(nav,full)
    nav.unregister()
    assert not hasattr(bpy.types.WindowManager,'s30f5_guide')
    assert all(not c.is_registered for c in nav.CLASSES)
    print('Navigator PASS',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--script',type=Path,default=source.parent/'星舰导航.py')
    p.add_argument('--full',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    test(args.script,args.full)
