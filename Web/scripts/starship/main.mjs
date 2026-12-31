import {showStream} from './stream-client.mjs';
import {views,shotFor} from './views.mjs';
const {kit,sections,starbase,workshop,items,covers,model,films,viewer}=__EXHIBIT__;
const byId=new Map(items.map(i=>[i.id,i]));
const $=selector=>document.querySelector(selector);
const all=selector=>Array.from(document.querySelectorAll(selector));
const layers=$('#station'),panel=$('#presentation'),stage=$('#stage'),player=$('#player'),box=$('#lightbox');
const poster=$('#poster');
const find=id=>byId.get(id);
const smooth=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const make=(tag,cls,txt)=>{
  const b=document.createElement(tag);
  if(cls)b.className=cls;
  if(txt!=null)b.textContent=txt;
  if(tag==='button')b.type='button';
  return b;
};
function icon(key){
  const ns='http://www.w3.org/2000/svg';
  const svg=document.createElementNS(ns,'svg'),u=document.createElementNS(ns,'use');
  svg.setAttribute('aria-hidden','true');
  u.setAttribute('href','#'+key);svg.append(u);
  return svg;
}
all('svg').forEach(s=>s.setAttribute('aria-hidden','true'));
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const pressed=(b,on)=>b.setAttribute('aria-pressed',on?'true':'false');
const current=(el,on)=>on?el.setAttribute('aria-current','true'):el.removeAttribute('aria-current');
const pad=n=>('0'+n).slice(-2);
const scroll=(dst,center=false,instant=false)=>$(dst).scrollIntoView({block:center?'center':'start',behavior:smooth&&!instant?'smooth':'instant'});
const header=$('.mast'),links=all('nav a');
let pending=false;
function mark(){
  pending=false;
  header.classList.toggle('solid',scrollY>40);
  const edge=header.clientHeight+Math.min(innerHeight*.32,265);
  let selected=-1;
  links.forEach((link,i)=>{if($(link.hash).getBoundingClientRect().top<edge)selected=i});
  if(innerHeight+scrollY>=document.documentElement.scrollHeight-5)selected=links.length-1;
  links.forEach((link,i)=>current(link,i===selected));
}
function paintHeader(){if(!pending){pending=true;requestAnimationFrame(mark)}}
window.addEventListener('scroll',paintHeader,{passive:true});
window.addEventListener('resize',paintHeader);
mark();
function buttons(root,names,run) {
  const list=names.map((name,i)=>{
    const b=make('button',null,name);b.onclick=()=>run(i);
    return b;
  });
  root.replaceChildren(...list);
  return i=>list.forEach((b,j)=>pressed(b,i===j));
}
function toolName(button,key,label){
  button.setAttribute('aria-label',label);button.title=label;button.replaceChildren(icon(key));
}
const setMode=buttons($('#modes'),views.map(v=>v.name),i=>activate(i,0));
let handle=null,loading=false,failed=false,mode=0,shot=0,rendered=-1,dials=[],chooseShot=()=>{};
function phases(phase){
  layers.dataset.phase=phase;
  $('#invite').hidden=phase!=='idle';
  $('#loader').hidden=phase!=='loading';
  $('#model-tools').hidden=phase!=='active';
  $('#motion').hidden=phase!=='active';
  $('#params').hidden=phase!=='active';
  $('#gesture').hidden=phase==='fallback';
  $('#fallback').hidden=phase!=='fallback';
  $('#fallback-photo').hidden=phase!=='fallback';
  poster.hidden=phase==='active';
}
function showStill(m,p){
  const k=views[m].shots[p],pic=find(k.id);
  poster.src=p===0&&m===0?covers['01'][1920]:pic.mini;
  poster.alt=pic.title;
  $('#fallback-photo').onclick=()=>openPicture(pic,views[m].shots.map(s=>find(s.id)));
}
function configure(m,p) {
  mode=m;shot=p;
  const v=views[m];
  setMode(m);
  if(rendered!==mode){
    rendered=mode;
    $('#object-name').textContent=v.title;
    $('#object-note').textContent=v.note;
    $('#stage-code').textContent=v.id;
    chooseShot=buttons($('#views'),v.shots.map(s=>s.name),i=>activate(mode,i));
    $('[data-tool="animate"]').hidden=!v.dials.length;
    $('[data-tool="clip"]').hidden=m>=4;
    $('#params').replaceChildren();
    dials=v.dials.map(([name,id,max,unit],i)=>{
      const lab=make('label',null,name),out=make('output'),input=make('input');
      input.type='range';input.min=0;input.max=1000;input.step=1;input.id='dial-'+i;
      input.setAttribute('aria-label',name);
      input.oninput=()=>handle?.adjust(id,input.valueAsNumber/1000);
      lab.htmlFor=input.id;out.setAttribute('for',input.id);
      lab.append(out,input);$('#params').append(lab);
      return params=>{
        const amount=params[id];
        input.value=Math.round(amount*1000);
        const text=Number((amount*max).toFixed(unit==='%'?0:1))+unit;
        out.textContent=text;input.setAttribute('aria-valuetext',text);
        input.style.setProperty('--p',amount*100+'%');
      };
    });
  }
  chooseShot(p);
}
function change(state){
  if(handle&&(state.mode!==mode||state.shot!==shot))configure(state.mode,state.shot);
  for(const name of ['spin','animate','clip'])pressed($('[data-tool="'+name+'"]'),state[name]);
  for(const sync of dials)sync(state.params);
}
function progress(n){
  $('#percent').value=n+'%';
  $('#progress').value=n;
}
function fallback(){
  handle?.dispose();handle=null;failed=true;loading=false;
  $('#turntable canvas')?.remove();
  phases('fallback');showStill(mode,shot);
}
let startClipped=false;
async function activate(m=mode,p=shot,clip=false) {
  startClipped=clip;
  configure(m,p);
  if(failed){showStill(m,p);return}
  if(handle){handle.select(m,p);if(clip)handle.toggle('clip');return}
  if(loading)return;
  loading=true;phases('loading');progress(0);
  try{
    const module=await import(new URL(viewer,document.baseURI).href);
    const canvas=make('canvas');
    canvas.tabIndex=0;canvas.setAttribute('role','application');
    canvas.setAttribute('aria-label','三维模型。方向键旋转，Shift 加方向键平移，加减号缩放，0 复位。');
    $('#turntable').append(canvas);
    handle=await module.mount(canvas,model,progress,change,fallback);
    if(!canvas.isConnected){handle.dispose();handle=null;return}
    loading=false;handle.select(mode,shot);if(startClipped)handle.toggle('clip');phases('active');
  }catch(e){console.warn('3D unavailable',e.message);fallback()}
}
$('#retry').onclick=()=>{failed=false;activate()};
$('#start').onclick=()=>activate();
$('[data-board]').onclick=e=>{
  e.preventDefault();activate(0,0);scroll('#station',true);
};
$('#enlarge').onclick=()=>{
  if(panel.open){panel.close();return}
  if(!handle&&!failed)activate();
  const container=$('#station-wrap');
  container.style.height=container.offsetHeight+'px';
  panel.append(layers);panel.showModal();
  toolName($('#enlarge'),'close','收起三维展台');
  handle?.resize();$('#enlarge').focus({preventScroll:true});
};
panel.addEventListener('close',()=>{
  const container=$('#station-wrap');
  container.append(layers);container.style.height='';
  toolName($('#enlarge'),'screen','展开三维展台');
  handle?.resize();$('#enlarge').focus({preventScroll:true});
});
for(const b of all('[data-tool]'))b.onclick=()=>{
  const id=b.dataset.tool;
  if(id==='more')handle?.enlarge(1.35);
  else if(id==='less')handle?.enlarge(1/1.35);
  else if(id==='reset')handle?.select(mode,shot);
  else handle?.toggle(id);
};
configure(0,0);phases('idle');
// The browser can eagerly schedule lazy images several screens away.
// Keep a compact overview for the section and load both 6K pictures together
// as the comparison itself approaches the screen.
const cut=$('#cut'),marks=all('[data-cut]');
function detail(){
  for(const image of all('.xray img[data-detail]')){
    image.fetchPriority='auto';
    image.src=image.dataset.detail;
    delete image.dataset.detail;
  }
}
if('IntersectionObserver' in window){
  const inView=new IntersectionObserver(entries=>{
    if(entries.some(row=>row.isIntersecting)){inView.disconnect();detail()}
  },{rootMargin:'88px 0px'});
  inView.observe($('.xray .whole'));
  cut.addEventListener('focus',detail,{once:true});
}else detail();
function reveal(n) {
  cut.value=n;
  $('.xray').style.setProperty('--split',(n*.1).toFixed(1)+'%');
  const h=Number(n)*.128-3.5,z=h.toFixed(3);
  const plane=$('#plane');
  const along=h>=0&&h<=121;
  plane.href=sections.url+(along?'#Z='+z:'');
  plane.querySelector('small').textContent=along?z+' m':'';
  plane.querySelector('span').textContent=along?'查看此处横剖':'横剖工具';
  cut.setAttribute('aria-valuetext','纵剖展开 '+Math.round(n/10)+'%'+(along?'，距底部 '+z+' 米':''));
  for(const el of marks) pressed(el,+el.dataset.cut===+n);
}
for(const el of marks)el.onclick=()=>reveal(el.dataset.cut);
cut.oninput=()=>reveal(cut.valueAsNumber);reveal(cut.value);
// Playback is entirely opt-in. Linked scenes and quality changes seek the real MP4.
let movieIndex=0,chosen=0,activeCue=-1,preference=720,sourceSet=false;
if(innerWidth>780&&!navigator.connection?.saveData)preference=1080;
let info=films[0],stamp=0;
const playButton=$('#clapper'),quality=$('#quality'),hint=$('#play-note');
const nav=$('#chapters');
let auto=true,feed=null,compatibility=false;
const useAuto=()=>!!(info.fast&&auto&&showStream.supported(info.fast));
function releaseFeed(){if(feed){feed.close();feed=null}}
function showQuality(){
  const opt=quality.querySelector('option[value="auto"]');
  if(opt)opt.textContent=sourceSet&&useAuto()&&player.videoHeight?'自动 · '+player.videoHeight+'p':'自动';
}
player.addEventListener('resize',showQuality);
const clock=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t)%60);
const filmTabs=buttons($('#reels'),films.map(v=>v.tag),i=>{if(i!==movieIndex)pickFilm(i)});
all('#reels button').forEach((b,i)=>b.prepend(make('small',null,clock(films[i].seconds))));
// Connect the cut currently on screen with its model. The portrait and
// both sides of the recovery sequence share the same 30 fps frame numbers.
const enter=$('#inspect-scene'),closeView=$('#inspect-pin'),frameLabel=$('#inspect-time');
const liftOff=['发射台与塔架','#launch=1'];
const catchView=['双臂承托','#return=159'];
const routes=[
  ['整箭',0,0], ['隔热瓦分层',5,0], ['前襟翼拆解','E05'], ['纵剖',0,0,true],
  ['猛禽发动机拆解','E01'], ['动力段拆解','E04'], liftOff, ['两级分离',0,2],
  ['飞船防热面',1,1], ['助推器返场','#return=1'], catchView
];
const structure=[
  routes[0],['飞船',1,0],routes[2],routes[8],['翼根',1,2],routes[1],['背面卡槽',5,2],
  routes[3],routes[3],routes[3],routes[7],['飞船动力段','E03'],['热分离环拆解','E08'],
  ['栅格舵拆解','E07'],routes[5],routes[5],['两型猛禽',4,0],['动力头',4,3],routes[0]
];
let selectedRoute;
function linkFrame(sec,cue){
  const targetTime=movieIndex===2?sec:movieIndex===0&&sec>=102.5&&sec<110.5?sec-102.5:null;
  const f=targetTime===null?0:clamp(1+Math.floor(targetTime*30+.0001),1,240);
  // Route 0 is the full stack. The public film starts with the tile at route 1.
  let v=movieIndex===1?structure[cue]:routes[movieIndex===0?cue+1:cue];
  if(movieIndex===0){
    if(sec>=0&&sec<2.5)v=structure[6];
    if(sec>=10&&sec<13.5)v=routes[8];
    if(sec>=22.5&&sec<25)v=structure[1];
    if(sec>=34&&sec<39.5)v=routes[7];
    if(sec>=50&&sec<53.5)v=structure[16];
    if(sec>=60&&sec<65)v=['桌面星舰装配','kit'];
    if(sec>=65&&sec<70)v=routes[0];
    if(sec>=85&&sec<87.5)v=structure[11];
    if(sec>=87.5&&sec<90)v=routes[8];
    if(sec>=114.5)v=routes[0];
  }
  closeView.hidden=!f;frameLabel.hidden=!f;
  if(f){
    frameLabel.textContent='F'+String(f).padStart(3,'0');
    closeView.href=starbase.url+'#pin='+f;
    v=['回收全景','#return='+f];
  }
  if(!v)return;
  if(enter.firstElementChild.textContent!==v[0])enter.firstElementChild.textContent=v[0];
  selectedRoute=typeof v[1]==='number'?v.slice(1):null;
  enter.href=selectedRoute?'#model':v[1]==='kit'?kit.url:v[1][0]==='#'?starbase.url+v[1]:workshop+'#'+v[1];
}
function handleJump(e){
  player.pause();
  updateChapters(true);
  if(e.currentTarget===enter&&selectedRoute){
    e.preventDefault();
    activate(...selectedRoute);scroll('#station',true);
  }else if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&!e.altKey&&sourceSet){
    history.replaceState({film:movieIndex,at:player.currentTime},'');
  }
}
enter.addEventListener('click',handleJump);
closeView.addEventListener('click',handleJump);
function resumeFilm(){
  const {film:i,at:t}=history.state||{};
  if(!films[i]||!Number.isFinite(t)||t<0||t>films[i].seconds)return;
  history.replaceState(null,'');
  if(!sourceSet){pickFilm(i);playAt(t,true)}
  scroll('.screening',true,true);
}
function updateChapters(force=false){
  let t=sourceSet?player.currentTime:0;
  $('#running').textContent=clock(t)+' / '+clock(info.seconds);
  let currentCue=0;
  for(let i=0;i<info.chapters.length;i++)if(t+.005>=info.chapters[i][0])currentCue=i;
  linkFrame(t,currentCue);
  if(currentCue===activeCue&&!force)return;
  activeCue=currentCue;
  for(const [i,b] of Array.from(nav.children).entries())current(b,i===activeCue);
  const active=nav.children[currentCue];
  if(active){
    const y=active.getBoundingClientRect().top-nav.getBoundingClientRect().top;
    if(y<0||y+active.clientHeight>nav.clientHeight)nav.scrollTop+=y-nav.clientHeight*.45;
  }
}
function pickFilm(i){
  stamp++;sourceSet=false;player.pause();releaseFeed();compatibility=false;
  filmTabs(i);
  player.removeAttribute('src');player.replaceChildren();player.load();
  movieIndex=i;info=films[i];
  chosen=info.tracks.findIndex(s=>s.q===preference);if(chosen<0)chosen=0;
  quality.replaceChildren(...info.tracks.map((s,index)=>new Option(s.q+'p',index,false,index===chosen)));
  if(showStream.supported(info.fast)){
    quality.prepend(new Option('自动','auto'));
    quality.value=auto?'auto':String(chosen);
  }
  const pic=covers[info.poster];
  const p=playButton.querySelector('img');
  p.srcset=Object.entries(pic).map(([w,src])=>src+' '+w+'w').join(', ');
  p.src=pic[960];p.alt=info.alt;
  player.poster=pic[960];playButton.hidden=false;
  player.setAttribute('aria-label',info.title);
  playButton.setAttribute('aria-label','播放《'+info.title+'》');
  $('#film-title').textContent=info.title;
  $('#blurb').textContent=info.note;
  nav.replaceChildren();
  for(const [start,name] of info.chapters) {
    const button=make('button');
    const label=movieIndex===2?'F'+String(Math.round(start*30)+1).padStart(3,'0'):clock(start)+(start%1===.5?'.5':'');
    button.append(make('small',null,label),name,icon('play'));
    button.onclick=()=>playAt(start,movieIndex===2);
    nav.append(button);
  }
  nav.scrollTop=0;hint.hidden=true;updateChapters(true);
}
// Reuse one local subtitle URL across quality switches. The browser releases
// it with the page. Keep the external track for browsers without blob support.
let featureCaptions;
function recover(){
  if(!sourceSet||compatibility||!useAuto())return;
  const position=player.currentTime||0,paused=player.paused;
  compatibility=true;
  releaseFeed();playAt(position,paused);
}
function setSource(sec){
  const adaptive=useAuto()&&!compatibility;
  const video=info.tracks[compatibility&&useAuto()?0:chosen];
  if(adaptive&&feed){feed.aim(sec);return}
  if(!adaptive&&player.getAttribute('src')===video.src)return;
  const subtitles=sourceSet&&player.textTracks.length?player.textTracks[0].mode==='showing':movieIndex===1;
  releaseFeed();player.replaceChildren();player.removeAttribute('src');
  if(adaptive){
    try{feed=showStream.attach(player,info.fast,sec,recover)}
    catch(_){compatibility=true;player.src=info.tracks[0].src}
  }else player.src=video.src;
  if(info.vtt){
    const track=make('track');track.kind='subtitles';track.label='简体中文';track.srclang='zh-CN';
    const fallback=info.vtt;
    track.default=subtitles;
    if(info.inlineVtt&&typeof URL.createObjectURL==='function'){
      featureCaptions??=URL.createObjectURL(new Blob([info.inlineVtt],{type:'text/vtt'}));
      track.src=featureCaptions;
      track.addEventListener('error',()=>{
        if(track.parentNode===player)track.src=fallback;
      },{once:true});
    }else track.src=fallback;
    player.append(track);
    track.track.mode=subtitles?'showing':'disabled';
  }
  if(!feed)player.load();sourceSet=true;showQuality();
}
function playAt(sec=0,pause=false){
  const seq=++stamp;hint.hidden=true;
  playButton.hidden=true;handle?.pause();
  setSource(sec);
  if(sec>0||player.readyState>0){
    const seek=()=>{if(seq===stamp)player.currentTime=sec+(movieIndex===2?.003:.001)};
    if(player.readyState>=1)seek();
    else player.addEventListener('loadedmetadata',seek,{once:true});
  }
  if(pause)player.pause();
  else player.play().catch(e=>{
    if(seq===stamp&&e.name!=='AbortError'){
      hint.textContent='可点播放器的播放键继续，或切换清晰度重试。';hint.hidden=false;
    }
  });
}
player.addEventListener('play',()=>{playButton.hidden=true;hint.hidden=true;handle?.pause()});
player.addEventListener('waiting',()=>{
  if(feed&&player.currentTime>.1&&!player.paused&&!player.seeking)feed.starving();
});
player.addEventListener('error',()=>{
  if(!sourceSet)return;
  if(feed&&useAuto()&&!compatibility){recover();return}
  hint.textContent='暂时无法播放，请更换清晰度或重新打开影片。';hint.hidden=false;playButton.hidden=false;
});
player.addEventListener('timeupdate',()=>updateChapters());
player.addEventListener('pause',()=>updateChapters(true));
player.addEventListener('seeked',()=>updateChapters(true));
quality.onchange=()=>{
  if(info.fast)auto=quality.value==='auto';
  compatibility=false;
  if(quality.value!=='auto'){chosen=Number(quality.value);preference=info.tracks[chosen].q}
  showQuality();
  if(sourceSet)playAt(player.currentTime,player.paused);
};
playButton.onclick=()=>playAt(0);
for(const a of all('[data-watch]'))a.onclick=e=>{
  e.preventDefault();pickFilm(Number(a.dataset.watch));playAt();scroll('.screening',true);
};
pickFilm(0);
window.addEventListener('pagehide',()=>player.pause());
const favorites=['H01','12','H02','05','E04','H06','17','F01','H12','29','P07','N01'];
const topics={best:'精选',main:'星舰',flight:'飞行',pad:'发射场',parts:'拆解',desk:'桌面版',plate:'正投影'};
const albums=Object.keys(topics).map(key=>key==='best'?favorites.map(find):items.filter(pic=>pic.group===key));
// Reserve the grid layout but wait to request each print until its row
// approaches the viewport. A link to the cinema should load the movie first.
const prints='IntersectionObserver' in window?new IntersectionObserver(rows=>{
  for(const {isIntersecting,target} of rows)if(isIntersecting){
    prints.unobserve(target);
    if(target.isConnected&&target.dataset.print){
      target.src=target.dataset.print;
      delete target.dataset.print;
    }
  }
},{rootMargin:'164px 0px'}):null;
let album=0,limit=0;
const choices=buttons($('#albums'),Object.values(topics),i=>drawAlbum(i));
all('#albums button').forEach((b,i)=>b.append(make('small',null,albums[i].length)));
function addSheet(){
  const list=albums[album];
  const end=Math.min(limit+12,list.length);
  for(const pic of list.slice(limit,end)){
    const thumb=make('span','thumb'),im=make('img');
    im.alt='';im.loading='lazy';im.decoding='async';im.width=pic.w;im.height=pic.h;
    if(prints){im.dataset.print=pic.mini;prints.observe(im)}
    else im.src=pic.mini;
    thumb.append(im);
    const tag=make('span','tag');tag.append(make('i',null,pic.id),pic.title,icon('zoom'));
    const tile=make('button','print '+pic.group+(pic.w/pic.h>4?' spread':''));
    tile.setAttribute('aria-haspopup','dialog');
    tile.append(thumb,tag);tile.onclick=()=>openPicture(pic,list);
    $('#prints').append(tile);
  }
  limit=end;$('#loadmore').hidden=end>=list.length;
  $('#count').textContent=pad(end)+' / '+pad(list.length);
}
function drawAlbum(i){
  prints?.disconnect();choices(i);album=i;limit=0;$('#prints').dataset.current=Object.keys(topics)[i];$('#prints').replaceChildren();addSheet();
}
drawAlbum(0);
$('#loadmore').onclick=()=>{
  const idx=limit;
  addSheet();$('#prints').children[idx]?.focus({preventScroll:true});
  $('#prints').children[idx]?.scrollIntoView({block:'nearest',behavior:smooth?'smooth':'auto'});
};
// A single native dialog handles swiping, wheel zoom, touch pinch and keyboard review.
const img=$('#picture'),surface=$('#paper'),note=$('#progress-text'),scale=$('#scale');
let list=[],index=0,picture=null,z=1,fit=1,x=0,y=0,px=1,py=1,token=0;
function constrain(){
  const w=surface.clientWidth,h=surface.clientHeight;
  const bx=Math.max(0,(px*fit*z-w)*.5),by=Math.max(0,(py*fit*z-h)*.5);
  x=clamp(x,-bx,bx);y=clamp(y,-by,by);
  const sw=px*fit*z,sh=py*fit*z;
  img.style.width=sw+'px';img.style.height=sh+'px';
  img.style.transform='translate3d('+(x-sw*.5)+'px,'+(y-sh*.5)+'px,0)';
  surface.classList.toggle('zoomed',z>1.01);
  scale.textContent=Math.round(100*fit*z)+'%';
  $('#picture-less').disabled=z<=1;$('#picture-more').disabled=z>=Math.max(7,1/fit);
}
function fitPhoto(){
  fit=Math.min(1,surface.clientWidth/px,surface.clientHeight/py);
  x=y=0;z=1;constrain();
}
function enlargePhoto(next,ox=0,oy=0) {
  const old=z;z=clamp(next,1,Math.max(7,1/fit));
  x=ox+(x-ox)*z/old;y=oy+(y-oy)*z/old;constrain();
}
function openPicture(row,set){
  list=set;index=list.indexOf(row);picture=row;
  handle?.pause();player.pause();
  if(!box.open)box.showModal();
  $('#photo-title').textContent=row.title;$('#photo-number').textContent=row.id;
  $('#photo-index').textContent=pad(index+1)+' / '+pad(set.length);
  const detail=row.group==='parts',isPad=row.group==='pad'||row.id==='43'||row.id==='44',desk=row.group==='desk';
  const target=shotFor(row.id);
  const link=$('#to-model');
  link.replaceChildren(detail?'查看拆解':desk?'桌面装配':isPad?'走进发射场':'在三维中看',icon('cube'));
  link.hidden=!target&&!detail&&!isPad&&!desk;
  link.onclick=()=>{
    if(detail){location.href=workshop+'#'+row.id;return}
    if(desk){
      const entry=['','#stack','#back','#part=01','#part=03','#part=06','#part=05','#part=11','#fit'];
      location.href=kit.url+entry[Number(row.id.slice(1))-1];return;
    }
    if(isPad){
      const mark=row.id==='R03'||row.id==='43'?'pin=132':row.id==='44'?'plate=A06':'plate='+row.id;
      location.href=starbase.url+'#'+mark;return;
    }
    box.close();activate(...target);scroll('#station',true);
  };
  $('#paper-color').hidden=row.group!=='plate';
  surface.classList.toggle('white',row.group==='plate');
  px=row.w;py=row.h;
  const id=++token;
  img.src=row.mini;img.alt=row.title;fitPhoto();
  note.textContent='载入大图…';
  const preload=new Image();
  preload.onload=()=>{
    if(id!==token||!box.open)return;
    img.src=preload.src;
    px=preload.naturalWidth;py=preload.naturalHeight;
    fit=Math.min(1,surface.clientWidth/px,surface.clientHeight/py);
    constrain();note.textContent='';
  };
  preload.onerror=()=>{if(id===token)note.textContent='大图载入失败，显示预览'};
  preload.src=row.large;
}
const advance=n=>openPicture(list[(index+n+list.length)%list.length],list);
for(const b of all('[data-plate]'))b.onclick=()=>{
  const r=find(b.dataset.plate);
  openPicture(r,items.filter(i=>i.group===r.group));
};
$('#hide-picture').onclick=()=>box.close();
$('#paper-color').onclick=()=>surface.classList.toggle('white');
$('#picture-more').onclick=()=>enlargePhoto(z*1.45);
$('#picture-less').onclick=()=>enlargePhoto(z/1.45);
scale.onclick=()=>enlargePhoto(z===1?Math.max(1.5,1/fit):1);
$('#prev').onclick=()=>advance(-1);
$('#next-picture').onclick=()=>advance(1);
box.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowRight')advance(1);
  else if(e.key==='ArrowLeft')advance(-1);
  else if(e.key==='+'||e.key==='=')enlargePhoto(z*1.35);
  else if(e.key==='-')enlargePhoto(z/1.35);
  else if(e.key==='0')fitPhoto();
  else return;
  e.preventDefault();
});
function mouse(e){
  const b=surface.getBoundingClientRect();
  return {x:e.clientX-b.x-b.width*.5,y:e.clientY-b.y-b.height*.5};
}
surface.addEventListener('wheel',e=>{
  e.preventDefault();const m=mouse(e);
  enlargePhoto(z*Math.exp(clamp(-e.deltaY*(e.deltaMode?.04:.002),-.46,.46)),m.x,m.y);
},{passive:false});
const points=new Map();let start=null,lastTap=null;
function fingers(){
  const [a,b]=points.values();
  return {x:(a.x+b.x)*.5,y:(a.y+b.y)*.5,d:Math.max(.001,Math.hypot(b.x-a.x,b.y-a.y))};
}
surface.onpointerdown=e=>{
  if(e.button!==0)return;
  surface.setPointerCapture(e.pointerId);
  points.set(e.pointerId,mouse(e));start=points.size===1?mouse(e):null;
};
surface.onpointermove=e=>{
  const a=points.get(e.pointerId);
  if(!a)return;
  const pre=points.size===2?fingers():null,m=mouse(e);
  points.set(e.pointerId,m);
  if(pre){
    const now=fingers();
    enlargePhoto(z*now.d/pre.d,pre.x,pre.y);
    x+=now.x-pre.x;y+=now.y-pre.y;constrain();
  }else if(points.size===1&&z>1){
    x+=m.x-a.x;y+=m.y-a.y;constrain();
  }
};
function release(e){
  if(!points.delete(e.pointerId))return;
  const a=start,m=mouse(e);start=null;
  if(!a||e.type!=='pointerup')return;
  const dx=m.x-a.x,dy=m.y-a.y;
  if(z<=1&&Math.abs(dx)>50&&Math.abs(dx)>1.5*Math.abs(dy)){advance(dx<0?1:-1);return}
  if(Math.hypot(dx,dy)>6)return;
  if(e.pointerType==='mouse'||lastTap&&e.timeStamp-lastTap.t<365&&Math.hypot(lastTap.x-m.x,lastTap.y-m.y)<22){
    enlargePhoto(z>1.01?1:Math.max(2.2,1/fit),m.x,m.y);lastTap=null;
  }else lastTap={...m,t:e.timeStamp};
}
for(const type of ['pointerup','lostpointercapture','pointercancel'])surface.addEventListener(type,release);
box.addEventListener('close',()=>{++token;points.clear();lastTap=null;img.removeAttribute('src')});
new ResizeObserver(()=>{if(box.open)fitPhoto()}).observe(surface);
const direct={'#desktop':kit.url,'#catch':starbase.url+'#pin=132','#launch':starbase.url+'#launch=1','#sections':sections.url};
if(direct[location.hash])location.replace(direct[location.hash]);
if(location.hash==='#explore'){scroll('#station',true,true);activate(0,0)}
if(location.hash==='#return'){pickFilm(2);scroll('#film',false,true)}
if(location.hash==='#film')scroll('#film',false,true);
if(performance.getEntriesByType('navigation')[0]?.type==='back_forward')resumeFilm();
window.addEventListener('pageshow',e=>{if(e.persisted)resumeFilm()});
// Defer even the thumbnail requests until the row approaches the viewport.
const showBenchRow=()=>all('#parts img[data-preview]').forEach(img=>{
  img.src=img.dataset.preview;
  delete img.dataset.preview;
});
if('IntersectionObserver' in window){
  const near=new IntersectionObserver(entries=>{
    if(entries.some(entry=>entry.isIntersecting)){
      near.disconnect();
      showBenchRow();
    }
  },{rootMargin:'90px'});
  near.observe($('#parts'));
}else showBenchRow();
