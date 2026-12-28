"""Compile the offline entry page. Python 3.10+, standard library only.
Run from an extracted project after making the preview JPGs. The site uses
relative links. No HTTP service, fetch(), CDN, analytics or external fonts.
"""
from pathlib import Path
from html import escape as esc
from urllib.parse import quote
import base64,csv,struct,os,sys,re,json,argparse,posixpath
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
src=here.parent
root=src.parent
sys.path.insert(0,str(src))
from film_plan import PLAN
from encode import GUIDE

KIT='Desktop_1-200/'
BOOK='output/pdf/Starship_F5_Atlas.pdf'
PAGES=[
    ('使用说明.md','星舰总装'),
    ('Exploded/说明.md','部件拆解'),
    ('Starbase/说明.md','发射场与返场'),
    (KIT+'装配指南.md','桌面模型'),
    ('Flight/说明.md','飞行场景'),
    ('Source/重新生成.md','源文件与重建')]
DESKTOP=[
    ('Exploded','十四件分解'),('Assembled','带底座合装'),('Reverse','背风面'),
    ('Bases','喷口与定位孔'),('Joint','分离环与接口'),('Hinges','栅格舵和翼根'),
    ('Nose','鼻锥瓦纹'),('Stand','展示底座'),('Fit','插销与侧槽试配')]
PLATES=[
    ('lee','整箭背风面'),('wind','整箭迎风面'),('section','全长纵剖'),
    ('s30_end','飞船底视'),('b12_end','助推器底视'),('hsr_end','分离环俯视'),
    ('split','级间分解'),('forward','前翼热防护'),('pair','两种猛禽'),
    ('coupon','隔热层样件'),('back','单片瓦背面')]
def read(p):return p.read_text(encoding='utf-8-sig').strip()
def inline_photo(p):
    buf=p.read_bytes()
    assert buf.startswith(b'\xff\xd8') and buf.endswith(b'\xff\xd9'),p
    return 'data:image/jpeg;base64,'+base64.b64encode(buf).decode('ascii')
def relative(path):
    if path=='打开星舰.html':return args.out
    if args.draft and (args.draft/path).exists():return args.draft/path
    p=root/path
    if not p.exists():raise FileNotFoundError(str(p))
    return p
def href(path):
    file=relative(path)
    return quote(Path(os.path.relpath(file,args.out.parent)).as_posix(),safe='/._-')+('/' if file.is_dir() else '')
def safe(path):
    key=posixpath.normpath(path)
    assert '..' not in key.split('/') and not key.startswith(('/','\\')),path
    return key

def get_images():
    studies=json.loads(read(root/'Exploded/Studies.json'))['studies']
    flight={r['code']:r for r in json.loads(read(root/'Flight/Timeline.json'))['shots']}
    groups={'main':('Views/',json.loads(read(src/'Viewer/gallery.json'))),
            'studies':('Exploded/Views/',[(d['stem'],d['title']+'拆解') for d in studies]),
            'pad':('Starbase/Views/',json.loads(read(src/'Starbase/gallery.json')).items()),
            'flight':('Flight/Views/',[(d['stem'],d['title']) for d in flight.values()]),
            'kit':(KIT,DESKTOP),'ortho':('Ortho/',PLATES)}
    shots=[]
    for group,(prefix,rows) in groups.items():
        for i,(stem,name) in enumerate(rows,1):
            file=prefix+stem+'.png'
            loc=relative(file)
            with loc.open('rb') as f:
                sig=f.read(24)
                assert sig[:8]==b'\x89PNG\r\n\x1a\n',file
                width,height=struct.unpack('>II',sig[16:24])
            code=stem.split('_')[0] if group in ('main','pad','studies','flight') else ('P' if group=='kit' else 'O')+str(i).zfill(2)
            small=inline_photo(args.photos/group/(stem+'.jpg'))
            shots.append(dict(group=group,id=code,name=name,file=file,src=href(file),w=width,h=height,
                         size=loc.stat().st_size,small=small))
            if group=='flight':
                marker=flight[code]
                shots[-1].update(stage=int(marker['scene'][:2]),frame=marker['frame'])
    assert len(shots)==len({s['id'] for s in shots})==112
    lookup={s['id']:s for s in shots}
    for codes,words in json.loads(read(here/'topics.json')).items():
        for code in codes.split():
            item=lookup[code]
            item['tags']=item.get('tags','')+' '+words
    return shots

def get_files():
    rows=[]
    def add(cat,key,label,ext='',title=''):
        p=relative(key)
        rows.append(dict(group=cat,file=key,name=label,href=href(key),ext=ext or p.suffix[1:].upper(),
                         size=p.stat().st_size if p.is_file() else 0,description=title))
    add('root','Starship_F5.blend','星舰总工程',title='4 个场景，含剖视、猛禽与隔热瓦样件')
    add('root','Starship_3D.html','高清三维查看器',title='独立离线，可搜索 651 个网格对象')
    add('root','Starship_Sections.html','整箭横剖工具',title='沿轴线切片、查找网格和保存 SVG')
    add('root','Starship_F5_HD.glb','高清可动总装',title='完整分件、18 张内嵌贴图、分级和翼面动画')
    add('root','Starship_F5.glb','轻量可动总装',title='约 210 万个三角面，含分级和翼面动画')
    add('root','Starship_Showcase.mp4','星舰建模成果展示片',title='2 分 18 秒，含提示词、制作计时与配乐')
    add('root','Starship_F5.mp4','4K 展示片',title='70 秒，19 个章节，可选中文字幕')
    add('root',BOOK,'A3 比例图册',title='3 页，按实际大小打印')
    for n,label,t in [
        ('S30_Ship','星舰飞船 S30','3,104,549 个三角面'),
        ('HSR_Interstage','热分离环','288,848 个三角面'),
        ('B12_SuperHeavy','超级重型助推器 B12','7,249,152 个三角面'),
        ('Longitudinal_section','整箭纵剖','8,312,630 个三角面'),
        ('Raptor_pair','猛禽发动机对照','海平面型与真空型')]:
        add('parts','Components/'+n+'.glb',label,title=t)
    add('parts','TPS_detail.glb','热防护结构样件',title='七片瓦，含分层、合装与翻转动画')
    add('studies','Exploded/Parts_3D.html','部件拆解查看器',title='8 组拆解，含按机位查找和剖切')
    add('studies','Exploded/Exploded_F5.blend','可编辑拆解工程',title='8 个场景，含 502 个总装编号')
    add('studies','Exploded/Studies.json','拆解姿态表',title='偏移量、视角和对位虚线')
    add('studies','Exploded/说明.md','部件拆解操作说明',title='分层、编号、相机与编辑')
    add('pad','Starbase/Starbase_F5.blend','发射场工程',title='总装、捕获、暮色和返场瞬间')
    add('pad','Starbase/Starbase_3D.html','双臂回收查看器',title='双场景，滑动时间轴看接口与捕获')
    add('pad','Starbase/Launch.glb','整箭与发射台',title='含服务臂和两处快拆')
    add('pad','Starbase/B12_Return.mp4','B12 返场短片',title='8 秒竖屏，三维跟拍双臂捕获')
    add('pad','Starbase/Recovery.glb','助推器与捕获臂',title='含滑架、液压杆和接触动画')
    add('flight','Flight/Flight_F5.blend','星舰飞行工程',title='3 个场景，热分离、滑行和再入')
    add('flight','Flight/Timeline.json','飞行镜头表',title='12 个机位的场景、帧数与焦距')
    add('flight','Flight/说明.md','飞行场景说明',title='光照、翼缘、尾焰和机位导航')
    add('kit',KIT+'Assembly_1-200.blend','桌面模型工程',title='三个场景，使用实际 STL 几何体')
    add('kit',KIT+'Assembly_3D.html','三维装配手册',title='内嵌单件与排板')
    add('kit',KIT+'Assembly_1-200.3mf','整件合装参照',title='供核对装配方向')
    for p,n,info in [('Test_fit/Test_fit','试配板','建议首先检查'),
             ('Plates/A_Booster','A 板','助推器、栅格舵与分离环'),
             ('Plates/B_Ship','B 板','飞船与四片襟翼'),
             ('Plates/C_Base','C 板','展示底座')]:
        add('kit',KIT+p+'.3mf',n,title=info)
    with (root/KIT/'Parts.csv').open(encoding='utf-8-sig',newline='') as f:
        data=csv.reader(f);next(data)
        for key,name,count,*_ in data:
            sub='Test_fit' if key.startswith('Test_') else 'STL'
            add('stl',KIT+sub+'/'+key+'.stl',name,title='× '+count+'    /    mm')
    for key,n in [('Parts_index.csv','网格对象索引'),('Tile_index.csv','防热瓦索引'),
                  (KIT+'Parts.csv','桌面版零件清单'),(KIT+'Layout.json','桌面版装配矩阵'),
                  ('Starbase/SceneStats.json','发射场相机及几何记录'),('ModelStats.json','主工程统计'),
                  ('WebStats.json','便携模型统计'),('Source/select_part.py','Blender 部件定位'),
                  ('Source/select_tile.py','Blender 瓦片定位')]:
        add('data',key,n)
    add('data','星舰导航.py','Blender 中文导航面板',title='可选脚本，含分组、瓦片反查和 48 个机位')
    add('data','Source/','完整建模、导出与网页源文件','DIR')
    return rows

def chapters():
    time=0;result=[]
    for (heading,seconds,*_),caption in zip(PLAN,GUIDE):
        cn,en=(x.strip() for x in heading.split('·',1))
        result.append(dict(t=time,end=time+seconds,name=cn,en=en,caption=caption))
        time+=seconds
    assert len(result)==19 and time==70
    return result

# The project notes use a narrow, escaped subset of Markdown. Original files
# remain available as text next to the Blender projects.
def guide(index):
    filename,title=PAGES[index]
    names={key:j for j,(key,_) in enumerate(PAGES)}
    out=[];lines=read(root/filename).splitlines()
    def inline(txt):
        def tag(m):
            raw=m[0]
            if raw.startswith('`'):return '<code>'+esc(raw[1:-1])+'</code>'
            if raw.startswith('**'):return '<b>'+esc(raw[2:-2])+'</b>'
            label,url=raw.lstrip('!')[1:-1].split('](',1)
            label=esc(label)
            if url.startswith('https://'):
                return '<a rel="noreferrer noopener" target="_blank" href="'+esc(url)+'">'+label+' ↗</a>'
            name=safe(posixpath.join(posixpath.dirname(filename),url))
            if raw.startswith('!'):
                pic=next(s for s in photos if s['file']==name)
                return '<button class="doc-image" data-img="'+pic['id']+'"><img loading="lazy" alt="'+label+'" src="'+pic['small']+'"></button>'
            extra=' target="_blank" rel="noopener"'
            if name in names:extra=' data-note="'+str(names[name])+'"'
            if name.endswith('.png'):
                pic=next(s for s in photos if s['file']==name)
                extra=' data-img="'+pic['id']+'"'
            return '<a href="'+href(name)+'"'+extra+'>'+label+'</a>'
        rx=r"`[^`]+`|\*\*[^*]+\*\*|!?\[[^\]]+\]\([^)]+\)"
        pieces=[];prev=0
        for s in re.finditer(rx,txt):
            pieces.extend((esc(txt[prev:s.start()]),tag(s)))
            prev=s.end()
        return ''.join(pieces)+esc(txt[prev:])
    def islist(t):return re.match(r'^(?:-|\d+[.])\s+',t)
    i=0
    while i<len(lines):
        v=lines[i].strip()
        if not v:i+=1;continue
        if v.startswith('```'):
            i+=1;code=[]
            while i<len(lines) and not lines[i].startswith('```'):
                code.append(esc(lines[i]));i+=1
            out.append('<pre tabindex="0"><code>'+'\n'.join(code)+'</code></pre>')
        elif v.startswith('#'):
            depth=min(4,len(v)-len(v.lstrip('#'))+1)
            out.append(f'<h{depth}>'+inline(v.lstrip('# '))+f'</h{depth}>')
        elif v.startswith('|'):
            out.append('<div class="scroll"><table>')
            k=0
            while i<len(lines) and lines[i].startswith('|'):
                row=lines[i].strip().strip('|').split('|')
                if k!=1:
                    cell='th' if k==0 else 'td'
                    out.append('<tr>'+''.join('<'+cell+'>'+inline(x.strip())+'</'+cell+'>' for x in row)+'</tr>')
                k+=1;i+=1
            out.append('</table></div>')
            continue
        elif islist(v):
            kind='ul' if v.startswith('-') else 'ol'
            out.append('<'+kind+'>')
            while i<len(lines) and islist(lines[i]):
                out.append('<li>'+inline(lines[i][islist(lines[i]).end():])+'</li>')
                i+=1
            out.append('</'+kind+'>')
            continue
        elif v.startswith('!['):out.append(inline(v))
        else:out.append('<p>'+inline(v)+'</p>')
        i+=1
    return dict(name=title,src=href(filename),html=''.join(out))

def pack():
    global photos
    photos=get_images()
    files=get_files()
    large={}
    for k in ('01','04','20','37'):
        stem=next(Path(s['file']).stem for s in photos if s['id']==k)
        large[k]=inline_photo(args.hero/(stem+'.jpg'))
    notes=[guide(i) for i in range(len(PAGES))]
    feature=json.loads(read(src/'Showcase'/'chapters.json'))
    subtitles=json.loads(read(src/'Showcase'/'captions.json'))
    dataset=dict(feature=feature,featureText=subtitles,rows=files,photos=photos,hero=large,notes=notes,chapters=chapters())
    data=json.dumps(dataset,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003C')
    html=read(here/'index.html')
    for marker,payload in [('<!--STYLES-->',read(here/'catalog.css')),('<!--DATA-->',data),('<!--SCRIPT-->',read(here/'catalog.js'))]:
        assert html.count(marker)==1
        html=html.replace(marker,payload)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(html,encoding='utf-8',newline='\n')
    print(len(photos),'photos,',len(files),'files,',len(notes),'guides,',args.out.stat().st_size,'bytes',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--photos',type=Path,required=True)
    p.add_argument('--hero',type=Path,default=src/'Viewer'/'thumbs')
    p.add_argument('--out',type=Path,default=root/'打开星舰.html')
    p.add_argument('--draft',type=Path,help='Optional alternate assets for development tests')
    args=p.parse_args()
    if args.draft and args.out.resolve().parent==root:
        p.error('Select a separate directory for a test build')
    pack()
