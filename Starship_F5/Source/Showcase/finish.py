"""Join the eleven reviewed chapters, score and optional Chinese captions.
The full-length pass decodes the muxed film and checks the video timeline and
the text track. The intermediate chapter MP4 files are not distributed.
"""
from pathlib import Path
import argparse,sys,json,math,subprocess,os,re,struct,tempfile,hashlib
src=Path(__file__).resolve().parent
FPS=30
N=4140
LENGTH=N//FPS
def clock(ms):
    s,m=divmod(ms,1000);h,s=divmod(s,3600);m0,s=divmod(s,60)
    return '%02d:%02d:%02d,%03d'%(h,m0,s,m)
def rows(path):
    return json.loads((src/path).read_text(encoding='utf-8-sig'))
chapters=rows('chapters.json')
cues=rows('captions.json')
def data(tmp):
    assert len(chapters)==11
    meta=[';FFMETADATA1','title=星舰 · 从一片瓦到一枚火箭','artist=Starship F5',
          'comment=Blender / Cycles  |  S30 and B12  |  Independent visual study  |  Original music and sound design']
    for i,(t,name,_) in enumerate(chapters):
        end=chapters[i+1][0] if i+1<len(chapters) else LENGTH
        meta+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(t*1000)),'END='+str(round(end*1000)),'title='+name]
    subs=[]
    assert cues[0][0]==0 and cues[-1][1]==LENGTH
    for i,(a,b,label) in enumerate(cues):
        if i:assert a==cues[i-1][1]
        assert b>a
        subs.extend([str(i+1),clock(round(a*1000)+68)+' --> '+clock(round(b*1000)-88),label,''])
    m=tmp/'metadata.txt';s=tmp/'labels.srt'
    m.write_text('\n'.join(meta)+'\n',encoding='utf-8')
    s.write_text('\n'.join(subs)+'\n',encoding='utf-8')
    return m,s

def run(ff,*args):
    return subprocess.run([ff,'-nostdin','-hide_banner','-loglevel','info','-xerror',*map(str,args)],
        check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace').stdout
def verify(ff,path,preview=False):
    with path.open('rb') as f:
        buf=f.read(2*1024*1024)
    assert buf[4:8]==b'ftyp' and 0<buf.find(b'moov')<buf.find(b'mdat')
    s=run(ff,'-threads','5','-i',path,'-map','0:v:0','-map','0:a:0','-progress','pipe:1','-nostats','-f','null','-')
    assert int(re.findall(r'^frame=(\d+)',s,re.M)[-1])==N
    assert 'Duration: 00:02:18.00' in s
    if not preview:assert '3840x2160' in s
    for term in ('Video: h264','Audio: aac','48000 Hz','stereo','bt709','30 fps','Subtitle: mov_text'):
        assert term in s,term
    times=[float(x) for x in re.findall(r'Chapter #0:\d+: start ([\d.]+),',s)]
    assert times[:len(chapters)]==[t for t,_,_ in chapters],times
    sub=run(ff,'-i',path,'-map','0:s:0','-f','srt','pipe:1')
    for _,_,label in cues:assert label in sub,label
    print('Decoded',N,'frames.',len(chapters),'chapters.',len(cues),'captions.',flush=True)
    with path.open('rb') as f:
        print('SHA-256',hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
def mux(args):
    out=args.out.resolve()
    if args.check:
        verify(args.ffmpeg,out,args.preview);return
    if not (args.clips and args.audio):raise ValueError('Clips and audio required')
    out.parent.mkdir(parents=True,exist_ok=True)
    if args.preview and out.is_relative_to(src.parents[1]):raise ValueError('Do not place a preview in the package')
    if out.exists() and not args.replace:raise FileExistsError(out)
    if not args.preview:
        raw=(src/'timing.js').read_text(encoding='utf-8-sig').strip()
        assert raw.startswith('window.timing=') and raw.endswith(';')
        timer=json.loads(raw[len('window.timing='):-1])
        assert list(timer)==['totalMs'] and type(timer['totalMs']) is int and timer['totalMs']>0
        assert 'draft' not in args.clips.name
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        tmp=Path(temp)
        m,s=data(tmp)
        part=tmp/'Starship_Showcase.mp4'
        ffcat=tmp/'film.ffconcat'
        pieces=['ffconcat version 1.0']
        for i,(a,_,_) in enumerate(chapters):
            file=(args.clips/('%02d.mp4'%(i+1))).resolve()
            assert file.is_file()
            b=chapters[i+1][0] if i+1<len(chapters) else LENGTH
            pieces.extend(["file '"+file.as_posix().replace("'","'\\''")+"'","duration %.6f"%(b-a)])
        ffcat.write_text('\n'.join(pieces)+'\n',encoding='utf-8')
        cmd=['-f','concat','-safe','0','-i',ffcat,'-i',args.audio,'-f','ffmetadata','-i',m,'-i',s,
            '-map','0:v:0','-map','1:a:0','-map','3:s:0','-map_metadata','2','-map_chapters','2',
            '-c:v','copy','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=zho',
            '-metadata:s:s:0','handler_name=中文画面说明','-disposition:s:0','0',
            '-metadata:s:a:0','handler_name=原创配乐与音效','-movflags','+faststart','-video_track_timescale','90000',part]
        report=run(args.ffmpeg,*cmd)
        assert 'Non-monoton' not in report
        verify(args.ffmpeg,part,args.preview)
        part.replace(out)
    print('Verified',out,out.stat().st_size,'bytes',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--clips',type=Path)
    p.add_argument('--audio',type=Path)
    p.add_argument('--out',type=Path,default=src.parents[1]/'Starship_Showcase.mp4')
    p.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
    p.add_argument('--check',action='store_true')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--replace',action='store_true')
    try:mux(p.parse_args())
    except subprocess.CalledProcessError as exc:
        print(exc.stdout[-1800:])
        raise
