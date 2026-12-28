"""Package the 240 actual return frames as a silent 30 fps movie."""
import struct,subprocess,tempfile,argparse
from pathlib import Path

def verify_png(path):
    with path.open('rb') as f:
        header=f.read(26)
        if len(header)<26 or header[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError(path)
        w,h=struct.unpack('>II',header[16:24])
        f.seek(-12,2)
        if w*16!=h*9 or f.read(12)!=b'\0\0\0\0IEND\xaeB\x60\x82':raise ValueError(path)
        return w,h

def encode(args):
    out=args.out.resolve()
    if out.exists() and not args.force:raise FileExistsError(out)
    shapes={verify_png(args.frames/('%05d.png'%f)) for f in range(1,241)}
    if len(shapes)!=1:raise ValueError('Mixed frame dimensions')
    print('240 images,',next(iter(shapes)),flush=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as t:
        path=Path(t)/'return.mp4'
        run=[args.ffmpeg,'-hide_banner','-loglevel','error','-xerror']
        cmd=['-filter_threads','2','-threads','3','-framerate','30','-start_number','1','-i',str(args.frames.resolve()/'%05d.png'),
             '-map','0:v:0','-frames:v','240','-an',
             '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
             '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:v','libx264','-preset',args.preset,'-crf',str(args.crf),'-threads',str(args.threads),'-x264-params','rc-lookahead=28:sync-lookahead=2',
             '-g','30','-force_key_frames','0,1.03333,3.46667,4.36667,4.5,5.26667,7.5',
             '-metadata','title=Starbase   /   B12 · 返场演示','-movflags','+faststart',str(path)]
        subprocess.run(run+cmd,check=True)
        frames=subprocess.run(run+['-threads','4','-i',str(path),'-map','0:v:0','-f','framecrc','-'],
                              stdout=subprocess.PIPE,check=True).stdout.decode().splitlines()
        if sum(1 for s in frames if s.startswith('0,'))!=240:raise ValueError('Decoded frame count')
        path.replace(out)
        print('All frames decoded and verified:',out,out.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--frames',type=Path,required=True)
    p.add_argument('--ffmpeg',default='ffmpeg')
    p.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[2]/'Starbase'/'B12_Return.mp4')
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--threads',type=int,default=8)
    p.add_argument('--preset',default='slow')
    p.add_argument('--force',action='store_true')
    encode(p.parse_args())
