"""Publishable static edition of the accompanying web exhibition.

Requirements: Python 3.11+, ffmpeg and ffprobe on PATH. First restore the
Web archive from Releases. Pick a new output folder outside the source.
No credentials or network service are used to build a site.
"""
from pathlib import Path
import argparse, json, os, re, subprocess, shutil, hashlib
src=Path(__file__).resolve().parent
root=src.parent
base=root/'Web/site'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('output',type=Path)
ap.add_argument('--reuse-video',action='store_true',help='Reuse a local 2160p playlist in an existing build')
args=ap.parse_args()
target=args.output.resolve()
if not (base/'index.html').is_file():ap.error('Unpack the Web release first.')
if target==base or target.is_relative_to(base) or target==root or root.is_relative_to(target):ap.error('Choose a dedicated output directory.')
if target.exists() and any(target.iterdir()) and not args.reuse_video:ap.error('Output is not empty')
car=(base/'studio/index.html').exists()
name='McLaren-Senna' if car else 'Starship-F5'
repo='https://github.com/helloZ10001/'+name
release=repo+'/releases/tag/'+('v1.0.0' if car else 'v2.0.0')
file_url=repo+'/releases/download/'+('v1.0.0/Senna_Showcase_4K.mp4' if car else 'v2.0.0/Starship_Showcase.mp4')
homepage='https://helloz10001.github.io/'+name+'/'
def text(p):return p.read_text(encoding='utf-8-sig')
def save(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding='utf8',newline='\n')
def copy(p,q):
    q.parent.mkdir(parents=True,exist_ok=True)
    if not q.exists() or q.stat().st_size!=p.stat().st_size:shutil.copyfile(p,q)
def one(pattern):p,=(base/'files').glob(pattern);return p
def file(p):return p.relative_to(base).as_posix()
def exact(s,pattern,repl):
    if s.count(pattern)!=1:raise ValueError(pattern[:80])
    return s.replace(pattern,repl)
def publish_asset(label,content):
    h=hashlib.sha256(content.encode('utf8')).hexdigest()[:16]
    key='files/'+label+'.'+h+'.js'
    save(target/key,content)
    return key
def command(*args):
    return subprocess.run([str(a) for a in args],check=True,capture_output=True).stdout
def ultra(edition):
    # Stream-copy the closed-GOP video and audio. Keep captions as real text tracks.
    out=target/'ultra'
    out.mkdir(parents=True,exist_ok=True)
    playlist=out/'film.m3u8'
    if not args.reuse_video or not playlist.exists() or os.environ.get('REMUX_UHD')=='1':
        subprocess.run([os.environ.get('FFMPEG','ffmpeg'),'-nostdin','-v','error','-xerror','-y','-i',str(edition),
            '-map','0:v:0','-map','0:a:0','-c','copy','-map_metadata','-1','-map_chapters','-1',
            '-avoid_negative_ts','disabled','-f','hls','-hls_time','2','-hls_list_size','0','-hls_segment_type','fmp4',
            '-hls_flags','independent_segments','-hls_playlist_type','vod',
            '-hls_fmp4_init_filename','init.mp4','-hls_segment_filename','part-%03d.m4s','film.m3u8'],cwd=out,check=True)
    assert '#EXT-X-ENDLIST' in text(playlist)
    # Probe the local manifest as a complete independent presentation.
    probe=json.loads(command(os.environ.get('FFPROBE','ffprobe'),'-v','error','-allowed_extensions','ALL','-count_packets','-show_streams','-show_format','-of','json',playlist))
    video=next(s for s in probe['streams'] if s['codec_type']=='video')
    audio=next(s for s in probe['streams'] if s['codec_type']=='audio')
    assert audio['codec_name']=='aac' and int(audio['sample_rate'])==48000
    assert video['width']==3840 and video['height']==2160 and int(video['nb_read_packets'])==(3240 if car else 3600)
    print('2160p',video['nb_read_packets'],'frames in',len(list(out.glob('*.m4s'))),'segments',flush=True)
def build():
    page=text(base/'index.html')
    skip=set()
    high=one('senna-2160p.*.mp4' if car else 'showcase-2160.*.mp4')
    skip.add(high)
    ultra(high)
    if car:
        catalog=one('catalogue.*.js')
        raw=json.loads(text(catalog).split('=',1)[1].strip().rstrip(';'))
        for row in raw['streams']:
            if row['key']=='2160':row['src']='ultra/film.m3u8'
            if row['key']=='1080':
                skip.add(base/row['src']);row['src']=raw['fast']['src']
        new=publish_asset('catalogue','window.P15 = '+json.dumps(raw,ensure_ascii=False,separators=(',',':'))+';\n')
        page=exact(page,file(catalog),new)
        skip.add(catalog)
        code=one('screen.*.js');skip.add(code)
        js=exact(text(code),'}else{film.src=stream.src;film.load()}',""" }else if(stream.key==='2160'){
      feed=window.openCinemaStream(film,stream.src,want,()=>{
        if(source===stream){
          const t=want??film.currentTime;
          sel.value='1080';notify('已切换到 1080P');
          swap(findTrack('1080'),t,doResume||!film.paused)
        }
      });
    }else{film.src=stream.src;film.load()}""")
        page=exact(page,file(code),publish_asset('screen',js))
        page=page.replace(file(high),file_url).replace('download="Senna_Showcase_4K.mp4"','rel="noopener"')
        page=page.replace(file(one('senna-1080p.*.mp4')),raw['fast']['src'])
        page=re.sub(r'<a class="back"[^>]*>.*?</a>',f'<a class="back" href="{repo}" aria-label="GitHub 仓库"><svg><use href="#arrow"/></svg><span>GitHub</span></a>',page,flags=re.S,count=1)
        page=page.replace('<div class="foot-links">',f'<div class="foot-links"><a href="{release}">工程下载</a>')
    else:
        m=json.loads(text(root/'Web/manifest.json'))
        for row in m['films'][0]['tracks']:
            if row['q']==2160:row['src']='ultra/film.m3u8'
        main=one('main.*.js');skip.add(main)
        scripts=root/'Web/scripts/starship'
        js=exact(text(scripts/'main.mjs'),'__EXHIBIT__',json.dumps(m,ensure_ascii=False,separators=(',',':')))
        js=exact(js,"if(adaptive&&feed){feed.aim(sec);return}","if(adaptive&&feed&&!feed.hls){feed.aim(sec);return}")
        js=exact(js,"}else player.src=video.src;","""}else if(video.q===2160){
    feed=window.openCinemaStream(player,video.src,sec,()=>{
      if(!feed?.hls)return;
      quality.value=String(info.tracks.findIndex(d=>d.q===1080));
      quality.onchange()
    });
    feed.hls=true;
  }else player.src=video.src;""")
        for module in ['views','stream-client']:
            path=publish_asset(module,text(scripts/(module+'.mjs')))
            js=exact(js,'./'+module+'.mjs','./'+Path(path).name)
        page=exact(page,file(main),publish_asset('main',js))
        page=re.sub(r'<a class="home"[^>]*>.*?</a>',f'<a class="home" href="{repo}" aria-label="GitHub 仓库"><svg class="back"><use href="#next"/></svg>GitHub</a>',page,count=1)
        page=page.replace('<div class="credits-links">',f'<div class="credits-links"><a href="{release}">工程下载</a><a href="{file_url}">下载 4K 正片</a>')
    for p in sorted(base.rglob('*')):
        if p in skip or not p.is_file() or p==base/'index.html':continue
        assert p.stat().st_size<100_000_000,p.name
        copy(p,target/file(p))
    for key in ['hls-route.js','hls.light.min.js','HLS-LICENSE.txt']:copy(src/key,target/'files'/key)
    page=page.replace('<head>','<head>\n  <link rel="canonical" href="'+homepage+'">\n  <meta property="og:url" content="'+homepage+'">',1)
    page=page.replace('property="og:image" content="files/', 'property="og:image" content="'+homepage+'files/')
    # Preserve script order for both classic scripts and deferred modules.
    page=page.replace('<script ', '<script defer src="files/hls.light.min.js"></script>\n  <script defer src="files/hls-route.js"></script>\n  <script ',1)
    layout=""".credits-links{max-width:100%;flex-wrap:wrap}.foot-links{flex-wrap:wrap}
@media(max-width:780px){.credits{grid-template-columns:minmax(0,1fr)}.credits-links{display:flex;row-gap:5px;column-gap:20px;flex-wrap:wrap}.credits-links a{gap:6px}.foot-links{gap:12px}.credits p{overflow-wrap:anywhere}}
@media(max-width:500px){.credits-links{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));width:100%;padding-top:5px}.credits-links a{min-height:38px}.foot-links a{font-size:12px}}
"""
    save(target/'files/links.css',layout)
    page=page.replace('</head>','  <link rel="stylesheet" href="files/links.css">\\n</head>'.replace('\\n','\n'),1)
    save(target/'index.html',page)
    save(target/'.nojekyll','')
    print(name,len([p for p in target.rglob('*') if p.is_file()]),'files',sum(p.stat().st_size for p in target.rglob('*') if p.is_file()),'bytes',flush=True)
if __name__=='__main__':build()