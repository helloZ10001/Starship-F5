"""Fast Cycles checks of the packed world environment, without the model."""
from pathlib import Path
import sys,argparse,bpy
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import studio,earth,air
from geometry import collection,mark

def test():
    p=argparse.ArgumentParser()
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--lut',type=Path,required=True)
    p.add_argument('--width',type=int,default=780)
    p.add_argument('--samples',type=int,default=2)
    p.add_argument('--save',action='store_true')
    p.add_argument('--read',action='store_true')
    p.add_argument('stage',nargs='*',type=int)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    opt.dir.mkdir(parents=True,exist_ok=True)
    if not opt.read:bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in opt.stage or [0,1,2]:
        if opt.read:sc=bpy.data.scenes['World %d'%k]
        else:
            sc=bpy.data.scenes.new('World %d'%k)
            bpy.context.window.scene=sc
            studio.configure(sc)
            sc.cycles.use_denoising=False
            sc.cycles.use_adaptive_sampling=False
            sc.cycles.samples=opt.samples
            cam=studio.camera(collection('Look'),str(k)+' look',(0,0,0),((0,-26,14)[k],(11.,18.,12.)[k]),66,1280,720,0,56)
            sc.camera=cam
            sc.view_settings.exposure=-.04
            earth.environment(sc,k,opt.lut)
        bpy.context.window.scene=sc
        mark('sky %d'%k)
        for im in bpy.data.images:
            if im.name.startswith('F'):print(im.name,list(im.size),bool(im.packed_file),max(im.pixels[:3]))
        sc.render.resolution_x=opt.width;sc.render.resolution_y=round(opt.width*.5625)
        sc.render.filepath=str(opt.dir.resolve()/('sky%d.png'%k))
        bpy.ops.render.render(write_still=True)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    if opt.save:bpy.ops.wm.save_as_mainfile(filepath=str(opt.dir.resolve()/'earth.blend'),compress=True)
if __name__=='__main__':test()
