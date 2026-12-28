import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {model,paint,lights} from '../Viewer/model.js';
import {opticalPass} from '../Viewer/optics.js';

const $=id=>document.getElementById(id);
const all=sel=>[...document.querySelectorAll(sel)];
const app=$('app'),stage=$('stage'),timeline=$('time');
const d=Math.PI/180,V=(...a)=>new T.Vector3(...a),P=(x,y,z)=>new T.Vector3(x,z,-y);
const emoji=(node,n)=>$(node).querySelector('use').setAttribute('href','#i-'+n);
const clamp=(v,a,b)=>Math.max(a,Math.min(v,b)),mix=(a,b,f)=>a+(b-a)*f;
const pos=(x,y,z)=>P(x,y,z),pinHeight=67.039;
const recWindow=matchMedia('(max-width:899px),(max-height:523px)');
const reduceMotion=matchMedia('(prefers-reduced-motion:reduce)').matches;
const scenes=[],displays=['PAD A　/　S30 + B12','PAD A　/　B12'],titles=['星舰与发射塔','助推器回收'];
const groups={ship:'飞船 S30',ring:'热分离环',booster:'助推器 B12',arm:'双侧捕获臂',carrier:'升降滑架',umb:'快拆服务臂',tower:'发射塔',mount:'发射台',cover:'下部接口护罩',base:'展示底板'};
const moments=[
  [[1,'就位','整箭就位'],[46,'脱开','上部接口脱开'],[112,'让开','两臂展开'],[144,'回转','服务臂回转'],[194,'对准','接口对准'],[226,'复位','插头复位']],
  [[1,'接近','末段接近'],[32,'合拢','双臂合拢'],[105,'对准','双轨就位'],[132,'接触','两侧接触'],[159,'承托','双臂承托'],[226,'下移','下移检查']]
];
// Targets are in the Blender coordinate system. Values after the target are
// azimuth, elevation, vertical span, horizontal span, field of view, default frame.
const cameras=[
  [['场站全景',()=>P(0,13.6,72.1),121.5,3.8,164,79,30,1],
   ['塔顶与双臂',()=>P(0,12,124.5),-67,24.1,48,59,38,112],
   ['飞船快拆',()=>P(.71,5.91,90.9),79.6,9.43,5.48,8.15,28,46],
   ['助推器快拆',()=>P(.355,5.74,24.806),81.6,6.7,3.962,5.241,32,61],
   ['环形发射台',()=>P(0,0,15.71),-57.6,-12.74,38.6,44.5,40,1],
   ['喷口阵列',()=>P(0,0,18.994),-24,-83.5,16.038,15.416,55,1],
   ['热分离环',()=>P(0,0,89.447),137,-10.24,13.1,17.21,39,112]],
  [['捕获全景',()=>P(0,12.83,95.65),91.45,3.12,109,65,31.8,159],
   ['双臂合拢',s=>P(0,2.12,s.h-1.18),-37.,28.88,30.46,40.97,46,1],
   ['捕获销接触',s=>P(4.833,.012,s.z+pinHeight+.209),65.9,3.281,2.58,3.477,26.74,132],
   ['俯看栅格舵',s=>P(0,1.768,s.z+67.4),159.4,71.53,31.47,33.72,47,159],
   ['滑架与转轴',s=>P(0,22.646,s.h-10.811),-77.6,15.5,33.16,35.24,32.1,172],
   ['发动机舱',s=>P(0,0,s.z+1.763),135.2,-56.8,15.81,16.19,40,159],
   ['整塔与台座',()=>P(0,13.,72.25),64.3,-13.86,164,79.4,33.8,226]]
];
const badges=[
  // Text, layer, preferred side, jump target, world point
  [
    [['飞船 S30','ship',-1,1,()=>P(1.6,2.95,116.4)],['双侧捕获臂','arm',1,1,s=>P(-6.75,7.62,s.h-2.6)],
      ['快拆服务臂','umb',1,2,s=>s.bridge.localToWorld(P(-5.96,-13.86,.455))],['热分离环','ring',-1,6,()=>P(3.79,1.28,88.63)],
      ['助推器 B12','booster',-1,3,()=>P(3.75,2.03,53.6)],['发射塔','tower',1,0,()=>P(3.47,37.7,51.48)],
      ['发射台','mount',1,4,()=>P(4.69,6.86,18.21)]],
    [['前翼','ship',1,1,()=>P(-5.69,0,132.45)],['塔顶滑轮','tower',-1,1,()=>P(-8.441,32.65,134.84)],['捕获臂','arm',1,0,s=>s.armPoint('L',-6.147,3.436,-1)]],
    [['飞船接口','ship',-1,2,()=>P(.32,4.891,91.373)],['滑动插头','umb',1,2,s=>s.head.localToWorld(P(.5,.47,0))]],
    [['助推器接口','booster',-1,3,()=>P(.21,5.231,25.324)],['快拆滑座','umb',1,3,s=>s.plug.localToWorld(P(.623,.54,.041))]],
    [['支承环','mount',-1,5,()=>P(-5.825,-6.848,18.511)],['水冷底板','mount',1,4,()=>P(-.634,-5.,.518)]],
    [['外圈喷口','booster',1,5,()=>P(3.61,0,18.741)],['中心喷口','booster',-1,5,()=>P(-.57,0,18.918)]],
    [['热分离环','ring',-1,6,()=>P(3.77,2.366,88.91)],['栅格舵','booster',1,6,()=>P(4.54,3.542,86.51)]]],
  [
    [['捕获销','booster',-1,2,s=>P(4.909,0,s.z+67.311)],['捕获臂','arm',1,1,s=>s.armPoint('R',5.591,12.72,-1.38)],
      ['升降滑架','carrier',1,4,s=>P(9.822,30.688,s.h-22.16)],['助推器 B12','booster',-1,1,s=>P(4.414,-.46,s.z+38.4)],
      ['发动机舱','booster',-1,5,s=>P(3.573,-2.032,s.z+2.07)],['发射塔','tower',1,6,()=>P(7.2,32.616,72.24)]],
    [['栅格舵','booster',1,3,s=>P(4.428,-4.012,s.z+67.83)],['捕获销','booster',-1,2,s=>P(-4.886,0,s.z+67.315)],
      ['承托轨面','arm',1,2,s=>s.armPoint('R',4.888,-4.,0)]],
    [['捕获销','booster',-1,2,s=>P(5.062,.002,s.z+67.335)],['轨面','arm',1,1,s=>s.armPoint('R',4.91,.434,-.045)]],
    [['栅格舵','booster',1,3,s=>P(-4.61,4.063,s.z+67.779)],['右臂','arm',-1,1,s=>s.armPoint('R',5.56,-4.85,-1.)]],
    [['上部横梁','carrier',1,4,s=>P(-10.623,29.81,s.h-1.12)],['下部支点','arm',-1,4,s=>P(-2.55,21.63,s.h-22.97)]],
    [['猛禽发动机','booster',1,5,s=>P(1.601,3.27,s.z+.28)]],
    [['助推器 B12','booster',-1,0,s=>P(4.238,-.361,s.z+44.29)],['发射塔','tower',1,4,()=>P(7.341,32.74,69.73)],['发射台','mount',-1,6,()=>P(4.371,-7.17,18.61)]]
  ]
];
let renderer,scene,camera,controls,post,basePaint,spotPaint,lightRig;
let active=null,mode=0,preset=0,t=1,playing=false,speed=1,previous=0,anim=0,fly=null,dirty=true;
let selection=null,lookAtPart=false,follow=null,hidden=new Set(),labels=true,stageMarks=[],dawn=false;
let w=0,h=0,cx=0,cy=0,sx=0,sy=0,mobile=false,tilt=false,compact=false,dragActive=false,manual=false,ready=false;
let unshielded=false;
const qtmp=[],unitKey=k=>k.replace(/^R • /,'').replace(/\.\d{3}$/,'');
function role(o){
    for(let a=o;a;a=a.parent){if(['ship','ring','booster'].includes(a.userData.component))return a.userData.component}
    if(/^M1[89]\s/.test(o.name))return 'cover';
    return ({A:'arm',C:'carrier',U:'umb',T:'tower',M:'mount',P:'base'})[o.name[0]]||'base';
}
async function load(i) {
    const data=await model(i?'return':'launch',basePaint);
    const objs=data.objects;
    const tagged=k=>objs.find(o=>o.name.startsWith(k));
    const arm=Object.fromEntries(['L','R'].map(side=>[side,tagged('Arm '+side+'   /   Yaw')]));
    const m={
       ...data,arm,car:tagged('C   /   Traveling'),plug:tagged('B12 QD   /   Slide'),head:tagged('S30 QD   /   Slide'),bridge:tagged('S30 QD   /   Sweep'),
       b:data.by('booster')[0],mesh:objs.filter(o=>o.isMesh),keys:[],
       armPoint(side,x,y,z){return this.arm[side].localToWorld(P(x-(side==='R'?2.52:-2.52),y-21.66,z))},
       frame(n){
          const p=clamp(n,1,240)-1,a=Math.floor(p),b=Math.min(239,a+1),f=p-a;
          for(const [o,k,v] of this.keys){
             if(k==='rotation'){
                 T.Quaternion.slerpFlat(qtmp,0,v,4*a,v,4*b,f);o.quaternion.fromArray(qtmp);
             } else {
                 const x=k==='translation'?o.position:o.scale,j=a*3,l=b*3;
                 x.set(mix(v[j],v[l],f),mix(v[j+1],v[l+1],f),mix(v[j+2],v[l+2],f));
             }
          }
          this.root.updateMatrixWorld(true);
          this.z=this.b.getWorldPosition(V()).y;
          this.h=this.car.position.y;
          this.angle=4*Math.asin(clamp(this.arm.R.quaternion.y,-1,1))/d;
          this.gap=Math.max(0,this.z+pinHeight-this.h);
          this.slide=this.head.position.distanceTo(V(-11.13854122,0,26.19145011));
       }
    };
    for(const o of m.mesh)o.userData.layer=role(o);
    for(const o of objs)if(o.userData.anim)for(let [k,v] of Object.entries(o.userData.anim))m.keys.push([o,k,v]);
    scenes[i]=m;
    return m;
}
function drawSoon(){
    dirty=true;
    if(!anim && ready)anim=requestAnimationFrame(render);
}
function resize(){
    w=innerWidth;h=innerHeight;mobile=recWindow.matches;tilt=h<=523;compact=w<631;
    cx=w*(mobile?(tilt?.538:.462):.558);
    const top=mobile?(tilt?47:118):$('bar').getBoundingClientRect().bottom;
    const low=mobile?(tilt?61:130):h-$('clock').getBoundingClientRect().top;
    cy=top+(h-top-low)/2;
    sy=Math.max(118,h-top-low-10);
    sx=tilt?w-221:w-49;
    if(!mobile)sx=2*Math.min(cx-$('left').getBoundingClientRect().right-19,$('rail').getBoundingClientRect().left-cx-13);
    sx=Math.max(sx,w*.398);
    if(app.classList.contains('clear')){cx=.5*w;cy=.5*h;sy=h-16;sx=w-16}
    renderer.setPixelRatio(Math.min(Math.max(1.23,devicePixelRatio||1),2,Math.sqrt(2900000/(w*h))));
    renderer.setSize(w,h,false);
    camera.setViewOffset(w,h,w/2-cx,h/2-cy,w,h);
    camera.updateProjectionMatrix();
    if(active){marks();move(t,false);if(!manual&&!lookAtPart)gotoView(preset,false,false);else drawSoon()}
}
function render(now) {
    anim=0;
    if(!active||!ready)return;
    if(playing){
        const delta=Math.min(330,Math.max(0,now-(previous||now)));
        previous=now;
        move(t+delta*.03*speed,false);
        if(t>=239.9999)play(false);
    }
    if(fly){
        const dt=clamp((now-fly.time)/fly.life,0,1),u=dt*dt*(3-2*dt);
        const e=mix(fly.a,fly.b,u),phi=mix(fly.c,fly.d,u);
        const r=Math.exp(mix(Math.log(fly.old),Math.log(fly.next),u));
        controls.target.copy(fly.source).lerp(fly.center,u);
        camera.position.setFromSphericalCoords(r,phi,e).add(controls.target);
        camera.fov=mix(fly.before,fly.after,u);
        if(dt===1)fly=null;
        controls.update();dirty=true;
    }
    if(dirty){
        dirty=false;
        const len=camera.position.distanceTo(controls.target);
        camera.near=clamp(.0064*len,.012,.55);
        camera.far=Math.max(555,len+278);
        camera.updateProjectionMatrix();camera.updateMatrixWorld();
        if(post&&!playing&&!fly&&!dragActive){
            try{post(scene,camera,{cx,cy})}catch(e){
                console.warn(e);renderer.setRenderTarget(null);post=null;renderer.render(scene,camera)
            }
        } else renderer.render(scene,camera);
        placeBadges();
    }
    if((playing||fly||dirty)&&!anim)anim=requestAnimationFrame(render);
}
function centerFor(data){
    if(lookAtPart&&selection)return selection.ob.localToWorld(selection.local.clone());
    return data[1](active);
}
function positionCamera(center,az,el,distance,fov,animate){
    const sphere=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    let a=sphere.theta, b=az*d;
    b=a+Math.atan2(Math.sin(b-a),Math.cos(b-a));
    if(animate&&!reduceMotion && sphere.radius>.1) {
        fly={time:performance.now(),life:534,source:controls.target.clone(),center,
             a,b,c:sphere.phi,d:(90-el)*d,old:sphere.radius,next:distance,before:camera.fov,after:fov};
    } else {
        fly=null;camera.fov=fov;
        controls.target.copy(center);
        camera.position.setFromSphericalCoords(distance,(90-el)*d,b).add(center);
        controls.update();
    }
    manual=false;drawSoon();
}
function gotoView(i,changeFrame=true,smooth=true) {
    if(!active||!ready)return;
    play(false);collapse();
    if(changeFrame||preset!==i)clearSelection();
    if(unshielded&&(mode||i!==3)){
        hidden.delete('cover');unshielded=false;refreshLayers();
    }
    if(!mode&&i===3&&!hidden.has('cover')&&changeFrame){
        unshielded=true;hidden.add('cover');refreshLayers();
    }
    preset=i;lookAtPart=false;
    const data=cameras[mode][i],[label,target,az,el,height,width,fov,fr]=data;
    if(changeFrame)move(fr,false);
    let center=target(active);
    const full=Math.max(height*h/sy,width*h/sx);
    let r=full*.5/Math.tan(d*fov/2);
    if(el<0)r=Math.min(r,(center.y-1.68)/-Math.sin(d*el));
    const optic=2*Math.atan(.5*full/r)/d;
    positionCamera(center,az,el,r,optic,smooth);
    follow=target(active);
    $('switchView').querySelector('span').textContent=label;
    all('#choice button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
    populateBadges();
}
function viewList(){
    const area=$('choice');area.replaceChildren();
    cameras[mode].forEach(([name],i)=>{
        const b=document.createElement('button');
        b.innerHTML='<span>0'+(i+1)+'</span>'+name;
        b.title=name+' ('+(i+1)+')';
        b.onclick=()=>gotoView(i);area.append(b);
    });
    marks();
}
function marks(){
    const area=$('marks');area.replaceChildren();
    const list=moments[mode],width=$('track').getBoundingClientRect().width;
    let right=-100;
    const gap=width<302?31:46;
    list.forEach(([v,label,desc],j)=>{
        const x=width*(v-1)/239;
        if(j&&j<list.length-1&&(x-right<gap||x>width*(list.at(-1)[0]-1)/239-gap))return;
        const b=document.createElement('button');
        b.textContent=label;b.title=desc+' · 第 '+v+' 帧';b.style.left=100*(v-1)/239+'%';b.dataset.frame=v;
        b.onclick=()=>{play(false);move(v,true)};area.append(b);right=x;
    });
}
function move(frame,track){
    if(!active)return;
    t=clamp(frame,1,240);
    active.frame(t);
    const now=Math.round(t);
    timeline.value=String(now);$('frame').textContent=String(now).padStart(3,'0');
    timeline.setAttribute('aria-valuetext','第 '+now+' 帧');
    $('track').style.setProperty('--pct',100*(t-1)/239+'%');
    const list=moments[mode],entry=list.findLast(item=>item[0]<=now);
    $('moment').textContent=entry[2];
    $('angle').textContent=Math.abs(active.angle).toFixed(1);
    const lower=!mode&&preset===3;
    $('meterName').textContent=mode?'销轨高差':lower?'下部行程':'上部行程';
    let value=mode?active.gap:lower?Math.max(0,-active.plug.position.z-5.361):active.slide;
    $('meter').textContent=value>0.00005&&value<.005?'<0.01':value.toFixed(2);
    const markButtons=all('#marks button');
    const hit=markButtons.findLast(b=>Number(b.dataset.frame)<=now);
    markButtons.forEach(b=>b.classList.toggle('active',hit===b));
    if(track||playing){
        if(fly){fly=null}
        if(follow&&!manual){
            const q=centerFor(cameras[mode][preset]),shift=q.clone().sub(follow);
            controls.target.add(shift);camera.position.add(shift);
            follow=q;controls.update();
        }
    }
    drawSoon();
}
function play(run){
    playing=!!run;
    previous=0;
    if(playing&&t>=239.999)move(1,true);
    if(playing&&fly)gotoImmediate();
    $('play').setAttribute('aria-label',playing?'暂停':'播放');
    emoji('play',playing?'pause':'play');
    drawSoon();
}
function gotoImmediate(){
    if(!fly)return;
    camera.position.setFromSphericalCoords(fly.next,fly.d,fly.b).add(fly.center);
    controls.target.copy(fly.center);camera.fov=fly.after;fly=null;
    controls.update();drawSoon();
}
function populateBadges(){
    $('leaders').replaceChildren();$('pointers').replaceChildren();
    const svg=(tag,cl,params={})=>{
        const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
        if(cl)e.setAttribute('class',cl);
        for(const [k,v] of Object.entries(params))e.setAttribute(k,v);
        $('leaders').append(e);return e;
    };
    stageMarks=badges[mode][preset].map(([name,layer,side,i,fn])=>{
        const tag=document.createElement('button');tag.textContent=name;
        tag.title='定位到'+cameras[mode][i][0];
        tag.onclick=()=>gotoView(i);
        $('pointers').append(tag);
        const ring=svg('circle','ring',{r:5.7}),p=svg('circle','pin',{r:3.05}),line=svg('path');
        return {tag,fn,side,layer,ring,p,line,w:tag.offsetWidth,h:tag.offsetHeight};
    });
}
function placeBadges(){
    const small=compact||tilt;
    let enabled=labels&&!selection&&!fly&&!app.classList.contains('clear');
    $('pointers').hidden=!enabled;$('leaders').style.display=enabled?'':'none';
    if(!enabled)return;
    const min=mobile?(tilt?50:125):$('bar').getBoundingClientRect().bottom+13;
    const max=mobile?(tilt?h-65:h-130):$('clock').getBoundingClientRect().top-14;
    const left=mobile?9:$('left').getBoundingClientRect().right+7;
    const right=$('rail').getBoundingClientRect().left-7;
    const at=[[],[]];
    let start=small?53:clamp(sx*.212,94,240);
    stageMarks.forEach((o,j)=>{
        const q=o.fn(active).project(camera);
        const x=(q.x+1)*w*.5,y=(1-q.y)*h*.5;
        if(!o.w){o.w=o.tag.offsetWidth;o.h=o.tag.offsetHeight}
        let side=o.side;
        if(!small&&(preset===0||preset===6&&mode===1))side=(Math.abs(x-cx)>w*.014)?Math.sign(x-cx):side;
        if(mobile&&tilt&&side<0&&y<120&&x<199)side=1;
        let end=side<0?left+o.w:right-o.w;
        const ok=!hidden.has(o.layer)&&Math.abs(q.z)<=1&&x>0&&x<w&&y>=min-6&&y<=max+6&&
                 side*(end-x)>(small?13:23);
        o.tag.hidden=!ok;
        for(const e of [o.ring,o.p,o.line])e.style.display=ok?'':'none';
        if(!ok)return;
        const tx=side>0?Math.min(Math.max(cx+start,x+start*.69),end):Math.max(Math.min(cx-start,x-start*.69),end);
        Object.assign(o,{x,y,tx,sign:side});
        at[side>0?1:0].push(o);
    });
    for(const list of at){
        list.sort((a,b)=>a.y-b.y);
        const step=Math.min(small?30:39,(max-min)/Math.max(1,list.length));
        let prev=min-oGap(step);
        for(let j=0;j<list.length;j++){
            const o=list[j];
            const ty=clamp(o.y,prev+step,max-o.h/2-step*(list.length-1-j));
            const l=o.tx-(o.sign>0?0:o.w);
            o.tag.style.transform='translate('+l+'px,'+(ty-o.h/2)+'px)';
            for(const e of [o.ring,o.p]){e.setAttribute('cx',o.x);e.setAttribute('cy',o.y)}
            const s=o.sign,dx=Math.abs(o.x-o.tx);
            o.line.setAttribute('d','M'+(o.x+6*s)+' '+o.y+' L'+(o.x+dx*.22*s)+' '+o.y+' L'+
                (o.x+dx*.72*s)+' '+ty+' H'+o.tx);
            prev=ty;
        }
    }
    function oGap(step){return step*.5}
}
function refreshLayers(){
    for(const o of active.mesh)o.visible=!hidden.has(o.userData.layer);
    all('#layerGrid button').forEach(o=>o.setAttribute('aria-pressed',!hidden.has(o.dataset.layer)));
    $('layers').querySelector('i').classList.toggle('on',!!hidden.size);
    document.querySelector('.sub').innerHTML=unshielded?'特写<span>·</span>已暂时隐藏接口护罩':'第五次试飞构型<span>·</span>2024.10.13';
    $('shade').hidden=!unshielded;
    if(selection&&hidden.has(selection.ob.userData.layer))clearSelection();
    drawSoon();
}
function layerList(){
    const grid=$('layerGrid');grid.replaceChildren();
    for(const [key,name] of Object.entries(groups)){
        if(!active.mesh.some(o=>o.userData.layer===key))continue;
        const b=document.createElement('button');b.textContent=name;b.dataset.layer=key;
        b.onclick=()=>{
            if(key==='cover')unshielded=false;
            if(hidden.has(key))hidden.delete(key);else hidden.add(key);
            refreshLayers();
        };
        grid.appendChild(b);
    }
    refreshLayers();
}
function collapse(){
    $('layerPanel').hidden=true;$('layers').setAttribute('aria-expanded',false);
    $('choice').classList.remove('open');$('switchView').setAttribute('aria-expanded',false);
}
function showLayers(){
    const on=$('layerPanel').hidden;collapse();
    $('layerPanel').hidden=!on;$('layers').setAttribute('aria-expanded',on);
}
let firstReturn=false;
async function changeScene(i,force=false){
    if(i===mode&&active&&!force)return;
    play(false);fly=null;clearSelection();collapse();
    if(active){scene.remove(active.root);active=null}
    ready=false;
    mode=i;
    $('msg').textContent=i?'正在装入回收模型':'正在装入总装模型';$('busy').hidden=false;
    try{
        const m=scenes[i]||await load(i);
        active=m;scene.add(m.root);
        all('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.mode===mode));
        $('kicker').textContent=displays[i];$('heading').textContent=titles[i];$('meterName').textContent=i?'销轨高差':'插头行程';
        unshielded=false;hidden.clear();manual=false;t=i?159:1;firstReturn=!!i;
        viewList();layerList();
        preset=0;follow=null;ready=true;
        move(t,false);gotoView(0,false,false);
        $('busy').hidden=true;drawSoon();
    }catch(e){failure(e)}
}
function clearSelection(){
    if(selection)selection.ob.material=basePaint;
    if(lookAtPart)manual=true;
    $('part').hidden=true;selection=null;lookAtPart=false;drawSoon();
}
function focusPoint(){
    if(!selection)return;
    play(false);gotoImmediate();lookAtPart=true;
    const target=centerFor(null),offset=camera.position.clone().sub(controls.target);
    const o=selection.ob;
    const cap={ship:6,ring:3.18,booster:4.3,carrier:7,tower:9,arm:3.5,umb:3.1,mount:3,base:12}[o.userData.layer];
    const size=clamp(o.geometry.boundingSphere.radius*1.2,.28,cap);
    const sphere=new T.Spherical().setFromVector3(offset);
    positionCamera(target,sphere.theta/d,90-sphere.phi/d,Math.max(.83,2.33*size),32,true);
    follow=target.clone();
}
let lastPress={time:-1},down=null;
function selectPart(ev){
    if(!active||app.classList.contains('clear'))return;
    const ray=new T.Raycaster();
    ray.setFromCamera(new T.Vector2(2*ev.clientX/w-1,1-2*ev.clientY/h),camera);
    const hit=ray.intersectObjects(active.mesh.filter(o=>o.visible),false)[0];
    clearSelection();
    if(!hit)return;
    const ob=hit.object,time=performance.now();
    const twice=time-lastPress.time<461&&Math.hypot(ev.clientX-lastPress.x,ev.clientY-lastPress.y)<8;
    lastPress={time,x:ev.clientX,y:ev.clientY};
    selection={ob,local:ob.worldToLocal(hit.point.clone())};ob.material=spotPaint;
    let name=unitKey(ob.name).replace(/\s+/g,' ').trim();
    $('family').textContent=groups[ob.userData.layer];$('name').textContent=name;$('name').title=name;
    $('part').hidden=false;
    if(twice)focusPoint();
    drawSoon();
}
function colorMode(){
    dawn=!dawn;
    app.classList.toggle('dawn',dawn);
    const [a,b,c]=lightRig;
    a.color.setHex(dawn?0xffbb88:0xffefdd);
    b.color.setHex(dawn?0x7fb1ee:0xd5e8ff);
    c.color.setHex(dawn?0xffb77e:0xffe3cd);
    scene.environmentIntensity=dawn?.54:.744;
    scene.environmentRotation.y=dawn?1.19:.126;
    renderer.toneMappingExposure=dawn?1.088:1.162;
    emoji('light',dawn?'moon':'sun');drawSoon();
}
function clean(force){
    collapse();
    app.classList.toggle('clear',force??!app.classList.contains('clear'));
    resize();drawSoon();
}
async function fullscreen(){
    if(document.fullscreenElement){await document.exitFullscreen();return}
    if(!document.documentElement.requestFullscreen){clean();return}
    try{await document.documentElement.requestFullscreen()}catch{clean()}
}
const photos=JSON.parse($('data').textContent);
let photoIndex=0;
function photo(i){
    photoIndex=(i+photos.length)%photos.length;
    const [title,bits]=photos[photoIndex];
    $('photo').src='data:image/jpeg;base64,'+bits;$('photo').alt=title;
    $('caption').textContent=title;
    $('index').textContent=String(photoIndex+1).padStart(2,'0')+' / '+String(photos.length).padStart(2,'0');
    const thumbs=all('#filmstrip button');thumbs.forEach((b,k)=>b.classList.toggle('on',k===photoIndex));
    thumbs[photoIndex].scrollIntoView({behavior:'instant',block:'nearest',inline:'center'});
}
function gallery(){
    play(false);collapse();
    if(!$('filmstrip').childElementCount)photos.forEach(([name,bits],i)=>{
        const b=document.createElement('button');b.title=name;b.setAttribute('aria-label',name);
        const image=document.createElement('img');image.src='data:image/jpeg;base64,'+bits;image.alt='';
        b.append(image);b.onclick=()=>photo(i);$('filmstrip').append(b);
    });
    $('photos').showModal();
    const shot=mode?[9,12,11,15,14,13,10][preset]:[0,6,5,2,3,7,8][preset];
    photo(Math.min(shot,photos.length-1));
}
function photosInit(){
    $('gallery').onclick=$('fallback').onclick=gallery;
    $('prev').onclick=()=>photo(photoIndex-1);$('next').onclick=()=>photo(photoIndex+1);
    let pos;
    $('photo').onpointerdown=e=>pos=[e.clientX,e.clientY];
    $('photo').onpointerup=e=>{
        if(!pos)return;
        let x=e.clientX-pos[0];if(Math.abs(x)>50&&Math.abs(e.clientY-pos[1])<66)photo(photoIndex-Math.sign(x));
        pos=null;
    };
    $('guide').addEventListener('click',e=>{
        const r=$('guide').getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('guide').close();
    });
    all('button[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
    document.addEventListener('keydown',e=>{
        if(!$('photos').open)return;
        if(e.key==='ArrowLeft')photo(photoIndex-1);
        if(e.key==='ArrowRight')photo(photoIndex+1);
    });
}
function listen(){
    all('[data-mode]').forEach(b=>b.onclick=()=>changeScene(+b.dataset.mode));
    $('switchView').onclick=()=>{
        const show=!$('choice').classList.contains('open');collapse();
        $('switchView').setAttribute('aria-expanded',show);$('choice').classList.toggle('open',show);
    };
    $('layers').onclick=showLayers;
    $('resetLayers').onclick=()=>{unshielded=false;hidden.clear();refreshLayers()};
    $('shade').onclick=()=>{unshielded=false;hidden.delete('cover');refreshLayers()};
    $('light').onclick=colorMode;
    $('home').onclick=()=>{clearSelection();gotoView(preset,false)};
    $('focus').onclick=()=>clean();$('restore').onclick=()=>clean(false);
    $('labels').onclick=()=>{
        labels=!labels;$('labels').setAttribute('aria-pressed',labels);drawSoon();
    };
    $('zoom').onclick=focusPoint;$('unpick').onclick=clearSelection;
    $('info').onclick=()=>{play(false);collapse();$('guide').showModal()};
    $('play').onclick=()=>{
        if(!playing&&mode===1&&firstReturn&&preset===0&&Math.round(t)===159)move(1,true);
        firstReturn=false;play(!playing);
    };
    timeline.oninput=()=>{firstReturn=false;play(false);move(+timeline.value,true)};
    timeline.onpointerdown=()=>play(false);
    $('speed').onclick=()=>{
        speed=({1:1.5,1.5:2,2:.25,.25:.5,.5:1})[speed];
        $('speed').textContent=speed+'×';
    };
    $('full').onclick=fullscreen;
    document.addEventListener('fullscreenchange',()=>emoji('full',document.fullscreenElement?'crop':'wide'));
    document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false)});
    document.addEventListener('pointerdown',e=>{
        if(!e.target.closest('#views,#switchView,#layers,#layerPanel'))collapse();
    });
    stage.addEventListener('contextmenu',e=>e.preventDefault());
    stage.addEventListener('pointerdown',e=>{
        down=e.isPrimary&&e.button===0?[e.clientX,e.clientY]:null;
    },{capture:true});
    stage.addEventListener('pointermove',e=>{
        if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])>6){manual=true;fly=null;down=null}
    },{capture:true});
    stage.addEventListener('pointerup',e=>{
        if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<=6)selectPart(e);
        down=null;
    });
    stage.addEventListener('wheel',()=>{manual=true;fly=null},{passive:true,capture:true});
    controls.addEventListener('change',drawSoon);
    controls.addEventListener('start',()=>{dragActive=true;fly=null});
    controls.addEventListener('end',()=>{dragActive=false;drawSoon()});
    document.addEventListener('keydown',e=>{
        if(!ready||$('guide').open||$('photos').open||e.altKey||e.ctrlKey||e.metaKey)return;
        const k=e.key.toLowerCase();
        if(k==='escape'){
            if(app.classList.contains('clear'))clean(false);
            else if(selection)clearSelection();else collapse();return;
        }
        if(k===' '){e.preventDefault();$('play').click();return}
        if(k==='arrowleft'||k==='arrowright'){
            e.preventDefault();firstReturn=false;play(false);move(Math.round(t)+(k==='arrowleft'?-1:1)*(e.shiftKey?10:1),true);return;
        }
        if(k>='1'&&k<='7'&&k.length===1){gotoView(+k-1);return}
        if(k==='x')changeScene(1-mode);
        const id=({'0':'home',g:'gallery',h:'focus',t:'labels',l:'layers',b:'light',f:'full','?':'info'})[k];
        if(id)$(id).click();
    });
    window.addEventListener('resize',resize);
}
function failure(e){
    ready=false;console.error(e);
    if(!active){const jump=landing();if(jump){mode=jump[0];preset=jump[1]}}
    $('busy').hidden=false;$('busy').classList.add('failed');
    $('msg').textContent='三维视图未能启动。请用支持 WebGL 2 和硬件加速的新版浏览器打开，也可以直接浏览图集。';
    $('fallback').hidden=false;
}
// Shared clip links refer to frame numbers, 1 through 240. Photo links
// additionally select the camera nearest to the subject of each plate.
function landing(){
    const link=/^#(launch|return|pin)=([0-9]{1,3})$/.exec(location.hash);
    if(link&&Number(link[2])>=1&&Number(link[2])<=240)
        return [Number(link[1]!=='launch'),link[1]==='pin'?2:0,Number(link[2])];
    const album=/^#plate=([ARNF][0-9]{2})$/.exec(location.hash);
    const shots={
        A01:[0,0,1],A02:[0,0,1],A03:[0,2,1],A04:[0,4,1],A05:[0,0,112],
        A06:[0,2,46],A07:[0,1,112],A08:[0,5,1],A09:[0,1,112],
        R01:[1,0,159],R02:[1,6,159],R03:[1,2,132],R04:[1,1,159],R05:[1,5,159],
        R06:[1,4,172],R07:[1,3,159],
        N01:[0,0,1],N02:[0,2,1],N03:[0,4,1],
        F01:[1,0,32],F02:[1,5,65],F03:[1,1,94],F04:[1,3,61],F05:[1,5,32]
    };
    return album&&shots[album[1]];
}
async function start(){
    photosInit();
    renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'});
    renderer.setClearColor(0,0);renderer.toneMapping=T.AgXToneMapping;
    renderer.toneMappingExposure=1.162;renderer.outputColorSpace=T.SRGBColorSpace;
    stage.append(renderer.domElement);
    renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();failure('WebGL context lost')});
    renderer.domElement.addEventListener('webglcontextrestored',()=>location.reload());
    scene=new T.Scene();camera=new T.PerspectiveCamera(33,1,.1,705);
    camera.position.set(80,91,-137);
    controls=new OrbitControls(camera,renderer.domElement);
    controls.enableDamping=false;controls.minDistance=.27;controls.maxDistance=797;
    controls.zoomSpeed=1.173;controls.rotateSpeed=.61;controls.panSpeed=.872;
    basePaint=paint();spotPaint=paint(undefined,2);
    lights(renderer,scene);lightRig=scene.children.filter(o=>o.isDirectionalLight);
    scene.environmentRotation.y=.126;
    try{post=opticalPass(renderer)}catch{post=null}
    resize();listen();
    const jump=landing();
    await changeScene(jump?jump[0]:0,true);
    if(jump && ready){
        firstReturn=false;
        move(jump[2],false);
        gotoView(jump[1],false,false);
        drawSoon();
    }
}
start().catch(failure);
