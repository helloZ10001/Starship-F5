"""Reproduce selected site images. Use along with the saved .blend file."""
from pathlib import Path
import sys,struct
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from yard import *


import studio,argparse
def valid_image(file,camera,scale):
    if not file.is_file() or file.stat().st_size<64:return False
    with file.open('rb') as reader:
        if reader.read(8)!=b'\x89PNG\r\n\x1a\n':return False
        reader.seek(16)
        shape=struct.unpack('>II',reader.read(8))
        expect=tuple(round(camera[axis]*scale) for axis in ('width','height'))
        if shape!=expect:raise ValueError('Size mismatch '+str(file))
        reader.seek(-12,2)
        return reader.read()==b'\0\0\0\0IEND\xaeB\x60\x82'

def render(args):
    if not bpy.app.background:raise RuntimeError('Render in background')
    args.out=args.out.resolve();args.out.mkdir(parents=True,exist_ok=True)
    pairs={}
    for s in bpy.data.scenes:
        for o in s.objects:
            if o.type=='CAMERA' and not o.get('F5 film'):
                pairs[o.name.split('_')[0]]=(s,o)
    if args.all:args.shots=sorted(pairs.keys())
    assert args.shots and all(n in pairs for n in args.shots),list(pairs)
    prior=None
    for code in args.shots:
        sc,camera=pairs[code]
        bpy.context.window.scene=sc
        if sc!=prior:
            studio.device(args.cpu)
            sc.cycles.denoising_use_gpu=sc.cycles.device=='GPU' and not args.host_denoise
            sc.cycles.adaptive_threshold=args.noise
            if args.fast:
                sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
                sc.cycles.use_adaptive_sampling=False
                sc.cycles.volume_step_rate=3.31;sc.cycles.volume_max_steps=34;sc.cycles.volume_bounces=0
            if args.step:sc.cycles.volume_step_rate=args.step
            if args.volume_steps:sc.cycles.volume_max_steps=args.volume_steps
            if args.volume_bounces is not None:sc.cycles.volume_bounces=args.volume_bounces
            sc.render.use_persistent_data=args.reuse
            prior=sc
        f=args.out/(args.prefix+camera.name+'.png')
        if args.skip and valid_image(f,camera,args.scale):continue
        temp=f.with_name('.next-'+f.name)
        studio.render(sc,camera,str(temp),args.scale,args.samples)
        if not valid_image(temp,camera,args.scale):raise RuntimeError('Invalid render '+str(temp))
        temp.replace(f)
        print('READY',f.name,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=TOP/'Starbase'/'Views')
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--samples',type=int,default=144)
    p.add_argument('--noise',type=float,default=.0065)
    p.add_argument('--prefix',default='')
    p.add_argument('--step',type=float)
    p.add_argument('--volume-steps',type=int)
    p.add_argument('--volume-bounces',type=int)
    for k in ['cpu','reuse','skip','all','fast','host-denoise']:p.add_argument('--'+k,action='store_true')
    p.add_argument('shots',nargs='*')
    render(p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
