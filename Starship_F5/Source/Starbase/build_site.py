"""Standalone generator. Run Blender in background in a fresh session only."""
from pathlib import Path
import sys,os,math
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *


import argparse
import service,tower,mount,vehicle,studio

def stage(name,sc):
    sc.name=name
    studio.configure(sc)
    sc.render.filepath='//Views/Render.png'
    sc.cycles.denoising_use_gpu=False
    sc['Display scale']='1 unit = 1 metre. Visual study.'
    return sc

def build(out=None,preview=False,bare=False,light=False):
    if not bpy.app.background:raise RuntimeError('Please run this generator in a separate background session')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=stage('12   /   Starbase   •   总装',bpy.context.scene)
    rec=stage('13   /   Recovery   •   捕获',bpy.data.scenes.new('B12'))
    g.WEB=light
    bc=vehicle.master(sc,preview)
    make_palette()
    fixed=collection('02   /   Pad A    发射场',sc.collection,6)
    site=anchor('GSE    /    Pad A',fixed,size=3.1)
    tower.build(fixed,site)
    mount.build(fixed,site)
    if not bare:
        import coastal,skydome
        coastal.build(fixed,site)
    rec.collection.children.link(fixed)
    h=[]
    for i,s in enumerate((sc,rec)):
        bpy.context.window.scene=s
        c=collection(('02B' if i else '02A')+'   /   Moving systems    活动机构',s.collection,3)
        p=anchor('GSE    /    '+('Recovery' if i else 'Stack'),c,size=2.7)
        r=service.build(c,p)
        if not i:
            # Materials and UV-free mesh data are shared between both scenes.
            template={o.name:o.data for o in c.all_objects if o.type=='MESH'}
        else:
            for ob in list(c.all_objects):
                if ob.type=='MESH':
                    key=ob.name.rsplit('.',1)[0]
                    old=ob.data
                    if key in template:
                        ob.data=template[key]
                        if old.users==0:bpy.data.meshes.remove(old)
        origin=vehicle.separate(s,bc,not light) if i else None
        service.pose(s,r,origin)
        if not bare:skydome.install(s,i)
        bpy.context.view_layer.update()
        h.append(r)
        mark(s.name+'   /   %d total objects'%len(s.objects))
    if not bare:
        night=stage('14   /   Blue hour   •   暮色',bpy.data.scenes.new('Twilight'))
        bpy.context.window.scene=night
        for c in list(sc.collection.children):
            if c.name[:2] in ('01','02'):night.collection.children.link(c)
        for x in sc.timeline_markers:night.timeline_markers.new(x.name,frame=x.frame)
        night['motion']=sc['motion']
        skydome.install(night,2)
        import arrival
        approach=stage('15   /   Arrival   •   返场瞬间',bpy.data.scenes.new('Lit return'))
        arrival.create(approach,rec)
    bpy.context.window.scene=sc
    if not bare:skydome.prepare(sc,rec)
    if out:
        out=out.resolve();out.parent.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
        mark('Saved '+str(out))
    return sc,rec,h

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preview',action='store_true',help='Use lower vehicle tessellation for draft lighting tests')
    p.add_argument('--light',action='store_true',help='Simplify the support equipment, too')
    p.add_argument('--bare',action='store_true',help='Build only the machinery, tower and vehicle')
    p.add_argument('--out',type=Path,default=TOP/'Starbase'/'Starbase_F5.blend')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.out,args.preview,args.bare,args.light)
