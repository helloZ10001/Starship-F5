"""Pack a rendered image sequence as a silent H.264 movie with a selectable
Chinese subtitle track and chapter markers. Requires an FFmpeg build with
libx264. FFmpeg itself isn't distributed with the model.
"""
import sys,subprocess,argparse,struct
from pathlib import Path
from tempfile import TemporaryDirectory
sys.dont_write_bytecode=True
from film_plan import PLAN, FPS, NFRAMES

GUIDE=[
    '第五次试飞构型  ·  S30 飞船与 B12 超级重型助推器',
    '飞船背风面  ·  不锈钢壳体、环焊缝与检修盖',
    '前翼绕翼根转轴偏转',
    '迎风面  ·  六边形隔热瓦延伸到前后翼面',
    '翼根附近使用异形瓦和窄条填缝材料',
    '热防护分层示意  ·  陶瓷瓦、隔热毡、烧蚀层与钢壳',
    '中心瓦翻转，露出三处卡槽',
    '纵向剖视  ·  内部构造为示意',
    '头部舱段  ·  贮箱与支承桁架',
    '助推器贮箱  ·  隔板和贯穿管路',
    '拆分展示  ·  飞船抬升，热分离环随后移开',
    '飞船尾部  ·  三台海平面型猛禽和三台真空型猛禽',
    '热分离环  ·  排气开口与内部挡板',
    '助推器头部  ·  四片栅格舵绕轴转动',
    '助推器尾部  ·  整流罩、接口与发动机防护结构',
    '33 台猛禽  ·  由内向外分为 3、10、20 三组',
    '左侧为海平面型，右侧为大喷管真空型',
    '动力头  ·  控制盒、线束与金属管路',
    '分级部件复位  ·  完成合装'
]

def tc(ms):
    s,milli=divmod(ms,1000)
    h,s=divmod(s,3600)
    m,s=divmod(s,60)
    return f'{h:02d}:{m:02d}:{s:02d},{milli:03d}'

def annotation():
    assert len(GUIDE)==len(PLAN)
    chapters=[';FFMETADATA1','title=Starship • S30 / B12 | Flight 5',
        'comment=Blender / Cycles | Independent model study | Flight 5 configuration']
    subs=[]
    t=0
    for i,(title,length,*_) in enumerate(PLAN,1):
        end=t+round(length*1000)
        chapters+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(t),'END='+str(end),'title='+title]
        subs.extend([str(i),tc(t+100)+' --> '+tc(end-112),GUIDE[i-1],''])
        t=end
    assert t*FPS==NFRAMES*1000
    return '\n'.join(chapters)+'\n','\n'.join(subs)+'\n'

def check(folder):
    wh=None
    for i in range(1,NFRAMES+1):
        f=folder/(f'{i:05d}.png')
        with f.open('rb') as fh:
            header=fh.read(29)
            if header[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError(str(f))
            size=struct.unpack('>II',header[16:24])
            if size[0]*9!=size[1]*16 or (wh and size!=wh):raise ValueError('Image size '+str(f))
            wh=size
            fh.seek(-8,2)
            if fh.read(4)!=b'IEND':raise ValueError('Incomplete '+str(f))
    return wh

def create(args):
    folder=args.frames.resolve()
    wh=check(folder)
    print(f'Loaded {NFRAMES} frames of {wh[0]} × {wh[1]}',flush=True)
    meta,srt=annotation()
    out=args.out.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and not args.force:raise FileExistsError('Pass --force to replace '+str(out))
    with TemporaryDirectory(dir=out.parent) as scratch:
        tmp=Path(scratch)
        c=tmp/'chapters.txt';s=tmp/'zh.srt';result=tmp/'preview.mp4'
        c.write_text(meta,encoding='utf-8');s.write_text(srt,encoding='utf-8')
        filt='scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
        cmd=[args.ffmpeg,'-hide_banner','-loglevel','warning','-stats_period','20','-stats','-filter_threads','2','-threads','3','-framerate',str(FPS),
             '-start_number','1','-i',str(folder/'%05d.png'),'-f','ffmetadata','-i',str(c),'-i',str(s),
             '-map','0:v:0','-map','2:s:0','-map_metadata','1','-map_chapters','1',
             '-frames:v',str(NFRAMES),'-vf',filt,'-c:v','libx264','-preset',args.preset,'-crf',str(args.crf),
             '-threads',str(args.threads),'-x264-params','rc-lookahead=28:sync-lookahead=2','-g',str(FPS*3),'-force_key_frames','chapters',
             '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
             '-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=部件说明',
             '-disposition:s:0','0','-an','-movflags','+faststart',str(result)]
        subprocess.run(cmd,check=True)
        log=subprocess.run([args.ffmpeg,'-v','error','-xerror','-threads','4','-i',str(result),
            '-map','0:v','-progress','pipe:1','-nostats','-f','null','-'],check=True,stdout=subprocess.PIPE).stdout
        last=[int(line[6:]) for line in log.splitlines() if line.startswith(b'frame=')][-1]
        if last!=NFRAMES:raise ValueError('Decoded frame count '+str(last))
        result.replace(out)
        print('Decoded and verified',out)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ffmpeg',default='ffmpeg')
    parser.add_argument('--frames',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'Starship_F5.mp4')
    parser.add_argument('--crf',type=int,default=15)
    parser.add_argument('--preset',default='slow')
    parser.add_argument('--threads',type=int,default=8)
    parser.add_argument('--force',action='store_true')
    create(parser.parse_args())
