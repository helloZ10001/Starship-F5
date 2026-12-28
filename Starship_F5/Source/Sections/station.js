/* Transverse reader. World coordinates (metres) are kept separate from all
 * device pixels, magnification, the long-axis drawing and SVG page layout. */
'use strict';
const $=id=>document.getElementById(id);
const partList=$('partList'),art=$('art'),ctx=art.getContext('2d');
const take=id=>{const el=$(id),raw=el.textContent;el.remove();return raw};
const meta=JSON.parse(take('section-meta')),parts=meta.parts;
const names=new Map(meta.groups.map(g=>[g.group,g.label]));
const $data=id=>'data:image/png;base64,'+take('image-'+id);
const images={lee:$data('lee'),wind:$data('wind'),section:$data('section')};
const stations=[
    ['33 台猛禽',.356],['动力头',1.620],['侧整流罩',6.122],['捕获销',67.170],
    ['栅格舵',67.810],['热分离环',69.570],['飞船发动机',71.739],['前翼与瓦片',111.450],['鼻锥',116.410]
];
const profileModes=[['纵剖＋背风','lee',1],['纵剖＋迎风','wind',1],['全长纵剖','section',0],['背风面','lee',0],['迎风面','wind',0]];
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const num=x=>(Math.abs(x)<.0005?0:x).toFixed(3),unit=x=>x>=1?+(x.toFixed(3))+' m':+(x*1000).toFixed(1)+' mm';
const mobile=()=>matchMedia('(max-width:920px)').matches;
const short=()=>matchMedia('(max-height:580px) and (orientation:landscape)').matches;
const pixel=()=>Math.min(2.5,window.devicePixelRatio||1);
const choose=(target,value)=>target.setAttribute('aria-pressed',String(value));
function node(tag,cls,content){
    const el=document.createElement(tag);
    if(cls)el.className=cls;
    if(content!==undefined)el.textContent=String(content);
    return el;
}
const palettes=[
    {paper:'#08131f',faint:'#102333',grid:'#193142',axis:'#30546a',tick:'#7796ab',text:'#d7e8f5',muted:'#95acbd',
     dim:'#253847',accent:'#ffb256',sel:'#ffab45',light:'#ffffff',
     ink:['#c9e0ed','#7ccce9','#f1d398','#95bafb','#a5d4bc','#eda088','#a5dce7']},
    {paper:'#f3f6f8',faint:'#e8eef2',grid:'#dce5ec',axis:'#aec2d1',tick:'#537085',text:'#122f43',muted:'#4a6578',
     dim:'#c5d3dc',accent:'#ad4509',sel:'#df5200',light:'#000000',
     ink:['#243e53','#006c92','#8b560f','#284f93','#1f6955','#a0462c','#166779']}
];
let light=0,theme=palettes[0];
function layer(p){
    const id=p.group.split('-')[1];
    if(p.tags||id.startsWith('T'))return 1;
    if(id.startsWith('R'))return 5;
    if(id.startsWith('I')||id==='A2')return 2;
    if('FG'.includes(id[0]))return 3;
    if('BCD'.includes(id[0])||id==='A3')return 4;
    return p.stage==='HSR'?6:0;
}
const colours=parts.map(layer);
function colour(i){return theme.ink[colours[i]]}
function label(i){
    const p=parts[i];return p.stage+'  ·  '+names.get(p.group);
}
let height=1.620,actual=null,worker,running=false,version=0,transition=true;
let w=0,h=0,base=60,zoom=1,sx=0,sy=0,scale=1,cx=0,cy=0,fitSide=10;
let lines=new Float64Array(),objects=[],groups=[],tags=new Set(),current=null,solo=false,over=-1,overTag=0;
let mode=0,tape=false,marks=[],pointer=null,lastXY=null,useGrid=true;
let pendingSelection=null,shouldReset=false;
let paths=[],cursor=null,resizeId=0,frameTask=0,drag=null,bubbleTime=0;
const active=(i,tag)=>current&&current.part===i&&(!current.tile||current.tile===tag);
const include=(i,t)=>!current||!solo||active(i,t);
function notify(text,wait=2100){
    clearTimeout(bubbleTime);
    const b=$('hint');b.textContent=text;b.hidden=false;
    if(wait>0)bubbleTime=setTimeout(()=>b.hidden=true,wait);
}
function fail(text){
    console.error(text);$('loading').hidden=false;$('loading').querySelector('span').hidden=true;
    $('loading').querySelector('b').textContent='无法读取数据，请用支持 Web Worker 和 DecompressionStream 的新版浏览器打开完整文件。';
}
function initial(){
    // Optional local fragments allow a guide to open at an occupied station.
    const target=location.hash.slice(1).toUpperCase();
    const p=target.match(/^P(\d{1,3})$/),t=target.match(/^T(\d{1,5})$/);
    if(p&&parts[+p[1]-1])jump(+p[1]-1);
    else if(t&&meta.tiles[+t[1]])jump(meta.tiles[+t[1]][0],+t[1]);
    else if(/^Z=?\d+(?:\.\d+)?$/.test(target))changeZ(+target.replace(/^Z=?/,''),{reset:true});
}
function start(){
    const mp=new Blob([take('kernel')],{type:'text/javascript'}),url=URL.createObjectURL(mp);
    worker=new Worker(url);URL.revokeObjectURL(url);
    worker.onerror=e=>fail(e.message);
    worker.onmessage=({data})=>{
        if(data.error){fail(data.error);return}
        running=false;
        if(data.number!==version){dispatch();return}
        setLines(data);
    };
    const b=take('section-data');
    let bytes;
    if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(b);
    else{
        const s=atob(b);bytes=new Uint8Array(s.length);
        for(let i=0;i<s.length;i++)bytes[i]=s.charCodeAt(i);
    }
    running=true;
    worker.postMessage({height,number:version,init:true,meta,bytes,lite:mobile()},[bytes.buffer]);
}
function dispatch(){
    if(running||!worker)return;
    running=true;worker.postMessage({height,number:version});
}
function setLines(data){
    lines=data.lines;actual=data.height;transition=false;
    const records=new Map();tags=new Set();
    let minX=-.29,maxX=.29,minY=-.29,maxY=.29;
    for(let k=0;k<lines.length;k+=6){
        const i=lines[k+4],t=lines[k+5];
        if(!records.has(i))records.set(i,{part:i,from:k,end:k});
        const v=records.get(i);
        v.end=k+6;
        if(t)tags.add(t);
        minX=Math.min(minX,lines[k],lines[k+2]);maxX=Math.max(maxX,lines[k],lines[k+2]);
        minY=Math.min(minY,lines[k+1],lines[k+3]);maxY=Math.max(maxY,lines[k+1],lines[k+3]);
    }
    groups=Array.from(records.values());
    objects=groups.map(o=>o.part);
    fitSide=Math.max(1.5,Math.max(maxX,-minX,maxY,-minY)*2.31);
    if(current&&(!records.has(current.part)||(current.tile&&!tags.has(current.tile)))){current=null;solo=false}
    const next=pendingSelection;pendingSelection=null;
    if(next&&records.has(next.part)&&(!next.tile||tags.has(next.tile))){
        current=next;solo=false;
    }
    $('loading').hidden=true;
    $('empty').hidden=lines.length>0;
    $('svg').disabled=!lines.length;
    $('count').textContent=groups.length+' 个网格'+(tags.size?'　'+tags.size+' 片瓦':'')+'　'+(lines.length/6).toLocaleString('en-US')+' 条截线';
    if(shouldReset){sx=0;sy=0;zoom=1;shouldReset=false}
    buildPaths();sync();listParts();fitPlot();
    if(next&&current)focusSelection();
    refreshSelected();
}
function changeZ(v,options={}){
    if(!Number.isFinite(v))return;
    height=clamp(v,0,121);
    pendingSelection=options.select||null;
    if(!options.retain){current=null;solo=false}
    if(options.reset)shouldReset=true;
    over=-1;overTag=0;marks=[];pointer=null;
    $('bubble').hidden=true;
    if(tape)notify('在截面上选择起点',0);
    transition=true;$('svg').disabled=true;
    if(actual!==null)$('count').textContent='计算截线…';
    version++;
    updateZ();dispatch();
}
function updateZ(){
    $('zvalue').value=num(height);$('height').value=height;
    $('height').setAttribute('aria-valuetext','高度 '+num(height)+' 米');
    const b=height<69,r=height<71;
    $('stage').textContent=b?'B12':r?'HSR':'S30';
    $('stageRole').textContent=b?'超级重型助推器':r?'热分离环':'星舰飞船';
    $('station').textContent='Z  '+num(height)+' m';
    stations.forEach(([n,z],i)=>{
        const el=$('shortcuts').children[i];
        if(Math.abs(height-z)<.000001)el.setAttribute('aria-current','true');
        else el.removeAttribute('aria-current');
    });
    $('lower').disabled=!height;$('higher').disabled=height===121;
    const e=(height+3.5)/128*100;
    $('projection').style.setProperty('--edge-left',e+'%');
    $('projection').style.setProperty('--edge-right',(100-e)+'%');
}


// Plot in model units. Pixel transforms are applied only after clipping.
function project(x,y){return [cx+x*scale,cy-y*scale]}
function model(a,b){return [(a-cx)/scale,(cy-b)/scale]}
// Keep the normal framing and single-part view clear of small-screen
// instrument clusters. Dragging and measuring retain the canvas origin.
function plotRoom(){
    return !short()&&w<760?Math.max(h*.53,h-(w<500?118:134)):h;
}
function sync(){
    base=Math.min(w,plotRoom())/fitSide;
    scale=base*zoom;
    cx=w/2-sx*scale;cy=h/2+sy*scale;
    $('scale').textContent=(zoom<10?zoom.toFixed(1):Math.round(zoom))+'×';
    $('in').disabled=zoom>=999;$('out').disabled=zoom<=.26;
}
function zoomAt(level,x=w/2,y=h/2,dx=0,dy=0){
    const [mx,my]=model(x,y);
    zoom=clamp(level,.26,999);sync();
    sx=mx-(x+dx-w/2)/scale;
    sy=my+(y+dy-h/2)/scale;
    sync();draw();
}
function fitPlot(){
    const d=pixel();w=art.clientWidth;h=art.clientHeight;
    if(w<2||h<2)return;
    const pw=Math.round(w*d),ph=Math.round(h*d);
    if(pw!==art.width||ph!==art.height){art.width=pw;art.height=ph}
    sync();draw();
}
function home(){sx=0;sy=0;zoom=1;sync();draw()}
function focusSelection(){
    if(!current)return;
    let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
    for(let k=0;k<lines.length;k+=6){
        if(!active(lines[k+4],lines[k+5]))continue;
        l=Math.min(l,lines[k],lines[k+2]);r=Math.max(r,lines[k],lines[k+2]);
        b=Math.min(b,lines[k+1],lines[k+3]);t=Math.max(t,lines[k+1],lines[k+3]);
    }
    if(!Number.isFinite(l))return;
    sx=(l+r)/2;sy=(b+t)/2;
    zoom=clamp(.72*Math.min(w/Math.max(.008,r-l),plotRoom()/Math.max(.008,t-b))/base,.8,526);
    sync();draw();
}
function buildPaths(){
    paths=[];
    // One contiguous group per part. Only the selected ceramic plate needs
    // to be separated from the rest of its group for highlighting.
    for(const g of groups){
        const key=current?.part===g.part?current.tile:0;
        const path=new Path2D(),special=key?new Path2D():null;
        for(let k=g.from;k<g.end;k+=6){
            const p=key&&lines[k+5]===key?special:path;
            p.moveTo(lines[k],lines[k+1]);p.lineTo(lines[k+2],lines[k+3]);
        }
        paths.push({...g,path,special,key});
    }
}
function stepFor(size){
    const f=10**Math.floor(Math.log10(size)),q=size/f;
    return f*(q<1.45?1:q<3.35?2:q<7.25?5:10);
}
function gridInfo(){
    const d=stepFor(68/scale),left=-cx/scale,right=(w-cx)/scale,top=cy/scale,bottom=(cy-h)/scale;
    const marks=[];
    const f=d*.2;
    for(let i=Math.ceil(left/f);i<=Math.floor(right/f);i++){
        const x=cx+i*f*scale;
        marks.push([x,0,x,h,i===0?2:(i%5===0?1:0)]);
    }
    for(let i=Math.ceil(bottom/f);i<=Math.floor(top/f);i++){
        const y=cy-i*f*scale;
        marks.push([0,y,w,y,i===0?2:(i%5===0?1:0)]);
    }
    return marks;
}
function redraw(){
    if(w<=0||h<=0)return;
    const d=pixel();
    ctx.setTransform(d,0,0,d,0,0);
    ctx.fillStyle=theme.paper;ctx.fillRect(0,0,w,h);
    ctx.lineWidth=1;ctx.lineCap='butt';
    if(useGrid){
        const grid=gridInfo();
        for(let j=0;j<=2;j++){
            ctx.beginPath();
            for(let [x,y,a,b,i] of grid)if(i===j){
                ctx.moveTo(Math.round(x)+.5,Math.round(y)+.5);
                ctx.lineTo(Math.round(a)+.5,Math.round(b)+.5);
            }
            ctx.strokeStyle=[theme.faint,theme.grid,theme.axis][j];ctx.stroke();
        }
    }
    const ink=zoom>4?1.37:(w<500?.89:1.14);
    ctx.save();ctx.translate(cx,cy);ctx.scale(scale,-scale);ctx.lineCap='round';
    let selected=null,hovered=null;
    for(const group of paths){
        const i=group.part;
        const focus=current?.part===i;
        if(focus)selected=group;
        if(solo&&current)continue;
        if(over===i)hovered=group;
        if(focus&&!group.key)continue;
        ctx.lineWidth=ink/scale;
        ctx.strokeStyle=current?theme.dim:colour(i);
        ctx.stroke(group.path);
    }
    if(hovered&&!current){
        ctx.strokeStyle=theme.light;ctx.lineWidth=(ink+.95)/scale;ctx.stroke(hovered.path);
    }
    if(selected){
        ctx.lineWidth=(ink+.72)/scale;
        ctx.strokeStyle=theme.sel;
        ctx.stroke(selected.special||selected.path);
    }
    ctx.restore();
    ctx.fillStyle=theme.tick;ctx.font='11px Consolas, monospace';
    ctx.textBaseline='middle';ctx.textAlign='center';
    if(useGrid){
        if(cx>210&&cx<w-104)ctx.fillText('+Y',cx+17,15);
        if(cy>73&&cy<h-76)ctx.fillText('+X',w-17,cy-11);
        if(cx>213&&cx<w-130)ctx.fillText('−Y',cx+17,h-16);
    }
    const metres=stepFor((w<480?49:83)/scale),px=metres*scale,x=w-(w<500?14:27),y=short()?32:50;
    ctx.strokeStyle=theme.muted;ctx.lineWidth=1.3;
    ctx.beginPath();ctx.moveTo(x-px,y-5);ctx.lineTo(x-px,y);ctx.lineTo(x,y);ctx.lineTo(x,y-5);ctx.stroke();
    ctx.fillStyle=theme.muted;ctx.font='12px Consolas, monospace';ctx.fillText(unit(metres),x-px/2,y-16);
    if(tape&&marks.length){
        const p=project(...marks[0]),q=marks[1]?project(...marks[1]):pointer?project(...pointer):null;
        ctx.fillStyle=theme.accent;ctx.strokeStyle=theme.accent;ctx.lineWidth=1.5;
        ctx.beginPath();ctx.arc(...p,4.4,0,Math.PI*2);ctx.fill();
        if(q){
            ctx.beginPath();ctx.arc(...q,4.4,0,Math.PI*2);ctx.fill();
            ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);
            ctx.setLineDash([6,4]);ctx.stroke();ctx.setLineDash([]);
            const text=unit(Math.hypot(q[0]-p[0],q[1]-p[1])/scale);
            const mx=clamp((p[0]+q[0])/2,56,w-56),my=clamp((p[1]+q[1])/2-17,20,h-23);
            ctx.font='bold 13px Consolas, monospace';
            const r=ctx.measureText(text).width/2+10;
            ctx.fillStyle=theme.paper;ctx.fillRect(mx-r,my-12,2*r,24);
            ctx.fillStyle=theme.accent;ctx.fillText(text,mx,my);
        }
    }
}
function draw(){
    if(frameTask)return;
    frameTask=requestAnimationFrame(()=>{frameTask=0;redraw()});
}
function refit(){
    requestAnimationFrame(()=>{fitPlot();fitStrip();if(!mobile())panel(false)});
}
// The full-length reference images span 128 m with 3.5 m of margin at both ends.
let offset=0,perMetre=1;
function fitStrip(){
    const strip=$('strip'),width=strip.clientWidth,depth=strip.clientHeight,d=pixel();
    const plane=$('projection'),ruler=$('ruler'),ctx=ruler.getContext('2d');
    const small=width<600,bottom=short()?21:28;
    const extra=width<=920&&!short()?(width<=500?19:26):0;
    const span=Math.min(width-12,(depth-bottom-4-extra)*6.4);
    plane.style.top=(2+extra)+'px';
    perMetre=span/128;offset=(width-span)/2+perMetre*3.5;
    plane.style.width=span+'px';plane.style.height=span/6.4+'px';plane.style.left=(width-span)/2+'px';
    ruler.width=Math.round(d*width);ruler.height=Math.round(d*depth);ctx.scale(d,d);
    ctx.strokeStyle=theme.axis;ctx.fillStyle=theme.muted;ctx.lineWidth=1;
    ctx.font=(small||short()?'10px':'11px')+' Consolas, monospace';
    ctx.textAlign='center';ctx.textBaseline='bottom';
    const freq=small?30:span<770?20:10;
    const y=depth-bottom+(short()?1:6),pitch=span<500?5:1;
    ctx.beginPath();ctx.moveTo(offset,y);ctx.lineTo(offset+121*perMetre,y);
    for(let m=0;m<=121;m++){
        if(m%pitch!==0&&m!==121)continue;
        const x=offset+perMetre*m,special=m===121||m===0||m%freq===0&&m<120;
        if(m!==120){
            ctx.moveTo(x,y);ctx.lineTo(x,y+(special?5:2.6));
            if(special)ctx.fillText(m===121?'121 m':String(m),x,depth-(short()?1:2));
        }
    }
    ctx.stroke();updateZ();
}
function setMode(value){
    mode=value;
    const [name,key,both]=profileModes[value];
    $('mode').textContent=name;$('skin').src=images[key];
    $('inside').hidden=!both;$('inside').src=images.section;
}
function seekPointer(e){
    const x=e.clientX-$('strip').getBoundingClientRect().left;
    changeZ(Math.round(clamp((x-offset)/perMetre,0,121)*1000)/1000,{retain:true});
}
$('height').onpointerdown=e=>{
    e.preventDefault();$('height').setPointerCapture(e.pointerId);seekPointer(e)
};
$('height').onpointermove=e=>{if($('height').hasPointerCapture(e.pointerId))seekPointer(e)};
$('height').oninput=e=>{if(e.target.matches(':focus-visible'))changeZ(+e.target.value,{retain:true})};
$('mode').onclick=()=>setMode((mode+1)%profileModes.length);


// Search returns exact P/T matches as well as translated names and object IDs.
function panel(open){
    const show=open&&mobile();
    $('panel').classList.toggle('open',show);
    $('shade').hidden=!show;
}
$('browse').onclick=()=>panel(!$('panel').classList.contains('open'));
$('hidePanel').onclick=$('shade').onclick=()=>panel(false);
function refreshSelected(){
    $('selected').hidden=!current;
    $('solo').textContent=solo?'恢复全部':'单独显示';choose($('solo'),solo);
    if(current){
        const p=parts[current.part];
        $('selectedNumber').textContent=p.id+(current.tile?'   /   T'+current.tile:'');
        $('selectedTitle').textContent=p.title;
        $('selectedDetail').textContent=label(current.part)+'　'+p.name;
    }
    partList.querySelectorAll('button').forEach(b=>b.classList.toggle('active',+b.dataset.key===current?.part));
}
function unselect(){
    solo=false;current=null;buildPaths();refreshSelected();draw();
}
function choosePart(i,tile=0){
    if(transition)return;
    current={part:i,tile};solo=false;over=-1;overTag=0;
    $('find').value='';$('bubble').hidden=true;
    panel(false);buildPaths();refreshSelected();draw();
    const item=partList.querySelector('[data-key="'+i+'"]');
    if(item&&!mobile())item.scrollIntoView({block:'nearest'});
    if(mobile())notify((tile?'T'+tile+' · ':'')+parts[i].id+' · '+parts[i].title,2900);
}
function jump(i,tile=0){
    const z=tile?meta.tiles[tile][1]:parts[i].jump;
    if(z==null)return;
    $('find').value='';$('find').blur();panel(false);
    changeZ(z,{reset:true,select:{part:i,tile}});
    if(mobile())notify((tile?'T'+tile+' · ':'')+parts[i].id+' · '+parts[i].title,2900);
}
function key(txt){return txt.toLowerCase().normalize('NFKC').replace(/[\s\-._/·]+/g,'').replaceAll('防热瓦','隔热瓦').replaceAll('翼根','襟翼')}
const wordList=parts.map((p,i)=>key([p.id,p.title,p.name,p.stage,label(i),p.tags?'隔热瓦 热防护 TPS':'',p.group.startsWith('B12-R')?'助推器发动机猛禽':'',p.group.startsWith('S30-R')?'飞船发动机猛禽':''].join(' ')));
const matchP=/^p(\d+)$/,matchT=/^(?:t|瓦|瓦片|隔热瓦)(\d+)$/;
function listParts(){
    const text=key($('find').value.trim()),search=!!text,pp=text.match(matchP),tt=text.match(matchT);
    let results=objects,tile=0;
    if(search){
        if(pp){const n=Number(pp[1]);results=n&&n<=parts.length?[n-1]:[]}
        else if(tt){tile=+tt[1];results=meta.tiles[tile]?[meta.tiles[tile][0]]:[]}
        else results=wordList.map((s,i)=>s.includes(text)?i:-1).filter(i=>i>=0);
    }
    $('listTitle').textContent=search?'全箭搜索 · 选择后跳转':'当前截面';
    $('total').textContent=results.length+' 件';
    const frag=document.createDocumentFragment();
    if(!results.length)frag.append(node('p','none',search?'未找到匹配项。可输入 P001 至 P651 或 T1 至 T18350。':'这个高度没有部件。'));
    for(let i of results){
        const p=parts[i];
        const row=node('button','part');
        if(current&&current.part===i)row.classList.add('active');
        row.dataset.key=i;
        const bar=node('span','swatch');bar.style.setProperty('--color',colour(i));
        const number=node('span','part-number',p.id);
        const title=node('span','title',(tile?'T'+tile+'  ·  ':'')+p.title);
        const z=tile?meta.tiles[tile][1]:p.jump;
        title.append(node('span','caption',label(i)+(search?'  /  '+num(z)+' m':'')));
        const chev=node('span');chev.innerHTML='<svg class="tiny"><use href="#i-next"/></svg>';
        row.append(bar,number,title,chev);
        row.title=p.name;
        row.onclick=()=>{if(search)jump(i,tile);else choosePart(i)};
        row.onpointerenter=()=>{if(!search&&over!==i){over=i;draw()}};
        row.onpointerleave=()=>{if(over===i){over=-1;draw()}};
        frag.append(row);
    }
    partList.replaceChildren(frag);
    if(search||!current)partList.scrollTop=0;
}
$('find').oninput=listParts;
$('find').onkeydown=e=>{
    if(e.key==='Enter'){e.preventDefault();partList.querySelector('button')?.click()}
    if(e.key==='Escape'){
        e.preventDefault();e.stopPropagation();
        if(e.target.value){e.target.value='';listParts()}else{e.target.blur();panel(false)}
    }
};
$('clear').onclick=unselect;
$('focus').onclick=()=>{if(!transition){panel(false);focusSelection()}};
$('solo').onclick=()=>{if(current){solo=!solo;refreshSelected();panel(false);draw()}};
function themeChange(){
    light=1-light;theme=palettes[light];document.documentElement.classList.toggle('sun',!!light);
    fitStrip();listParts();draw();
}
$('theme').onclick=themeChange;
$('reset').onclick=$('scale').onclick=home;
$('grid').onclick=()=>{useGrid=!useGrid;choose($('grid'),useGrid);draw()};
$('in').onclick=()=>zoomAt(zoom*1.51);
$('out').onclick=()=>zoomAt(zoom/1.51);
$('measure').onclick=()=>{
    tape=!tape;marks=[];over=-1;
    $('bubble').hidden=true;choose($('measure'),tape);
    if(tape)notify('在截面上选择起点',0);else $('hint').hidden=true;
    draw();
};
function snap(x,y,radius){
    const [u,v]=model(x,y),r=radius/scale;
    let best=r*r,record=null;
    for(let k=0;k<lines.length;k+=6){
        const a=lines[k],b=lines[k+1],c=lines[k+2],d=lines[k+3];
        if(u+r<Math.min(a,c)||u-r>Math.max(a,c)||v+r<Math.min(b,d)||v-r>Math.max(b,d))continue;
        const i=lines[k+4],t=lines[k+5];
        if(!include(i,t))continue;
        const dx=c-a,dy=d-b,l=clamp(((u-a)*dx+(v-b)*dy)/(dx*dx+dy*dy),0,1);
        const xx=a+l*dx,yy=b+l*dy,error=(xx-u)**2+(yy-v)**2;
        if(error<best){
            best=error;record={i,t,x:xx,y:yy};
        }
    }
    return record;
}
function hover(x,y){
    if(transition)return;
    const pt=snap(x,y,7),el=$('bubble');
    const next=pt?pt.i:-1;
    pointer=pt?[pt.x,pt.y]:model(x,y);
    $('coords').textContent='X '+num(pointer[0])+'   Y '+num(pointer[1]);
    if(tape){if(marks.length===1)draw();return}
    if(over!==next){over=next;draw()}
    el.hidden=!pt;
    if(pt){
        el.textContent=parts[pt.i].id+(pt.t?'  ·  T'+pt.t:'')+'   '+parts[pt.i].title;
        const left=clamp(x+19,4,w-el.offsetWidth-6);
        const top=y>el.offsetHeight+21?y-16-el.offsetHeight:y+18;
        el.style.transform='translate('+left+'px,'+top+'px)';
    }
}
function pick(x,y,radius){
    if(transition)return;
    const snapPoint=snap(x,y,radius);
    if(tape){
        const point=snapPoint?[snapPoint.x,snapPoint.y]:model(x,y);
        if(marks.length>1)marks=[];
        marks.push(point);pointer=point;
        if(marks.length===1)notify('选择终点，靠近截线自动吸附',0);
        else notify('距离 '+unit(Math.hypot(marks[1][0]-marks[0][0],marks[1][1]-marks[0][1]))+'　·　再点一次重新测量',0);
        draw();return;
    }
    if(snapPoint)choosePart(snapPoint.i,snapPoint.t);else unselect();
}


const touches=new Map();
let tapTime=0;
function local(e){
    const r=art.getBoundingClientRect();
    return [e.clientX-r.left,e.clientY-r.top];
}
function pinch(){
    const [[x,y],[u,v]]=touches.values();
    return [(x+u)/2,(y+v)/2,Math.max(2,Math.hypot(x-u,y-v))];
}
art.onwheel=e=>{
    e.preventDefault();$('bubble').hidden=true;
    zoomAt(zoom*Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-168,168)*.0026),...local(e))
};
art.onpointerdown=e=>{
    if(touches.size>=2||e.button===2)return;
    $('find').blur();$('zvalue').blur();
    const p=local(e);touches.set(e.pointerId,p);art.setPointerCapture(e.pointerId);
    drag=touches.size===1?{p,moved:false,time:performance.now()}:null;
    $('bubble').hidden=true;
};
art.onpointermove=e=>{
    const p=local(e),prev=touches.get(e.pointerId);
    if(!prev){if(!touches.size&&e.pointerType==='mouse')hover(...p);return}
    if(touches.size===2){
        const [x,y,d]=pinch();touches.set(e.pointerId,p);
        const [a,b,len]=pinch();zoomAt(zoom*len/d,x,y,a-x,b-y);
    }else{
        if(drag&&!drag.moved&&Math.hypot(p[0]-drag.p[0],p[1]-drag.p[1])<4)return;
        if(drag)drag.moved=true;
        touches.set(e.pointerId,p);
        sx-=(p[0]-prev[0])/scale;sy+=(p[1]-prev[1])/scale;
        sync();draw();
    }
};
art.onpointerup=e=>{
    if(!touches.delete(e.pointerId)||!drag||touches.size)return;
    const p=local(e);
    if(!drag.moved){
        const now=performance.now();
        if(!tape&&tapTime&&now-tapTime<336&&lastXY&&Math.hypot(lastXY[0]-p[0],lastXY[1]-p[1])<15){
            zoomAt(zoom*2.4,...p);tapTime=0;
        }else{
            pick(...p,e.pointerType==='mouse'?7:16);
            tapTime=now;lastXY=p;
        }
    }
    drag=null;
};
art.onpointercancel=e=>{touches.delete(e.pointerId);drag=null};
art.onlostpointercapture=e=>touches.delete(e.pointerId);
art.onpointerleave=()=>{over=-1;$('bubble').hidden=true;pointer=null;$('coords').textContent='';draw()};
function station(i){
    panel(false);$('find').value='';
    changeZ(stations[i][1],{reset:true});
    const b=$('shortcuts').children[i];
    b.scrollIntoView({block:'nearest',inline:'nearest'});
}
function stepBy(sign,small=false){
    changeZ(Math.round((height+sign*(small?.001:+$('step').value))*1000)/1000,{retain:true});
}
function enterZ(){
    const val=$('zvalue').value.normalize('NFKC').trim().replace(',','.');
    if(val===num(height))return;
    if(val&&Number.isFinite(+val))changeZ(Math.round(+val*1000)/1000,{retain:true});
    else updateZ();
}
$('zvalue').onfocus=e=>e.target.select();
$('zvalue').onblur=enterZ;
$('zvalue').onkeydown=e=>{
    if(e.key==='Enter'){e.preventDefault();e.target.blur()}
    if(e.key==='Escape'){e.target.value=num(height);e.target.blur();e.stopPropagation()}
    if(['ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();stepBy(e.key==='ArrowUp'?1:-1,e.shiftKey)}
};
$('lower').onclick=e=>stepBy(-1,e.shiftKey);$('higher').onclick=e=>stepBy(1,e.shiftKey);
$('help').onclick=()=>$('instructions').showModal();
$('dismiss').onclick=()=>$('instructions').close();
window.addEventListener('keydown',e=>{
    if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||$('instructions').open)return;
    if(['find','zvalue','step'].includes(e.target.id))return;
    const k=e.key.toLowerCase();
    if(k==='escape'){
        if($('panel').classList.contains('open'))panel(false);
        else if(tape)$('measure').click();
        else if(solo)$('solo').click();
        else if(current)unselect();
        else home();
        return;
    }
    if(k==='arrowleft'||k==='arrowright'){
        e.preventDefault();stepBy(k==='arrowleft'?-1:1,e.shiftKey);return;
    }
    if(k==='p'||k==='/'){
        e.preventDefault();panel(true);$('find').focus();$('find').select();return;
    }
    if(/^[1-9]$/.test(k)){station(+k-1);return}
    const hit={'0':'reset','?':'help',m:'measure',b:'theme',g:'grid',i:'solo','+':'in','=':'in','-':'out'}[k];
    if(hit){e.preventDefault();$(hit).click()}
});


// SVG keeps independent named groups for the crossed mesh objects. Geometry
// is displayed at the user's present zoom, in page coordinates, with a scale.
function save(){
    if(transition||!lines.length)return;
    const header=68,foot=42,H=h+header+foot;
    const fmt=v=>Number(v.toFixed(5));
    const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
    const draw=[`<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${H}" viewBox="0 0 ${w} ${H}">
<title>Starship F5 / Z = ${num(actual)} m</title>
<desc>Section towards the tail of S30 and B12. Visual reconstruction. Display coordinates in px.</desc>
<rect width="100%" height="100%" fill="${theme.paper}"/>
<defs><clipPath id="frame"><rect x="0" y="0" width="${w}" height="${h}"/></clipPath></defs>
<g font-family="Segoe UI,Microsoft YaHei,sans-serif" fill="${theme.text}">
<text x="16" y="27" font-size="16" font-weight="bold">STARSHIP   /   FLIGHT 05</text>
<text x="16" y="49" font-size="12">Z = ${num(actual)} m 　 ${$('stage').textContent} ${current?'　'+parts[current.part].id+(current.tile?'　T'+current.tile:''):''}</text>
<text x="16" y="${H-16}" font-size="11">横剖示意  ·  鼻尖向下看  ·  +Y 向上</text>
<g transform="translate(0,${header})" clip-path="url(#frame)">`];
    if(useGrid){
        for(const [x,y,u,v,t] of gridInfo())draw.push('<path stroke="'+[theme.faint,theme.grid,theme.axis][t]+'" d="M'+[fmt(x),fmt(y)]+'L'+[fmt(u),fmt(v)]+'"/>');
    }
    const line=(k)=>'M'+project(lines[k],lines[k+1]).map(fmt)+'L'+project(lines[k+2],lines[k+3]).map(fmt);
    let focus='';
    for(const {part:i,from,end} of groups){
        let d='',s='';
        for(let k=from;k<end;k+=6){
            if(!include(i,lines[k+5]))continue;
            if(active(i,lines[k+5]))s+=line(k);else d+=line(k);
        }
        const make=(id,col,data,width)=>'<g id="'+id+'"><title>'+escape(parts[i].name)+'</title><path fill="none" stroke-linecap="round" stroke="'+col+'" stroke-width="'+width+'" d="'+data+'"/></g>';
        if(d)draw.push(make(parts[i].id,current?theme.dim:colour(i),d,1.09));
        if(s)focus=make(parts[i].id+(current.tile?'-T'+current.tile:''),theme.sel,s,1.81);
    }
    draw.push(focus);
    if(tape&&marks.length===2){
        const [a,b]=marks.map(v=>project(...v));
        const text=unit(Math.hypot(a[0]-b[0],a[1]-b[1])/scale);
        draw.push('<path d="M'+a.map(fmt)+'L'+b.map(fmt)+'" stroke="'+theme.accent+'" stroke-width="2" stroke-dasharray="5 3"/>');
        draw.push('<text x="'+fmt((a[0]+b[0])/2)+'" y="'+fmt((a[1]+b[1])/2-12)+'" text-anchor="middle">'+text+'</text>');
    }
    const bar=stepFor((w<500?38:86)/scale),right=w-18;
    draw.push('</g><path stroke="'+theme.text+'" stroke-width="2" d="M'+[right,H-11]+'v-5h-'+fmt(bar*scale)+'v5"/>');
    draw.push('<text text-anchor="end" font-size="11" x="'+right+'" y="'+(H-24)+'">'+unit(bar)+'</text></g></svg>');
    const url=URL.createObjectURL(new Blob([draw.join('\n')],{type:'image/svg+xml;charset=utf-8'}));
    const a=node('a');a.href=url;a.download='Flight5_Z'+num(actual)+(current?'_'+parts[current.part].id:'')+'.svg';
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);
}
$('svg').onclick=save;
stations.forEach(([name,z],i)=>{
    const b=node('button');b.title=name+'　Z = '+num(z)+' m';
    b.append(node('small','',String(i+1).padStart(2,'0')),node('span','',name));
    b.onclick=()=>station(i);$('shortcuts').append(b);
});
addEventListener('resize',refit);
new ResizeObserver(refit).observe($('plot'));
initial();setMode(0);fitStrip();fitPlot();
try{start()}catch(e){fail(e.message)}
