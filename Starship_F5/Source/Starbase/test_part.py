from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *

import argparse,importlib
p=argparse.ArgumentParser()
p.add_argument('--web',action='store_true')
p.add_argument('--save',type=Path)
p.add_argument('parts',nargs='+')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if not bpy.app.background:raise RuntimeError('Expected --background')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
g.WEB=args.web
sc=bpy.context.scene;make_palette()
c=collection('Structure');base=anchor('Origin',c)
for n in args.parts:
    f=importlib.import_module(n)
    f.build(c,base)
bpy.context.view_layer.update()
total=0;seen=set()
for ob in sc.objects:
    if ob.type!='MESH':continue
    m=ob.data
    total+=len(m.loop_triangles)
    if m in seen:continue
    seen.add(m)
    assert not m.validate(verbose=False),m.name
    x=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',x)
    assert np.isfinite(x).all()
    if any(t.area<1.e-12 for t in m.polygons):
        print('Small polygons:',m.name,sum(t.area<1e-12 for t in m.polygons),flush=True)
print('Checked',len(sc.objects),'objects,',len(seen),'unique meshes,',total,'triangles')
if args.save:bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()),compress=True)
