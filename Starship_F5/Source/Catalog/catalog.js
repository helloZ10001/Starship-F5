/* No local network requests are required. All previews live in the manifest.
 * Full resolution assets are decoded one at a time from the extracted project.
 */
'use strict';
const $=id=>document.getElementById(id), all=(query,root=document)=>Array.from(root.querySelectorAll(query));
const {photos,hero,rows,notes,chapters,feature,featureText}=JSON.parse($('manifest').textContent);
$('manifest').remove();
const byID=new Map(photos.map(v=>[v.id,v]));
const byName=new Map(rows.map(v=>[v.file,v]));
const path=name=>byName.get(name).href;
const symbol=id=>'<svg aria-hidden="true"><use href="#i-'+id+'"/></svg>';
const zz=k=>String(k).padStart(2,'0');
const size=length=>length<1024?length+' B':length<1048576?(length/1024).toFixed(0)+' KB':(length/1048576).toFixed(1)+' MB';
const active=(item,flag)=>flag?item.setAttribute('aria-current','true'):item.removeAttribute('aria-current');
function link(a,file){
    a.href=path(file);
    if(!a.hasAttribute('download')){a.target='_blank';a.rel='noopener'}
}
for(let a of all('[data-path]'))link(a,a.dataset.path);
$('masterSize').textContent=size(byName.get('Starship_F5.blend').size);
const covers=all('[data-cover]');
function activatePose(id){
    const item=byID.get(id);
    $('cover').alt=item.name+' · 三维渲染';
    $('cover').src=hero[id];
    document.querySelector('.poses .expand').dataset.img=id;
    for(let b of covers)b.setAttribute('aria-pressed',String(b.dataset.cover===id));
}
for(let button of covers)button.onclick=()=>activatePose(button.dataset.cover);
activatePose('01');
const nav=all('#mainNav a').map(a=>[a,document.querySelector(a.getAttribute('href'))]);
function locationBar(){
    const limit=$('top').offsetHeight+innerHeight*.24;
    let selected=0;
    if(document.documentElement.scrollHeight-scrollY-innerHeight<4)selected=nav.length-1;
    else nav.forEach(([,section],i)=>{if(section.getBoundingClientRect().top<=limit)selected=i});
    nav.forEach(([link],j)=>active(link,j===selected));
}
addEventListener('scroll',locationBar,{passive:true});addEventListener('resize',locationBar);
const cards=[
 ['12','01　/　S30 + B12','星舰与超级重型助推器','分开两级与热分离环。按 D 载入高清网格，按 B 查部件编号，按 T 定位防热瓦。','Starship_3D.html','Starship_F5.blend','总装说明'],
 ['E01','02　/　COMPONENTS','八组部件拆解','拖动时间轴展开猛禽与翼面。按 4 打开助推器动力舱，点机位图可查看任意一台发动机。','Exploded/Parts_3D.html','Exploded/Exploded_F5.blend','拆解说明'],
 ['F01','03　/　STARBASE','发射场与双臂回收','观察发射台接头滑开。按 X 切换到回收场景，再按 3 看捕获销与承托轨面。','Starbase/Starbase_3D.html','Starbase/Starbase_F5.blend','场景说明'],
 ['P01','04　/　1:200','桌面装配模型','拆开 14 件模型，试装插销和翼根，查看 STL 分件和 3MF 排板。尚未实物试打。','Desktop_1-200/Assembly_3D.html','Desktop_1-200/Assembly_1-200.blend','装配指南']
];
function create(tag,classname='',content=''){
    const x=document.createElement(tag);
    if(classname)x.className=classname;
    if(content)x.textContent=content;
    return x;
}
for(const [i,[key,sub,title,text,view,blend,note]] of cards.entries()){
    const item=create('article','shelf'),picture=create('a','cover-link');
    link(picture,view);picture.setAttribute('aria-label','打开'+title);
    const pic=create('img');pic.src=byID.get(key).small;pic.alt='';picture.append(pic);
    const arrow=create('span','ghost');arrow.innerHTML=symbol('open');picture.append(arrow);
    const copy=create('div','summary'),h=create('h3'),label=create('a','',title);
    link(label,view);h.append(label);
    const controls=create('div','rowlinks');
    const x=create('a','text-link'),y=create('a','text-link'),z=create('button','text-link',note);
    link(x,view);x.innerHTML='进入三维 '+symbol('arrow');y.setAttribute('download','');link(y,blend);
    y.innerHTML='Blender '+symbol('save');y.title='另存 '+blend;
    z.dataset.note=i;controls.append(x,y,z);
    copy.append(create('div','kicker',sub),h,create('p','',text),controls);
    item.append(picture,copy);$('shelves').append(item);
}

// The orthographic camera covers 128 m. The rocket occupies the middle 121 m.
const blade=$('cut'),rails=blade.parentElement;
$('sideShell').src=byID.get('O01').small;
$('sideCut').src=byID.get('O03').small;
function slide(z){
    blade.value=Math.max(0,Math.min(121,z));
    z=Number(blade.value);
    const fmt=z.toFixed(3);
    rails.style.setProperty('--x',100*(z+3.5)/128+'%');
    $('cutZ').textContent='Z  '+fmt+' m';
    $('openSection').href=path('Starship_Sections.html')+'#z='+fmt;
    blade.setAttribute('aria-valuetext',fmt+' 米');
}
function scrub(e){
    const r=rails.getBoundingClientRect();
    slide((e.clientX-r.left)*128/r.width-3.5);
}
blade.onpointerdown=e=>{
    e.preventDefault();blade.setPointerCapture(e.pointerId);scrub(e)
};
blade.onpointermove=e=>{if(blade.hasPointerCapture(e.pointerId))scrub(e)};
blade.oninput=()=>slide(Number(blade.value));
blade.onkeydown=e=>{
    if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
        e.preventDefault();const d=['ArrowLeft','ArrowDown'].includes(e.key)?-1:1;
        slide(Number(blade.value)+d*(e.shiftKey?.001:.1));
    }
};
slide(67.81);

// Movie. Some browsers omit the text track in MP4 containers on local pages.
// Use the authored cue sheet for the browser track, leaving the MP4 untouched.
const video=$('movie'),list=$('playlist'),cc=$('toggleCaption');
video.poster=hero['20'];video.src=path('Starship_F5.mp4');
const time=t=>zz(Math.floor(t/60))+':'+zz(Math.floor(t)%60)+(t%1===0?'':'.5');
const lines=chapters.map(({t,name,caption},k)=>{
    const row=create('button','line');
    row.type='button';row.title=caption;
    row.append(create('span','num',zz(k+1)),create('span','',name),create('time','',time(t)));
    row.onclick=()=>playAt(t);list.append(row);return row;
});
const captions=video.addTextTrack('subtitles','简体中文 · 模型说明','zh-CN');
let index=-1,subtitle=true,userBrowsing=0;
if(window.VTTCue){
    captions.mode='hidden';
    for(const p of chapters)captions.addCue(new VTTCue(p.t+.1,p.end-.112,p.caption));
}else{cc.hidden=true;subtitle=false}
function applyCaption(){
    for(const track of Array.from(video.textTracks))track.mode=track===captions&&subtitle?'showing':'disabled';
    cc.setAttribute('aria-pressed',String(subtitle));
}
cc.onclick=()=>{subtitle=!subtitle;applyCaption()};
video.addEventListener('loadedmetadata',applyCaption);
video.textTracks.addEventListener('change',()=>{
    subtitle=Array.from(video.textTracks).some(t=>t.mode==='showing');
    cc.setAttribute('aria-pressed',String(subtitle));
});
applyCaption();
function syncMovie(){
    let i=chapters.findIndex(c=>video.currentTime+1e-4<c.end);
    if(i<0)i=chapters.length-1;
    if(i===index)return;
    index=i;
    lines.forEach((l,k)=>active(l,i===k));
    const selected=lines[i];
    $('nowTitle').textContent=zz(i+1)+'　'+chapters[i].name;
    if(performance.now()>userBrowsing){
        const delta=selected.getBoundingClientRect().top-list.getBoundingClientRect().top;
        if(delta<0||delta+selected.offsetHeight>list.clientHeight)
            list.scrollTop+=delta-(list.clientHeight-selected.offsetHeight)*.5;
    }
}
list.onwheel=list.ontouchmove=()=>userBrowsing=performance.now()+1800;
async function playAt(t){
    $('bigPlay').hidden=true;$('movieIssue').hidden=true;
    if(t!==undefined)video.currentTime=t+.001;
    try{await video.play()}
    catch(err){
        if(err.name==='AbortError')return;
        if(video.error)$('movieIssue').hidden=false;
        else if(video.paused)$('bigPlay').hidden=false;
    }
}
$('bigPlay').onclick=()=>playAt();
$('watch').onclick=()=>{playAt(video.ended?0:undefined)};
video.addEventListener('play',()=>{$('bigPlay').hidden=true});
video.addEventListener('ended',()=>{$('bigPlay').hidden=false});
video.addEventListener('error',()=>{$('bigPlay').hidden=true;$('movieIssue').hidden=false});
new ResizeObserver(()=>{index=-1;syncMovie()}).observe(list);
video.addEventListener('timeupdate',syncMovie);
video.addEventListener('seeked',syncMovie);
syncMovie();

// The flight selector uses the exact saved marker frames.
const flightPicks=['H02','H05','H12'],flightNames=['热分离','滑行','再入'];
const flightFrames=photos.filter(item=>item.group==='flight');
function flightChoice(item){
    const stage=item.stage;
    const newStage=$('flightTakes').dataset.stage!==String(stage);
    flightPicks[stage-16]=item.id;
    $('flightTakes').dataset.stage=String(stage);
    if(newStage){
        $('flightTakes').replaceChildren();
        for(const take of flightFrames.filter(f=>f.stage===stage)){
            const b=create('button','');
            b.type='button';b.dataset.shot=take.id;
            b.append(create('span','',take.id),create('b','',take.name),create('small','',take.frame+' 帧'));
            b.onclick=()=>flightChoice(take);
            $('flightTakes').append(b);
        }
        all('#flightActs button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===stage-16)));
    }
    for(const b of all('#flightTakes button'))b.setAttribute('aria-pressed',String(b.dataset.shot===item.id));
    $('flightPreview').dataset.img=item.id;
    $('flightStill').src=item.small;$('flightStill').alt=item.id+' '+item.name+'，打开原图';
}
flightNames.forEach((name,i)=>{
    const b=create('button');b.type='button';b.append(create('span','',String(i+16)),name);
    b.onclick=()=>flightChoice(byID.get(flightPicks[i]));
    $('flightActs').append(b);
});
flightChoice(byID.get('H12'));

// Album and file lists. The search fields look across all tabs in their group.
function switcher(id,names,change){
    const options=Object.keys(names).map(key=>{
        const b=create('button'),[label,tally]=names[key];b.textContent=label;
        b.type='button';b.dataset.group=key;
        if(tally)b.append(create('span','',String(tally)));
        b.onclick=()=>change(key);$(id).append(b);
        return b;
    });
    return key=>{for(const b of options)b.setAttribute('aria-pressed',String(b.dataset.group===key))};
}
function key(s){
    return s.normalize('NFKC').toLowerCase().replace(/[\s_./·+：—-]+/g,'')
        .replaceAll('隔热','防热').replaceAll('喷管','喷口').replaceAll('隔断','隔板')
        .replaceAll('猛禽二代','猛禽').replaceAll('推进器','助推器');
}
function matches(item,q){
    if(!q)return true;
    if(item.ext&&rows.some(r=>r.ext.toLowerCase()===key(q)))return item.ext.toLowerCase()===key(q);
    if(item.id&&byID.has(q.toUpperCase()))return item.id===q.toUpperCase();
    const text=key([item.tags||'',item.name,item.file,item.id||'',item.description||'',item.ext||''].join(' '));
    return q.trim().split(/\s+/).every(t=>text.includes(key(t)));
}
let album='main',fileGroup='root',items=[],shown=0;
const highlightAlbum=switcher('albums',{main:['星舰',48],studies:['拆解',8],pad:['发射场',24],flight:['飞行',12],kit:['桌面版',9],ortho:['透明图',11]},g=>{album=g;$('query').value='';showShots()});
const highlightType=switcher('filters',{root:['总工程'],parts:['高清分件'],studies:['拆解'],pad:['发射场'],flight:['飞行'],kit:['桌面版'],stl:['STL'],data:['索引与源码']},g=>{fileGroup=g;$('lookup').value='';showRecords()});
function showPage(){
    const end=Math.min(shown+12,items.length);
    while(shown<end){
        const pic=items[shown++],b=create('button','shot'),thumb=create('span','thumb '+pic.group);
        const image=create('img');
        image.alt='';image.loading='lazy';image.decoding='async';image.src=pic.small;
        thumb.append(image,create('span','mini',pic.w+' × '+pic.h),create('span','glass'));
        const c=create('span','caption');
        c.append(create('span','code',pic.id),create('span','',pic.name));
        b.append(thumb,c);b.title=pic.file;b.setAttribute('aria-label',pic.id+' '+pic.name+'，查看原图');
        b.onclick=()=>openShot(pic,items);$('gallery').append(b);
    }
    $('more').hidden=shown>=items.length;
    $('more').textContent='显示更多　'+shown+' / '+items.length;
}
function showShots(){
    const q=$('query').value.trim();highlightAlbum(q?'':album);
    items=photos.filter(r=>q?matches(r,q):r.group===album);
    shown=0;$('gallery').replaceChildren();$('noImages').hidden=!!items.length;
    showPage();
}
function showRecords(){
    const q=$('lookup').value.trim();
    const set=rows.filter(r=>q?matches(r,q):r.group===fileGroup);
    highlightType(q?'':fileGroup);$('records').replaceChildren();
    $('noRecords').hidden=!!set.length;
    for(const r of set){
        const a=create('a','record'),c=create('div','ref'),target=['HTML','PDF','DIR'].includes(r.ext);
        a.href=r.href;
        if(target){a.target='_blank';a.rel='noopener'}else a.setAttribute('download','');
        a.title=(target?'打开 ':'另存 ')+r.file;
        c.append(create('b','',r.name),create('small','',r.file));
        const icon=create('span','download');icon.innerHTML=symbol(target?'open':'save');
        a.append(create('span','ext',r.ext==='DIR'?'文件夹':r.ext),c,
           create('span','detail',r.description),create('span','filesize',r.size?size(r.size):''),icon);
        $('records').append(a);
    }
}
$('query').oninput=showShots;$('lookup').oninput=showRecords;
$('more').onclick=()=>{const n=shown;showPage();$('gallery').children[n]?.focus({preventScroll:true})};
$('clearFiles').onclick=()=>{$('lookup').value='';showRecords();$('lookup').focus()};
$('clearImages').onclick=()=>{$('query').value='';showShots();$('query').focus()};
showShots();showRecords();

// Formatted local guides, including relative links back to the gallery.
const reader=$('reader'),lightbox=$('lightbox');
const highlightNote=switcher('bookTabs',Object.fromEntries(notes.map((n,i)=>[String(i),[n.name]])),i=>openNote(+i));
function openNote(i){
    const n=notes[i];highlightNote(String(i));$('article').innerHTML=n.html;
    $('plain').href=n.src;$('article').scrollTop=0;
    if(!reader.open){video.pause();reader.showModal();$('article').focus({preventScroll:true})}
}
document.addEventListener('click',e=>{
    const target=e.target.closest('[data-dismiss],[data-note],[data-img]');
    if(!target)return;
    if(target.matches('[data-dismiss]')){target.closest('dialog').close();return}
    if(e.button||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();
    if(target.hasAttribute('data-note'))openNote(+target.dataset.note);
    else{
        const pic=byID.get(target.dataset.img);
        openShot(pic,photos.filter(p=>p.group===pic.group));
    }
});
reader.addEventListener('click',e=>{
    if(e.target!==reader)return;
    const r=reader.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)reader.close();
});

// Native-size inspection with a cursor anchor, swipe and two-finger zoom.
const pane=$('pan'),img=$('fullImage'),state={x:0,y:0,z:1,fit:1,w:1,h:1},fingers=new Map();
let showList=[],position=0,shot=null,token=0,gesture=null,prevTap=0,loader=null;
const lim=(v,low,high)=>Math.max(low,Math.min(high,v));
function frameImage(){
    const {z,w,h}=state;
    const bx=Math.max(0,(shot.w*z-w)*.5),by=Math.max(0,(shot.h*z-h)*.5);
    state.x=lim(state.x,-bx,bx);state.y=lim(state.y,-by,by);
    const left=(w-shot.w*z)*.5+state.x,top=(h-shot.h*z)*.5+state.y;
    img.style.transform='translate3d('+left+'px,'+top+'px,0) scale('+z+')';
    $('ratio').textContent=Math.round(z*100)+'%';
    pane.classList.toggle('zoomed',z>state.fit+.00001);
    $('shrink').disabled=z<=state.fit+.00001;
    $('enlarge').disabled=z>=4;
}
function fit(){
    if(!shot||!lightbox.open)return;
    const w=pane.clientWidth,h=pane.clientHeight;
    if(w<2||h<2)return;
    state.w=w;state.h=h;
    state.z=state.fit=Math.min(1,w/shot.w,h/shot.h);
    state.x=state.y=0;frameImage();
}
function zoom(z,a=0,b=0,slideX=0,slideY=0){
    z=lim(z,state.fit,4);
    state.x=a-(a-state.x)*z/state.z+slideX;
    state.y=b-(b-state.y)*z/state.z+slideY;
    state.z=z;frameImage();
}
function togglePixel(x=0,y=0){
    if(state.z>state.fit+.0001)fit();
    else zoom(state.fit<.97?1:2,x,y);
}
function showPhoto(to){
    if(!showList.length)return;
    position=(to+showList.length)%showList.length;
    const which=++token;
    const item=shot=showList[position];
    fingers.clear();gesture=null;prevTap=0;
    $('count').textContent=(position+1)+' / '+showList.length;
    $('photoIndex').textContent=item.id;$('photoTitle').textContent=item.name+(item.stage?'　·　场景 '+item.stage+' / '+item.frame+' 帧':'');
    $('dimensions').textContent=item.w+' × '+item.h+' px　 /　 PNG　 /　 '+size(item.size);
    const galleryToStudy={
        '05':5,'06':5,'07':8,'08':8,'09':8,'10':3,'12':4,'13':4,'14':4,'17':7,'18':7,'21':3,'22':7,
        '23':7,'24':5,'25':1,'26':1,'27':2,'28':1,'34':5,'35':5,'36':8,'40':4,'42':5,'45':4,'46':1,'47':1,'48':8,
        O04:3,O05:4,O06:8,O07:8,O08:5,O09:2
    };
    const part=item.group==='studies'?item.id:galleryToStudy[item.id]?'E'+zz(galleryToStudy[item.id]):'';
    const galleryToScene={
        '01':'0.0','02':'0.1','03':'1.0','04':'1.1','11':'2.0','15':'2.3','16':'1.3','19':'0.2',
        '20':'0.3','29':'6.0','30':'6.2','31':'6.3','32':'6.1','33':'6.0','37':'cut','38':'cut','39':'cut','41':'1.3',
        O01:'0.0',O02:'0.1',O03:'cut',O10:'6.0',O11:'6.2',
        H01:'0.0',H02:'3.0',H03:'0.3',H04:'0.3',H05:'1.0',H06:'4.1',H07:'1.2',H08:'1.1',H09:'1.1',H10:'1.1',H11:'1.1',H12:'1.1'
    };
    const pick=$('inspectPhoto'),view=galleryToScene[item.id];
    let target='',label='';
    if(part){target=path('Exploded/Parts_3D.html')+'#'+part;label='三维拆解'}
    else if(item.id==='43'||item.id==='44'){
        target=path('Starbase/Starbase_3D.html')+(item.id==='43'?'#pin=132':'#plate=A06');label='发射场';
    }
    else if(item.group==='pad'){target=path('Starbase/Starbase_3D.html')+'#plate='+item.id;label='发射场'}
    else if(item.group==='kit'){target=path('Desktop_1-200/Assembly_3D.html');label='桌面装配'}
    else if(view){target=path('Starship_3D.html')+(view==='cut'?'#cut':'#view='+view);label='三维模型'}
    pick.hidden=!target;
    if(target){
        pick.href=target;pick.querySelector('span').textContent=label;
        pick.title='打开 '+(part||item.id)+' 对应的'+label;
        pick.setAttribute('aria-label',pick.title);
    }else pick.removeAttribute('href');
    $('photoNew').href=$('photoSave').href=item.src;
    $('photoSave').download=item.file.split('/').at(-1);
    $('previous').disabled=$('next').disabled=showList.length===1;
    pane.classList.toggle('ortho',item.group==='ortho');
    $('contrast').hidden=item.group!=='ortho';
    pane.classList.remove('white');
    img.alt=item.name;img.style.width=item.w+'px';img.style.height=item.h+'px';img.src=item.small;
    const status=$('loadFlag');status.textContent='正在读取原图';status.hidden=false;
    fit();
    if(loader)loader.removeAttribute("src");
    const full=loader=new Image();
    full.onload=async()=>{
        try{await full.decode()}catch{}
        if(!lightbox.open||which!==token)return;
        img.src=full.src;status.hidden=true;
    };
    full.onerror=()=>{
        if(which!==token)return;
        status.textContent='原图文件未找到，当前为预览图';
    };
    full.src=item.src;
}
function openShot(pic,range){
    video.pause();
    if(!lightbox.open)lightbox.showModal();
    showList=range;showPhoto(showList.indexOf(pic));
}
lightbox.addEventListener('close',()=>{
    ++token;fingers.clear();shot=null;showList=[];gesture=null;
    img.removeAttribute('src');
    if(loader)loader.removeAttribute("src");loader=null;
});
$('previous').onclick=()=>showPhoto(position-1);
$('next').onclick=()=>showPhoto(position+1);
$('contain').onclick=fit;
$('shrink').onclick=()=>zoom(state.z/1.46);
$('enlarge').onclick=()=>zoom(state.z*1.46);
$('ratio').onclick=()=>zoom(1);
$('contrast').onclick=()=>pane.classList.toggle('white');
new ResizeObserver(()=>{if(lightbox.open)fit()}).observe(pane);
const cursor=e=>{
    const rect=pane.getBoundingClientRect();
    return [e.clientX-rect.left-rect.width*.5,e.clientY-rect.top-rect.height*.5];
};
pane.addEventListener('wheel',e=>{
    e.preventDefault();zoom(state.z*Math.exp(-lim(e.deltaY*(e.deltaMode?16:1),-180,180)*.0022),...cursor(e));
},{passive:false});
function two(){
    const [[x,y],[u,v]]=fingers.values();
    return [(x+u)/2,(y+v)/2,Math.max(1,Math.hypot(x-u,y-v))];
}
pane.onpointerdown=e=>{
    if(e.button!==0||fingers.size>=2)return;
    const p=cursor(e);fingers.set(e.pointerId,p);pane.setPointerCapture(e.pointerId);
    if(fingers.size===1)gesture={x:p[0],y:p[1],time:performance.now()};
    else gesture=null;
};
pane.onpointermove=e=>{
    const prev=fingers.get(e.pointerId);
    if(!prev)return;
    const next=cursor(e);
    if(fingers.size===2){
        const [a,b,d]=two();fingers.set(e.pointerId,next);
        const [x,y,len]=two();zoom(state.z*len/d,a,b,x-a,y-b);
    }else{
        fingers.set(e.pointerId,next);
        if(state.z>state.fit){
            state.x+=next[0]-prev[0];state.y+=next[1]-prev[1];frameImage();
        }
    }
};
pane.onpointerup=e=>{
    if(!fingers.delete(e.pointerId)||!gesture||fingers.size)return;
    const [x,y]=cursor(e),dx=x-gesture.x,dy=y-gesture.y,n=performance.now();
    if(Math.abs(dx)>54&&Math.abs(dx)>Math.abs(dy)*1.4&&state.z<=state.fit+.0001){
        showPhoto(position+(dx>0?-1:1));
    }else if(Math.hypot(dx,dy)<6&&n-gesture.time<450){
        if(e.pointerType==='mouse'||(prevTap&&n-prevTap<350)){togglePixel(x,y);prevTap=0}
        else prevTap=n;
    }
    gesture=null;
};
pane.onlostpointercapture=e=>{fingers.delete(e.pointerId)};
pane.onpointercancel=e=>{fingers.delete(e.pointerId);gesture=null};
document.addEventListener('keydown',e=>{
    if(!lightbox.open||e.ctrlKey||e.metaKey||e.altKey)return;
    const commands={ArrowLeft:()=>showPhoto(position-1),ArrowRight:()=>showPhoto(position+1),
        Home:()=>showPhoto(0),End:()=>showPhoto(showList.length-1),
        '+':()=>zoom(state.z*1.4),'=':()=>zoom(state.z*1.4),'-':()=>zoom(state.z/1.4),'1':()=>zoom(1),'0':fit};
    if(Object.hasOwn(commands,e.key)){e.preventDefault();commands[e.key]()}
});
locationBar();

// The short clip and the interactive mechanism both use frame 1 as origin.
// Image presentation callbacks preserve the exact displayed frame while
// playing. For manual seeking use a small positive offset inside the sample.
(()=>{
    const panel=$('returnPanel'),movie=$('reel'),range=$('reelScrub'),toggle=$('reelToggle');
    const total=240,fps=30;
    const beats=[[1,'接近','末段接近'],[32,'合拢','双臂合拢'],[105,'就位','双轨就位'],
                 [132,'接触','两侧捕获销接触'],[159,'承托','双臂承托'],[226,'下移','滑架与助推器下移']];
    let current=1,pending=0,schedule=0;
    movie.poster=byID.get('F01').small;
    movie.src=path('Starbase/B12_Return.mp4');
    function display(n){
        current=Math.max(1,Math.min(total,n));
        range.value=current;
        range.setAttribute('aria-valuetext','第 '+current+' 帧');
        $('returnNow').textContent=String(current).padStart(3,'0');
        $('reelPrev').disabled=current===1;
        $('reelNext').disabled=current===total;
        const beat=beats.findLastIndex(v=>current>=v[0]);
        $('returnMoment').textContent=beats[beat][2];
        marks.forEach((el,i)=>active(el,i===beat));
        for(let [id,mode] of [['inScene','return'],['atPin','pin']]){
            $(id).href=path('Starbase/Starbase_3D.html')+'#'+mode+'='+current;
            $(id).title='在三维场景中查看第 '+current+' 帧';
        }
    }
    function seek(n){
        movie.pause();display(n);
        if(movie.readyState<1){pending=current;movie.load();return}
        pending=0;
        movie.currentTime=(current-1+.1)/fps;
    }
    const marks=beats.map(([n,label,name])=>{
        const b=document.createElement('button');
        b.textContent=label;
        b.title=name+' · 第 '+n+' 帧';
        b.setAttribute('aria-label',b.title);
        b.onclick=()=>seek(n);
        $('returnEvents').append(b);
        return b;
    });
    function showToggle(){
        toggle.setAttribute('aria-label',movie.paused?'播放':'暂停');
        toggle.innerHTML=movie.paused?symbol('play'):symbol('pause');
    }
    function cycle(){
        if(!panel.open||movie.paused||schedule)return;
        if(movie.requestVideoFrameCallback){
            schedule=movie.requestVideoFrameCallback((now,meta)=>{
                schedule=0;
                if(!movie.paused&&panel.open)display(Math.round(meta.mediaTime*fps)+1);
                cycle();
            });
        }else schedule=requestAnimationFrame(()=>{
            schedule=0;
            if(!movie.paused&&panel.open)display(Math.floor(movie.currentTime*fps+.001)+1);
            cycle();
        });
    }
    async function play(){
        if(movie.ended||current===total)seek(1);
        try{await movie.play()}catch{
            showToggle();
            if(movie.error)$('returnIssue').hidden=false;
        }
    }
    function flip(){if(movie.paused)play();else movie.pause()}
    $('openReturn').onclick=()=>{
        video.pause();
        if(!panel.open)panel.showModal();
        play();
    };
    movie.addEventListener('loadedmetadata',()=>{
        if(pending)seek(pending);
        $('returnIssue').hidden=true;
    });
    movie.onplay=()=>{showToggle();cycle()};
    movie.onpause=showToggle;
    movie.onended=()=>{display(total);showToggle()};
    movie.onerror=()=>{$('returnIssue').hidden=false};
    toggle.onclick=movie.onclick=flip;
    $('reelPrev').onclick=()=>seek(current-1);
    $('reelNext').onclick=()=>seek(current+1);
    for(const link of [$('inScene'),$('atPin')]){
        link.onpointerdown=()=>movie.pause();
        link.onclick=()=>movie.pause();
    }
    range.oninput=()=>seek(+range.value);
    panel.addEventListener('keydown',e=>{
        if(e.altKey||e.metaKey||e.ctrlKey)return;
        const step=e.shiftKey?10:1;
        if(['ArrowRight','ArrowLeft','Home','End'].includes(e.key)){
            e.preventDefault();
            seek(e.key==='Home'?1:e.key==='End'?total:current+(e.key==='ArrowLeft'?-step:step));
        }
    });
    panel.addEventListener('close',()=>movie.pause());
    display(1);
})();
// Independent editorial film. No media request before the viewer opens it.
{
    const panel=$('showPanel'),movie=$('showFilm');
    const jump=$('showChapters'),cc2=$('showCC');
    for(const [i,[sec,name]] of feature.entries()){
        jump.add(new Option(time(sec)+'　'+name,String(i)));
    }
    let pending=null;
    // The film, assembly stations and recovery rig use the same local files.
    const follow=$('show3D');
    const scenes=[
        [0,'整箭','view=0.0'], [18,'瓦片背面','view=6.2'],[20.5,'隔热瓦分层','view=6.0'],
        [25,'瓦片贴合','view=6.1'],[28,'迎风面','view=1.1'], [31.5,'前翼拆解','E05'],
        [40.5,'飞船','view=1.0'],[43,'纵剖','cut'],[52,'两级分离','view=0.3'],
        [57.5,'猛禽拆解','E01'], [64.5,'动力头','view=5.3'],[68,'两型猛禽','view=5.0'],
        [71.5,'动力段拆解','E04'],[78,'桌面装配','kit'],[83,'整箭','view=0.0'],
        [88,'发射台与塔架','launch=1'],[93,'两级分离','view=0.3'],[103,'飞船动力段','E03'],
        [105.5,'飞船防热面','view=1.1'],[118,'返场全景','return=1'],[120.5,'捕获销','pin'],
        [128.5,'双臂承托','return=159'],[132.5,'整箭','view=0.0']
    ];
    function updateModel(){
        const t=movie.currentTime;
        let [,label,route]=scenes.findLast(([s])=>t>=s)||scenes[0];
        if(route==='pin'){
            const f=Math.min(240,1+Math.floor((t-120.5)*30+.0001));
            route='pin='+f;label+=' F'+String(f).padStart(3,'0');
        }
        let target='Starship_3D.html';
        if(route==='kit'){target='Desktop_1-200/Assembly_3D.html';route=''}
        else if(route.startsWith('E'))target='Exploded/Parts_3D.html';
        else if(/^(launch|return|pin)=/.test(route))target='Starbase/Starbase_3D.html';
        const href=path(target)+(route?'#'+route:'');
        if(follow.getAttribute('href')!==href){
            follow.href=href;
            follow.title='打开三维模型 · '+label;
            follow.setAttribute('aria-label',follow.title);
            follow.querySelector('span').textContent=label;
        }
    }
    follow.onpointerdown=follow.onclick=()=>{movie.pause();updateModel()};
    movie.addEventListener('pause',updateModel);
    function cue(){ 
        if(pending!==null||movie.seeking)return;
        updateModel();
        let idx=0;
        for(let i=0;i<feature.length;i++)if(movie.currentTime+.001>=feature[i][0])idx=i;
        if(jump.selectedIndex!==idx)jump.selectedIndex=idx;
        $('showPrev').disabled=idx===0;
        $('showNext').disabled=idx===feature.length-1;
    }
    function target(i){
        i=Math.max(0,Math.min(feature.length-1,i));
        jump.selectedIndex=i;
        const sec=feature[i][0];
        if(movie.readyState<1){pending=i;return}
        pending=null;movie.currentTime=sec;
    }
    jump.onchange=()=>target(jump.selectedIndex);
    $('showPrev').onclick=()=>target(jump.selectedIndex-1);
    $('showNext').onclick=()=>target(jump.selectedIndex+1);
    movie.addEventListener('timeupdate',cue);
    movie.addEventListener('seeked',cue);
    movie.addEventListener('loadedmetadata',()=>{if(pending!==null)target(pending);else cue()});
    movie.addEventListener('error',()=>$('showError').hidden=false);
    let subtitle=null;
    if(window.VTTCue){
      subtitle=movie.addTextTrack('subtitles','中文画面说明','zh');
      subtitle.mode='hidden';
      for(const [i,[a,b,copy]] of featureText.entries()){
        const line=new VTTCue(a+.068,b-.088,copy);
        // Put the opening captions above the simulated interface. Leave
        // space for the speed tooltip on the left during the third cue.
        if(b<=feature[1][0]){
          line.snapToLines=false;
          line.line=10;
          if(i===2)line.position=60;
        }
        subtitle.addCue(line);
      }
      subtitle.mode='disabled';
      movie.textTracks.addEventListener('change',()=>cc2.setAttribute('aria-pressed',String(subtitle.mode==='showing')));
      cc2.onclick=()=>{
        const on=subtitle.mode!=='showing';
        for(const t of movie.textTracks)t.mode=on&&t===subtitle?'showing':'disabled';
        cc2.setAttribute('aria-pressed',String(on));
      };
    }else cc2.hidden=true;
    cue();
    $('openShow').onclick=()=>{
        video.pause();panel.showModal();
        if(!movie.getAttribute('src'))movie.src=path('Starship_Showcase.mp4');
        movie.play().catch(()=>{});
    };
    panel.addEventListener('close',()=>{movie.pause();$('openShow').focus({preventScroll:true})});
    panel.addEventListener('click',e=>{
        if(e.target!==panel)return;
        const r=panel.getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)panel.close();
    });
}
