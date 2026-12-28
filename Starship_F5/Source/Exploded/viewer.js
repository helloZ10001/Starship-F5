import {parts} from '../Viewer/library.js';
import {inspection} from './renderer.js';
import {schedules,clamp,intervals} from './mechanics.mjs';
const $=name=>document.getElementById(name);
const $$=q=>Array.from(document.querySelectorAll(q));
const {studies,fps}=JSON.parse($('studies').textContent);
const table=schedules(studies,parts);
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const icon=id=>'<svg aria-hidden="true"><use href="#i-'+id+'"/></svg>';
const setIcon=(el,id)=>el.querySelector('use').setAttribute('href','#i-'+id);
const toggle=(id,val)=>$(id).setAttribute('aria-pressed',String(!!val));
const pad=(n,len=2)=>String(n).padStart(len,'0');
const num=v=>v.toLocaleString('en-US');
const clean=s=>s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
const tick=()=>new Promise(fn=>requestAnimationFrame(fn));
const captions=[
    '喷管下移，柔性隔热裙和集管向两侧分开。观察机匣外侧的管束、夹具和橙色线束。',
    '留意真空型喷管扩张段的纵向分区，以及与喷管配合的外圈管路。',
    '中心三台为海平面型，外围三台为真空型。沿对位线可查看六台发动机和热盾开口的关系。',
    '中心三台、中圈十台、外圈二十台。可在下方机位图中选中任意一台，查看其 11 个网格对象。',
    '从隔热瓦一侧逐层查看包边、骨架、背板和翼根处的铰链。',
    '后翼与前翼沿用相同的分层顺序，可对照大翼面和翼根驱动器的比例。',
    '四片栅格舵沿其转轴分开，中央可见驱动支座、服务面板和助推器上封头。',
    '观察挡板、径向桁架和分离环开口。合拢后可对照法兰与排气窗板的安装位置。'
];
const names=['海平面型猛禽','真空型猛禽','飞船动力舱','助推器动力舱','左前襟翼','左后襟翼','栅格舵与平台','热分离环'];
for(const p of parts){
    p.key=clean([p.search,p.parent,...p.uses.flatMap(d=>[d.code,d.title,d.items.find(m=>m.num===p.num).g.title])].join(' '));
}
const dom={view:$('view'),bar:$('bar'),axis:$('axis'),units:$('units')};
const state={
    ready:false,busy:0,current:null,frame:150,play:false,speed:1,rotating:false,
    selected:null,solo:null,off:new Set(),guides:true,section:false,plane:0,depth:42
};
let stage=null,queued=false,still=0,start=0,phase=0,noticeTimer,handling=false,lastTurn=0;
let searchPos=0;
const viewNames=['视线','纵向','横向'];
function toast(str){
    $('notice').textContent=str;$('notice').hidden=false;
    clearTimeout(noticeTimer);
    noticeTimer=setTimeout(()=>$('notice').hidden=true,2450);
}
function failed(message,error){
    state.ready=false;play(false);turn(false);
    $('load').hidden=false;$('loader').hidden=true;
    $('loading').textContent=message;
    if(error)console.error(error);
}
function frameControls(){
    const f=state.frame;
    $('frame').textContent=pad(f,3);
    $('seek').value=String(f);
    $('scrub').style.setProperty('--pos',((f-1)*100/299).toFixed(3)+'%');
    $('phase').textContent=intervals(f,state.current);
    for(const el of $$('#stops button'))el.setAttribute('aria-current',String(Math.abs(+el.dataset.f-f)<6));
}
function queue(active=false){
    if(active){
        handling=true;clearTimeout(still);
        still=setTimeout(()=>{handling=false;queue()},180);
    }
    if(state.ready&&!queued&&!document.hidden){queued=true;requestAnimationFrame(draw)}
}
function draw(now){
    queued=false;
    if(!state.ready||document.hidden)return;
    if(state.play){
        if(!start)start=now;
        const elapsed=(now-start)*.001*fps*state.speed;
        const f=(Math.floor(phase+elapsed)%300)+1;
        if(f!==state.frame){state.frame=f;frameControls()}
    }
    if(state.rotating){
        if(lastTurn)stage.rotate(Math.min(now-lastTurn,150)*.00031,0,true);
        lastTurn=now;
    }
    stage.draw(state.frame,handling||state.rotating||state.play);
    if(state.rotating||state.play)queue();
}
function turn(v){
    state.rotating=!!v;lastTurn=0;toggle('spin',v);queue();
}
function play(v,restart=false){
    if(v&&!state.ready)return;
    if(v&&restart&&state.frame===150)state.frame=1;
    state.play=!!v;phase=state.frame-1;start=0;
    $('play').setAttribute('aria-label',v?'暂停拆解动画':'播放拆解动画');
    $('play').setAttribute('aria-pressed',String(!!v));
    setIcon($('play'),v?'pause':'play');frameControls();queue();
}
function seek(f,active=false){
    if(!state.ready)return;
    state.frame=clamp(1,Math.round(f)||1,300);
    play(false);queue(active);
}
function panel(side=''){
    const app=$('app');
    app.dataset.side=side;$('shade').hidden=!side;
    $('menu').setAttribute('aria-expanded',String(side==='rail'));
    $('browse').setAttribute('aria-expanded',String(side==='nav'));
    if(side)$(side).querySelector('.shut').focus({preventScroll:true});
}
function layout(){
    if(innerWidth>890||innerWidth>710&&$('app').dataset.side==='nav')panel();
    queue();
}
function overview(){
    if(!state.ready)return;
    turn(false);stage.home();queue();
}
function clip(enable){
    if(!state.ready)return;
    state.section=enable;$('cutBar').hidden=!enable;
    $('plane').textContent=viewNames[state.plane];
    $('depth').value=String(state.depth);$('cutVal').textContent=state.depth+'%';
    toggle('section',enable);
    stage.cut(enable,state.plane,state.depth*.01);
    guidesStatus();
    queue();
}
function guidesStatus(){
    const available=!(state.section||state.solo||state.off.size);
    $('guides').disabled=!available;
    $('guides').title=available?'对位虚线（G）':'显示全部结构且关闭剖切后可用';
    toggle('guides',available&&state.guides);
    stage?.line(state.guides);
}
function guides(){
    if(!state.ready)return;
    if($('guides').disabled){toast($('guides').title);return}
    state.guides=!state.guides;guidesStatus();queue();
}
function loadHeader(d){
    $('seq').textContent=d.code;$('name').textContent=d.title;$('about').textContent=d.focus;
    $('layerCount').textContent=pad(d.groups.length);
    $$('.model').forEach((b,i)=>b.setAttribute('aria-current',String(i===d.n-1)));
    const current=$('models').children[d.n-1];
    current?.scrollIntoView({block:'nearest'});
    document.title=d.title+' · 星舰部件拆解';
}
function models(){
    $('models').innerHTML=studies.map((d,i)=>'<button class="model" title="'+d.title+'（'+d.n+'）" aria-label="'+d.code+' '+d.title+'" data-n="'+d.n+'"><img alt="" draggable="false" src="'+d.thumb+'"><span><small>'+d.code+'</small><b>'+names[i]+'</b></span></button>').join('');
    for(const b of $$('.model'))b.onclick=()=>loadStudy(+b.dataset.n);
}
async function loadStudy(n,initial=150,part=0,asSolo=false){
    panel();
    if(!stage||!studies[n-1])return;
    const d=studies[n-1],job=++state.busy;
    state.ready=false;play(false);turn(false);state.current=d;
    state.off.clear();state.selected=null;state.solo=null;state.frame=initial;
    state.guides=true;state.plane=0;state.depth=42;
    $('notice').hidden=true;$('cutBar').hidden=true;$('tools').hidden=true;$('choose').hidden=true;
    $('load').hidden=false;$('loader').hidden=false;$('loading').textContent='载入 '+d.title;
    $('app').setAttribute('aria-busy','true');
    $('inspector').replaceChildren();$('layers').replaceChildren();
    loadHeader(d);frameControls();
    await tick();
    if(job!==state.busy)return;
    try{
        const valid=await stage.load(d,(i,total)=>{
            if(job===state.busy)$('loading').textContent='载入 '+d.title+'　'+Math.floor(i/total*100)+'%';
        });
        if(!valid||job!==state.busy)return;
        state.ready=true;clip(false);
        const m=d.items.find(v=>v.num===part);
        if(m){
            state.selected=partSelection(m);
            if(asSolo)state.solo=state.selected;
        }
        update();
        if(m&&!asSolo)stage.aim([part]);
        $('layerScroll').scrollTop=0;
        stage.draw(state.frame);
        if(job!==state.busy)return;
        $('load').hidden=true;$('app').setAttribute('aria-busy','false');
        queue();
    }catch(err){
        if(job===state.busy)failed('模型载入失败。请使用完整的 HTML 文件和支持 WebGL 2 的浏览器。',err);
    }
}

function partSelection(m){
    return {kind:'part',ids:[m.num],g:m.g,m,title:m.p.id+'  '+m.p.title};
}
function layerSelection(g){
    return {kind:'layer',ids:g.ids,g,title:g.title};
}
function carrierSelection(c){
    return {kind:'slot',ids:c.ids,g:c.parent,c,title:(state.current.n===7?'栅格舵 ':'发动机 ')+c.label};
}
function same(a,b){
    return Boolean(a&&b&&a.ids.length===b.ids.length&&a.ids.every(n=>b.ids.includes(n)));
}
function layers(){
    const d=state.current;
    $('layers').innerHTML=d.groups.map((g,i)=>{
        const hidden=state.solo?g!==state.solo.g:state.off.has(i);
        const active=state.selected?.g===g;
        const single=state.solo&&same(state.solo,layerSelection(g));
        const title=hidden?'显示':'隐藏';
        return '<div data-layer="'+i+'" class="row'+(hidden?' muted':'')+(active?' current':'')+'">'+
            '<button class="tool eye" title="'+title+'本层" aria-label="'+title+g.title+'">'+icon(hidden?'hide':'eye')+'</button>'+
            '<button class="pick" aria-pressed="'+active+'" title="'+g.title+' · '+g.ids.length+' 个对象"><small>'+pad(i+1)+'</small><b>'+g.title+'</b></button>'+
            '<button class="tool solo" aria-label="单独查看'+g.title+'" title="单独查看本层" aria-pressed="'+!!single+'">'+icon('solo')+'</button></div>';
    }).join('');
    for(const [i,row] of $$('#layers .row').entries()){
        const g=d.groups[i];
        row.querySelector('.pick').onclick=()=>{
            if(state.selected?.g===g&&state.selected.kind==='layer'&&!state.solo)deselect();
            else select(layerSelection(g),false,false,true);
        };
        row.querySelector('.eye').onclick=()=>visibility(g);
        row.querySelector('.solo').onclick=()=>{
            const s=layerSelection(g);
            if(same(state.solo,s))noSolo();else select(s,true);
        };
    }
}
function exitButton(){
    return '<button id="resetInfo" class="tool" aria-label="返回模型信息" title="返回模型信息">'+icon('close')+'</button>';
}
function cell(value,caption,action,n){
    return '<button class="cell" data-action="'+action+'" data-value="'+n+'" title="'+esc(value+' '+caption)+'"><span>'+esc(value)+'</span><b>'+esc(caption)+'</b>'+icon('right')+'</button>';
}
function block(items){
    let html='<div class="cells">';
    for(const m of items)html+=cell(m.p.id,m.p.title,'focus',m.num);
    return html+'</div>';
}
function metrics(count,tri){
    return '<div class="figures"><div><b>'+num(count)+'</b><span>网格对象</span></div><div><b>'+num(tri)+'</b><span>三角面</span></div></div>';
}
function slotMap(d){
    const label=d.n===7?'栅格舵位置':'发动机位';
    const outer=Math.max(...d.slots.map(c=>Math.hypot(c.pivot[0],c.pivot[1])));
    let html='<div class="stageName">'+label+'<span>底视图 · 点选</span></div><div id="map" role="group" aria-label="'+label+'"><svg aria-hidden="true" viewBox="0 0 100 100"><path d="M50 0v100M0 50h100"/>';
    const rad=d.n===4?42.4:d.n===3?33.2:35;
    const factor=rad/outer;
    for(const group of [...new Set(d.slots.map(c=>c.parent))]){
        const [x,y]=group.carriers[0].pivot;
        html+='<circle cx="50" cy="50" r="'+(Math.hypot(x,y)*factor)+'"/>';
    }
    html+='</svg>';
    d.slots.forEach((c,j)=>{
        const distance=d.n===4?11.2:d.n===3?c.label.includes('V')?28:13:22;
        const [x,y]=c.pivot;
        const active=state.selected&&state.selected.ids.every(n=>c.ids.includes(n));
        const dim=state.solo?!c.ids.some(n=>state.solo.ids.includes(n)):state.off.has(c.parent.index);
        html+='<button class="slot'+(dim?' obscured':'')+'" style="left:'+(50+x*factor)+'%;top:'+(50+y*factor)+'%;width:'+distance+'%" data-index="'+j+'" title="'+esc(c.label)+'" aria-label="'+esc(c.label)+'" aria-pressed="'+!!active+'">'+esc(d.n===4?c.label.split('-').pop():d.n===3?c.label.slice(-2):c.label)+'</button>';
    });
    return html+'</div>';
}
function details(){
    const d=state.current,s=state.selected;
    let content='';
    if(!s){
        content='<h3>模型信息</h3>'+metrics(d.objects,d.triangles)+'<p>'+captions[d.n-1]+'</p>';
        if(d.slots.length)content+=slotMap(d);
        else{
            content+='<div class="stageName">零件编号<span>点击定位</span></div>';
            content+=block(d.items.slice().sort((a,b)=>a.num-b.num));
        }
    }else{
        const part=s.kind==='part',slot=s.kind==='slot';
        const items=part?[s.m]:slot?s.c.items:s.g.items;
        const only=same(s,state.solo);
        content='<div class="infoTitle"><h3>'+esc(s.title)+'</h3>'+exitButton()+'</div>';
        if(part){
            const p=s.m.p;
            const mm=p.bounds.slice(3).map((v,i)=>Math.round((v-p.bounds[i])*1000));
            content+='<p class="caption">'+p.stage+'　/　'+esc(p.parent===p.stage?s.g.title:p.parent.replace(/^\w+\s*\/\s*/,''))+'</p>'+
                '<div class="anc">总装包围盒 · X × Y × Z</div><div class="numeric">'+mm.join(' × ')+' mm</div>'+
                '<span class="num">'+num(p.tri)+' 三角面</span>';
        }else{
            content+=metrics(s.ids.length,items.reduce((v,m)=>v+m.p.tri,0));
        }
        content+='<div class="run"><button id="focus">'+icon('fit')+'聚焦</button><button id="only" aria-pressed="'+!!only+'">'+icon(only?'exit':'solo')+(only?'查看周围':'单独查看')+'</button></div>';
        if(!part){
            if(items.length>25&&s.g.carriers.length>1){
                content+='<div class="cells">';
                for(const c of s.g.carriers){
                    const first=c.items[0].p.id,last=c.items.at(-1).p.id;
                    content+=cell(c.label,first+' – '+last,'motor',d.slots.indexOf(c));
                }
                content+='</div>';
            }else content+=block(items);
        }else{
            content+='<div class="cells">'+cell(pad(s.g.index+1),s.g.title,'layer',s.g.index);
            if(s.m.c.label)content+=cell(s.m.p.stage,s.m.c.label+' 总成','carrier',s.m.num);
            for(const study of s.m.p.uses)if(study!==d)content+=cell(study.code,'在'+study.title+'中查看','study',study.n);
            content+='</div>';
        }
        if(d.slots.length)content+=slotMap(d);
    }
    $('inspector').innerHTML=content;
    if(s){
        $('resetInfo').onclick=()=>deselect();
        $('focus').onclick=focus;
        $('only').onclick=isolate;
    }
    for(const el of $$('#map .slot'))el.onclick=()=>select(carrierSelection(d.slots[+el.dataset.index]));
    for(const el of $$('#inspector .cell'))el.onclick=()=>{
        const val=+el.dataset.value;
        switch(el.dataset.action){
            case 'focus':select(partSelection(d.items.find(x=>x.num===val)),false,true);break;
            case 'layer':select(layerSelection(d.groups[val]));break;
            case 'motor':select(carrierSelection(d.slots[val]));break;
            case 'carrier':select(carrierSelection(d.items.find(x=>x.num===val).c));break;
            case 'study':loadStudy(val,state.frame,s.m.num,!!state.solo);break;
        }
    };
}
function update(){
    if(!state.ready)return;
    const s=state.selected;
    stage.mark(s?.ids,state.solo?.ids,state.off);
    $('tools').hidden=!state.solo;
    $('choose').hidden=!s;
    $('info').textContent=s?.title||'';
    $('info').title=innerWidth<=890?'打开部件信息':'查看部件信息';
    $('isolate').title=same(s,state.solo)?'查看周围（I）':'单独查看（I）';
    toggle('isolate',same(s,state.solo));
    guidesStatus();layers();details();
    $('app').dataset.visible=stage.visible;
    $('app').dataset.p=s?.m?.p?.id||'';
    $('app').dataset.objects=String(state.current.objects);
    queue();
}
function select(s,alone=false,closeup=false,fromRow=false){
    if(!state.ready||!s)return;
    panel();turn(false);play(false);
    state.off.delete(s.g.index);
    state.solo=alone?s:null;
    state.selected=s;
    update();
    if(closeup)stage.aim(s.ids);
    else if(!alone&&s.kind!=='part')stage.aim(null);
    if(!fromRow)$('inspector').scrollIntoView({block:'nearest'});
    queue();
}
function deselect(){
    if(!state.ready)return;
    state.selected=null;state.solo=null;update();stage.aim(null);
    $('layerScroll').scrollTop=0;queue();
}
function noSolo(){
    state.solo=null;update();stage.aim(null);panel();queue();
}
function focus(){
    if(!state.ready)return;
    panel();turn(false);
    if(state.selected)stage.aim(state.selected.ids);
    else overview();
    queue();
}
function isolate(){
    if(!state.ready||!state.selected)return;
    if(same(state.solo,state.selected))noSolo();
    else select(state.selected,true);
}
function all(){
    if(!state.ready)return;
    panel();state.off.clear();state.guides=true;clip(false);deselect();overview();
}
function visibility(g){
    if(!state.ready)return;
    if(state.solo){
        const sole=state.solo.g;
        if(sole===g){noSolo();return}
        state.solo=null;state.off.clear();
        for(const group of state.current.groups)if(group!==sole)state.off.add(group.index);
    }
    if(state.off.has(g.index))state.off.delete(g.index);
    else{
        if(state.off.size===state.current.groups.length-1){toast('至少保留一层可见，可点「全部显示」恢复');return}
        state.off.add(g.index);
        if(state.selected?.g===g)state.selected=null;
    }
    update();
}

function pointerControls(canvas){
    const fingers=new Map();
    let drag=null,previous=null;
    function shape(){
        if(fingers.size!==2)return null;
        const [a,b]=fingers.values();
        return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(2,Math.hypot(a.x-b.x,a.y-b.y))};
    }
    canvas.addEventListener('pointerdown',e=>{
        if(!state.ready||e.button>2)return;
        canvas.setPointerCapture(e.pointerId);
        fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
        if(fingers.size===1){
            drag={x:e.clientX,y:e.clientY,pan:e.button!==0||e.shiftKey,moved:false,click:e.button===0};
            turn(false);
        }else{
            previous=shape();
            if(drag)drag.moved=true;
        }
    });
    canvas.addEventListener('pointermove',e=>{
        const last=fingers.get(e.pointerId);
        if(!last||!drag||!state.ready)return;
        const x=e.clientX,y=e.clientY;
        if(fingers.size===1&&!drag.moved&&Math.hypot(x-drag.x,y-drag.y)<4)return;
        drag.moved=true;canvas.classList.add('dragging');
        if(fingers.size===1){
            if(drag.pan)stage.slide(x-last.x,y-last.y);
            else stage.rotate(x-last.x,y-last.y);
        }
        fingers.set(e.pointerId,{x,y});
        if(fingers.size===2){
            const now=shape();
            if(previous){
                stage.magnify(now.d/previous.d,previous.x,previous.y);
                stage.slide(now.x-previous.x,now.y-previous.y);
            }
            previous=now;
        }
        queue(true);
    });
    let lastTap=null;
    function release(e){
        if(!fingers.has(e.pointerId))return;
        fingers.delete(e.pointerId);previous=shape();
        if(fingers.size)return;
        canvas.classList.remove('dragging');
        if(e.type==='pointerup'&&state.ready&&drag?.click&&!drag?.moved){
            const item=stage.pick(e.clientX,e.clientY);
            const now=performance.now();
            const twice=lastTap&&item===lastTap.item&&now-lastTap.when<400&&Math.hypot(e.clientX-lastTap.x,e.clientY-lastTap.y)<12;
            if(item){
                if(!state.solo)select(partSelection(item),false,!!twice);
                else{
                    state.selected=partSelection(item);
                    play(false);update();
                    if(twice)focus();
                }
            }else if(twice)overview();
            else if(state.selected)deselect();
            lastTap=twice?null:{x:e.clientX,y:e.clientY,when:now,item};
        }
        drag=null;
    }
    for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,release);
    canvas.addEventListener('contextmenu',e=>e.preventDefault());
    canvas.addEventListener('wheel',e=>{
        e.preventDefault();
        if(!state.ready)return;
        const unit=e.deltaMode===1?15:e.deltaMode===2?400:1;
        stage.magnify(Math.exp(clamp(-.56,-e.deltaY*unit*.00155,.56)),e.clientX,e.clientY);queue(true);
    },{passive:false});
}
function matches(){
    const raw=$('query').value.trim().normalize('NFKC');
    const exact=raw.match(/^[pP]?\s*0*(\d{1,3})$/);
    const group=raw.toLowerCase().split(/\s+/).map(clean).filter(Boolean);
    const found=parts.filter(p=>{
        if(exact)return p.num===+exact[1];
        return group.every(k=>p.key.includes(k));
    }).sort((a,b)=>Number(!a.uses.includes(state.current))-Number(!b.uses.includes(state.current))||a.num-b.num);
    const box=$('results');
    box.innerHTML=found.map(p=>{
        const d=p.uses.includes(state.current)?state.current:p.uses[0];
        const m=d.items.find(m=>m.p===p);
        const location=m.c.label?'　/　'+m.c.label:'';
        return '<button class="result" data-part="'+p.num+'"><span>'+p.id+'</span><div><b>'+esc(p.title)+'</b><small>'+p.stage+location+'　·　'+d.title+'　/　'+m.g.title+'</small></div><em>'+d.code+'</em></button>';
    }).join('');
    $('summary').textContent=found.length?'找到 '+num(found.length)+' 个零件　·　当前模型优先':'没有匹配的部件。可试试 P125、R-03 或「管路」。';
    for(const el of box.children)el.onclick=()=>locate(+el.dataset.part);
    searchPos=0;
    if(box.firstElementChild)box.firstElementChild.classList.add('active');
    box.scrollTop=0;
}
function moveSearch(delta){
    const rows=$('results').children;
    if(!rows.length)return;
    rows[searchPos]?.classList.remove('active');
    searchPos=(searchPos+delta+rows.length)%rows.length;
    const current=rows[searchPos];
    current.classList.add('active');current.scrollIntoView({block:'nearest'});
}
function locate(id){
    const p=table.get(id);
    if(!p)return;
    $('lookup').close();
    const d=p.uses.includes(state.current)?state.current:p.uses[0];
    if(d===state.current&&state.ready){
        clip(false);select(partSelection(d.items.find(m=>m.p===p)),true);
    }else loadStudy(d.n,150,p.num,true);
}
function find(){
    if(!stage||!state.ready)return;
    panel();play(false);turn(false);
    $('query').value='';matches();$('lookup').showModal();$('query').focus();
}
function help(){
    panel();turn(false);play(false);$('book').showModal();
}
function keys(){
    $('keys').innerHTML=[
        ['1 – 8','切换模型'],['空格','播放或暂停'],['← →','前后 1 帧'],['Shift + ← →','前后 10 帧'],
        ['/','查找部件'],['Home','初始视角'],['R','自动旋转'],['G','对位虚线'],
        ['C','剖切'],['H','全部显示'],['F','聚焦当前选择'],['I','单独查看'],['Esc','退出当前操作'],['?','操作说明']
    ].map(([k,text])=>'<div><kbd>'+k+'</kbd><span>'+text+'</span></div>').join('');
    document.addEventListener('keydown',e=>{
        if(e.isComposing||e.metaKey||e.ctrlKey||e.altKey)return;
        const k=e.key.toLowerCase();
        if($('lookup').open||$('book').open)return;
        if(k==='escape'){
            if($('app').dataset.side)panel();
            else if(state.solo)noSolo();
            else if(state.selected)deselect();
            else if(state.section)clip(false);
            else if(state.play||state.rotating){play(false);turn(false)}
            else overview();
            return;
        }
        if(!state.ready)return;
        if(k==='?'||k==='/'){e.preventDefault();if(k==='?')help();else find();return}
        if(/^[1-8]$/.test(k)){e.preventDefault();loadStudy(+k);return}
        if(e.target===$('depth')&&['arrowright','arrowleft','home','end'].includes(k))return;
        if(k==='arrowleft'||k==='arrowright'){
            e.preventDefault();seek(state.frame+(k==='arrowleft'?-1:1)*(e.shiftKey?10:1),true);return;
        }
        if(k===' '&&e.target.matches('button:focus-visible'))return;
        const actions={
            ' ':()=>play(!state.play,true),home:overview,r:()=>turn(!state.rotating),g:guides,c:()=>clip(!state.section),
            f:focus,i:isolate,h:all,'+':()=>{stage.magnify(1.25);queue()},'-':()=>{stage.magnify(.8);queue()}
        };
        if(Object.hasOwn(actions,k)){e.preventDefault();if(!e.repeat||k==='+'||k==='-')actions[k]()}
    });
}
function events(){
    $('browse').onclick=()=>panel('nav');$('menu').onclick=()=>panel('rail');
    $('shade').onclick=()=>panel();for(const b of $$('.shut'))b.onclick=()=>panel();
    $('info').onclick=()=>{
        if(innerWidth<=890)panel('rail');
        $('inspector').scrollIntoView({block:'start'});
    };
    $('fit').onclick=overview;$('spin').onclick=()=>turn(!state.rotating);
    $('guides').onclick=guides;
    $('plus').onclick=()=>{stage.magnify(1.32);queue()};
    $('minus').onclick=()=>{stage.magnify(1/1.32);queue()};
    $('save').onclick=async()=>{
        if(!state.ready)return;
        turn(false);play(false);
        const selected=state.selected?.m?.p?.id;
        const filename='F5_'+state.current.code+(selected?'_'+selected:'')+'_f'+pad(state.frame,3)+'.png';
        try{await stage.capture(filename);toast('已生成 '+filename)}
        catch{toast('保存图片失败，请检查浏览器下载设置。')}
        queue();
    };
    $('section').onclick=()=>clip(!state.section);
    $('depth').oninput=()=>{state.depth=+$('depth').value;clip(true);queue(true)};
    $('plane').onclick=()=>{state.plane=(state.plane+1)%3;clip(true)};
    $('cutExit').onclick=()=>clip(false);
    $('showAll').onclick=all;
    $('unsolo').onclick=noSolo;$('unpick').onclick=deselect;
    $('zoomItem').onclick=focus;$('isolate').onclick=isolate;
    $('deselect').onclick=deselect;
    $('play').onclick=()=>play(!state.play,true);
    $('seek').oninput=()=>seek(+$('seek').value,true);
    $('speed').onclick=()=>{
        const speeds=[1,.5,.25,2];state.speed=speeds[(speeds.indexOf(state.speed)+1)%speeds.length];
        $('speed').textContent=String(state.speed)+'×';
        phase=state.frame-1;start=0;
    };
    for(const b of $$('#stops button'))b.onclick=()=>seek(+b.dataset.f);
    $('find').onclick=find;$('help').onclick=help;
    $('query').oninput=matches;
    $('query').onkeydown=e=>{
        if(e.isComposing)return;
        if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();moveSearch(e.key==='ArrowDown'?1:-1)}
        if(e.key==='Enter'){e.preventDefault();$('results').children[searchPos]?.click()}
    };
    for(const el of $$('dialog')){
        el.querySelector('.dismiss').onclick=()=>el.close();
        el.onclick=e=>{if(e.target===el){
            const r=el.getBoundingClientRect();
            if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)el.close();
        }};
    }
    if(!document.fullscreenEnabled)$('full').hidden=true;
    $('full').onclick=async()=>{
        try{
            if(document.fullscreenElement)await document.exitFullscreen();
            else await document.documentElement.requestFullscreen();
        }catch{toast('此浏览器当前不允许全屏')}
    };
    document.addEventListener('fullscreenchange',()=>{setIcon($('full'),document.fullscreenElement?'reduce':'full');queue()});
    window.addEventListener('resize',layout);
    new ResizeObserver(()=>queue()).observe(dom.view);
    document.addEventListener('visibilitychange',()=>{
        if(document.hidden){phase=state.frame-1;start=0;lastTurn=0}
        if(!document.hidden)queue();
    });
    window.addEventListener('hashchange',route);
    keys();
}
function route(){
    const token=location.hash.slice(1),hash=new URLSearchParams(token);
    const number=+(hash.get('e')||token.match(/^E0?([1-8])$/i)?.[1]||0);
    const p=table.get(+String(hash.get('p')||token.match(/^P\d{1,3}$/i)?.[0]||'').replace(/^P/i,''));
    const d=studies[number-1];
    const index=p?(p.uses.includes(d)?number:p.uses[0].n):d?.n||1;
    const f=clamp(1,Math.round(+hash.get('f'))||150,300);
    loadStudy(index,f,p?.num||0,hash.get('solo')==='1');
}
function boot(){
    models();events();
    if(!window.WebGL2RenderingContext||!window.DecompressionStream){
        failed('请使用支持 WebGL 2 和本地解压的浏览器。静态图可在 Views 文件夹中查看。');return;
    }
    try{
        stage=inspection({...dom,lost:()=>failed('三维显存已释放。请关闭其他高负载页面后重新打开。')});
        pointerControls(stage.canvas);
        route();
    }catch(e){failed('三维视图启动失败。请开启硬件加速后重新打开，或查看 Views 文件夹。',e)}
}
boot();
