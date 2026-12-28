"""Render the 12 high-altitude frames in a separate Blender process."""
import sys,bpy,argparse,json
from pathlib import Path
sys.dont_write_bytecode=True
source=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(source))
import studio
from geometry import mark

def render(opt):
    dest=opt.out
    dest.mkdir(exist_ok=True,parents=True)
    shots=json.loads(Path(bpy.data.filepath).with_name('Timeline.json').read_text(encoding='utf-8'))['shots']
    for shot in shots:
        if opt.pick and int(shot['code'][1:]) not in opt.pick:continue
        sc=next(s for s in bpy.data.scenes if s.name==shot['scene'])
        bpy.context.window.scene=sc
        studio.device(opt.cpu)
        cy=sc.cycles
        cy.samples=opt.samples
        cy.denoising_use_gpu=False
        cy.adaptive_min_samples=min(10,opt.samples)
        cy.use_adaptive_sampling=opt.samples>=16
        cy.adaptive_threshold=opt.noise
        if opt.samples<16:
            cy.max_bounces=3
            cy.glossy_bounces=2
            cy.diffuse_bounces=1
        r=sc.render
        r.resolution_x=opt.width
        r.resolution_y=round(opt.width*9/16)
        r.resolution_percentage=100
        for f in opt.frames or [shot['frame']]:
            path=dest/(shot['stem']+('_f%03d'%f if f!=shot['frame'] else '')+'.png')
            if path.exists() and not opt.force:continue
            sc.frame_set(f)
            bpy.context.view_layer.update()
            assert sc.camera.name==shot['camera'],(f,shot['camera'],sc.camera.name)
            tmp=dest/('render-'+path.name)
            sc.render.filepath=str(tmp.resolve())
            mark('Rendering '+str(path))
            bpy.ops.render.render(write_still=True)
            assert tmp.is_file() and tmp.stat().st_size>5000
            tmp.replace(path)
            mark('SAVED '+path.name)
    mark('Completed flight plates')

if __name__=='__main__':
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path(bpy.data.filepath).parent/'Views')
    p.add_argument('--samples',type=int,default=128)
    p.add_argument('--width',type=int,default=4096)
    p.add_argument('--noise',type=float,default=.008)
    p.add_argument('--frames',nargs='+',type=int,help='Only within the chosen shot, compare Timeline.json')
    p.add_argument('--pick',nargs='+',type=int)
    p.add_argument('--force',action='store_true')
    p.add_argument('--cpu',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    assert (not args.frames or 1<=min(args.frames)<=max(args.frames)<=300) and args.width%16==0
    render(args)
