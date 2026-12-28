import * as T from 'three';
import {precision} from './precision.js';
import {workshop,metadataFor} from './library.js';
import { instruments } from './probe.js';
import { catalogue,getTile } from './ceramics.js';
import { opticalPass } from './optics.js';
import {paint, lights, model, randomSource} from './model.js';
const $=id=>document.getElementById(id);
const $$=s=>[...document.querySelectorAll(s)];
const gallery=JSON.parse($('slides').textContent), metadata=JSON.parse($('metadata').textContent);
const tau=2*Math.PI,deg=Math.PI/180,clamp=(a,l,h)=>Math.min(h,Math.max(l,a));
const pad=n=>('0'+n).slice(-2);
const stage=$('stage'), reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const controls=$('instruments'),intro=$('loading');
const viewDefs=[
 {nav:'整箭',key:'S30  +  B12    /    2024.10.13',title:'星舰',stats:[['总高','121 m'],['筒径','9 m'],['猛禽','39 台']],image:1,
  presets:['合装','防热面','仰视','分级'],gallery:[1,4,19,20],knobs:['分级间距','翼面偏转']},
 {nav:'星舰飞船',key:'SHIP 30    /    S30',title:'星舰飞船',stats:[['高度','50 m'],['襟翼','4 片'],['猛禽','6 台']],image:5,
  presets:['全貌','防热面','前襟翼','舱门'],gallery:[3,4,5,16],knobs:['襟翼偏转']},
 {nav:'助推器',key:'SUPER HEAVY    /    B12',title:'超级重型助推器',stats:[['本体','69 m'],['栅格舵','4 片'],['猛禽','33 台']],image:11,
  presets:['全貌','栅格舵','顶部','整流罩'],gallery:[11,17,22,15],knobs:['栅格舵']},
 {nav:'热分离环',key:'HOT-STAGE RING    /    HSR',title:'热分离环',stats:[['高度','2 m'],['开窗','2 排'],['构型','通风式']],image:48,
  presets:['全貌','上视','底部','开窗'],gallery:[48,8,9,36],knobs:[]},
 {nav:'发动机群',key:'PROPULSION    /    R2',title:'发动机群',stats:[['B12','3 + 10 + 20'],['S30','3 + 3']],image:12,
  presets:['助推器','飞船','正下方','近景'],gallery:[12,21,13,14],knobs:[]},
 {nav:'猛禽发动机',key:'RAPTOR 2    /    STUDY',title:'猛禽发动机',stats:[['机型','海平面型与真空型'],['管路','示意']],image:25,
  presets:['对照','海平面型','真空型','机匣'],gallery:[25,26,27,28],knobs:[]},
 {nav:'防热瓦',key:'THERMAL PROTECTION    /    TPS',title:'热防护系统',stats:[['局部样件','7 片瓦'],['固定销','21 个']],image:29,
  presets:['分层','合装','瓦片背面','固定销'],gallery:[29,32,30,31],knobs:['层间距','中央瓦片']}
];
let active=0,preset=0,stageLift=0,deflect=0,tpsLift=1,flip=0,focused=false;
let post,renderer,scene,camera,material,env,vehicle,sample,ship,ring,booster,flaps,grids,layers,center,pair,engA,engB;
let width=1,height=1,view,zoom=1,yaw=0,pitch=0,roll=0,dist=0,target=new T.Vector3(),pan=new T.Vector3();
let ready=false,rotating=false,clipped=false,playing=false,animT=0,dirty=true,shouldFrame=false;
let before=0,shelfIndex=0;
let notifyTimer=0;
let tileMap=[],piece=null,snapshot=null,uncut=null;
// Full detail uses the original frame-1, applied geometry. Remember the
// inspection camera so that leaving a component restores the previous angle.
let beforeDetails=null,detailRoot=null;
const bench=workshop({scene:()=>scene,material:()=>material,available:()=>ready,toast,invalidate,
    begin:enterDetail,restore:exitDetail,reframe:()=>frame(true)});
const fidelity=precision({ready:()=>ready&&!bench.active()&&!piece&&active!==6,asset:()=>vehicle,material:()=>material,toast,
    before:()=>{probe.clear(true);lastTap=null},
    after:()=>{
        pair.clear();
        engA=cloneEngine(1,-1.304,8);engB=cloneEngine(4,.773,13);
        tileMap=catalogue(vehicle.objects,metadata.tps);
        isolate();pose();scene.updateMatrixWorld(true);invalidate();
    }
});
function enterDetail(root){
    fidelity.sync();
    probe.clear(true);lastTap=null;
    setPlay(false);setRotate(false);
    if(!beforeDetails)beforeDetails={yaw,pitch,roll,zoom,pan:pan.clone(),target:target.clone(),focused,clipped,
        plane:material.userData.slice.clone(),view:{...view},dist,width,height};
    clipped=false;material.userData.slice.set(0,0,0,100);press('xray',false);
    $('xray').disabled=false;$('play').hidden=true;controls.style.display='none';$('sliders').replaceChildren();
    vehicle.root.visible=pair.visible=sample.root.visible=false;
    if(detailRoot!==root){detailRoot=root;scene.add(detailRoot)}
    $('status').classList.remove('show');
}
function exitDetail(returning){
    fidelity.sync();
    probe.clear(true);setRotate(false);$('play').hidden=false;
    detailRoot=null;
    if(!beforeDetails)return;
    const prev=beforeDetails;beforeDetails=null;
    clipped=prev.clipped;press('xray',clipped);
    material.userData.slice.copy(prev.plane);
    $('status').classList.remove('show');
    if(!returning)return;
    updateNav();isolate();pose();
    ({yaw,pitch,roll,zoom,focused,view,dist}=prev);
    pan.copy(prev.pan);target.copy(prev.target);
    if(width!==prev.width||height!==prev.height)frame(false,false);
    invalidate();
}
function detailFrame(resetAngles,resetZoom){
    const h=bench.hint();
    if(!h)return;
    const small=innerHeight>=innerWidth||(width<=760&&innerHeight>=630);
    const landscape=height<=330&&!small;
    let left=small?width*.041:Math.max(width*.155,Math.min(width*.332,$('presets').offsetWidth+18));
    const right=small?left:width*.04;
    const top=small?$('presets').offsetTop+$('presets').offsetHeight+6:height*.045;
    const btm=clipped?Math.min(height*.22,66):small||landscape?height*.06:height*.085;
    const w=Math.max(48,width-left-right),v=Math.max(48,height-top-btm);
    view={w,h:v,cx:left+w/2,cy:top+v/2,small};
    dist=h.span*2.42;
    if(resetAngles){
        yaw=h.a;pitch=h.e;
        roll=small&&h.long>1.6?.26:h.r;
        if(!small&&h.long>2)roll=Math.min(1.38,Math.atan(w/v));
    }
    target.set(0,0,0);
    if(resetZoom){zoom=1;pan.set(0,0,0);focused=false}
    // Derive framing from projected vertices; thin sheets and helical assemblies
    // can have far smaller silhouettes than the corners of their world AABB.
    const dir=new T.Vector3(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
    const rot=new T.Matrix4().lookAt(dir,target,new T.Vector3(0,1,0));
    rot.multiply(new T.Matrix4().makeRotationZ(roll)).transpose();
    let lowX=Infinity,lowY=Infinity,highX=-Infinity,highY=-Infinity;
    const local=new T.Matrix4();
    for(const m of detailRoot.children){
        if(!m.visible)continue;
        const e=local.multiplyMatrices(rot,m.matrixWorld).elements;
        const a=m.geometry.attributes.position.array;
        for(let i=0;i<a.length;i+=3){
            const x=a[i],y=a[i+1],z=a[i+2];
            const k=dist/(dist-(e[2]*x+e[6]*y+e[10]*z+e[14]));
            const u=k*(e[0]*x+e[4]*y+e[8]*z+e[12]);
            const b=k*(e[1]*x+e[5]*y+e[9]*z+e[13]);
            lowX=Math.min(lowX,u);highX=Math.max(highX,u);lowY=Math.min(lowY,b);highY=Math.max(highY,b);
        }
    }
    view.ppm=.90*Math.min(w/Math.max(highX-lowX,h.span*.31),v/Math.max(highY-lowY,h.span*.31));
    view.cx-=(highX+lowX)*.5*view.ppm;view.cy+=(highY+lowY)*.5*view.ppm;
    invalidate();
}
function cutDetail(){
    probe.clear();clipped=!clipped;press('xray',clipped);
    controls.style.display=clipped?'flex':'none';
    $('sliders').replaceChildren();
    if(!clipped){material.userData.slice.set(0,0,0,100);frame(false,false);return}
    const h=bench.hint(),slice=material.userData.slice;
    slice.set(Math.sin(yaw),0,Math.cos(yaw),0);
    const range=.49*(Math.abs(slice.x)*h.size.x+Math.abs(slice.z)*h.size.z);
    const label=document.createElement('label');label.className='sliderline';label.id='crossbar';
    label.innerHTML='<span>剖切位置</span><input type="range" aria-label="高清分件剖切位置" min="-100" max="100" step="1" value="0"><output class="value"></output>';
    const slider=label.querySelector('input'),out=label.querySelector('output');
    slider.oninput=()=>{
        probe.clear();
        const t=slider.valueAsNumber/100;
        slice.w=range*t;
        slider.style.setProperty('--fill',((1+t)*50)+'%');
        out.textContent=range>1?slice.w.toFixed(2)+' m':(slice.w*1000).toFixed(0)+' mm';
        slider.setAttribute('aria-valuetext',out.textContent);invalidate();
    };
    $('sliders').append(label);slider.oninput();frame(false,false);
}
const probe=instruments({stage,picture,partMeta:metadataFor,partInspect:p=>bench.open(p),select:showRelated,zoomTo:focusOn,isolateTile,invalidate,
    allowed:()=>ready,pause:()=>{setPlay(false);setRotate(false);lastTap=null}});
function toast(s){$('status').textContent=s;$('status').classList.add('show');clearTimeout(notifyTimer);notifyTimer=setTimeout(()=>$('status').classList.remove('show'),1900)}
function icon(id,name){$(id).querySelector('use').setAttribute('href','#i-'+name)}
function press(id,yes){$(id).setAttribute('aria-pressed',yes?'true':'false')}
function stars(){
    const host=$('universe'),canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
    const w=canvas.width=Math.ceil(innerWidth*1.25),h=canvas.height=Math.ceil(innerHeight*1.25);
    const rand=randomSource(42);
    for(let i=0;i<w*h/2700;i++){
        const x=rand()*w,y=rand()*h,r=rand()**4*.98+.33,alpha=.07+rand()**3*.39;
        ctx.fillStyle='rgba(203,223,245,'+alpha+')';
        ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fill();
    }
    host.replaceChildren(canvas);
}
function picture(number){return gallery.find(a=>parseInt(a[0])===number)?.[2]||gallery[0]?.[2]||''}
function buildNav(){
    viewDefs.forEach((v,i)=>{
        const b=document.createElement('button');
        b.className='view';b.dataset.group=i;b.title=v.nav+'  ('+(i+1)+')';
        b.innerHTML=`<span class="preview"><img draggable="false" alt=""/><span class="counter">${pad(i+1)}</span></span><span>${v.nav}</span>`;
        b.querySelector('img').src=picture(v.image);
        if([0,2,5].includes(i))b.querySelector('img').style.objectFit='contain';
        b.onclick=()=>choose(i,0);$('chooser').append(b);
    });
    $('ntiles').textContent=metadata.tps.toLocaleString('en');
}
function updateNav(){
    fidelity.sync();
    const cfg=viewDefs[active];
    $('viewname').textContent=cfg.title;$('eyebrow').textContent=cfg.key;
    $('numbers').innerHTML=cfg.stats.map(([label,k])=>`<span class="metric">${label}<b>${k}</b></span>`).join('');
    $$('.view').forEach((b,i)=>{
        b.setAttribute('aria-pressed',i===active);
        if(i===active){const p=b.parentNode;if(p.scrollWidth>p.clientWidth+4)p.scrollTo({left:b.offsetLeft+b.clientWidth/2-p.clientWidth/2,behavior:reduced?'instant':'smooth'})}
    });
    $('presets').replaceChildren();
    cfg.presets.forEach((name,j)=>{
        const b=document.createElement('button');b.textContent=name;b.setAttribute('aria-pressed',j===preset);
        b.onclick=()=>choose(active,j);$('presets').append(b);
    });
    if(active===1)searchButton();
    $('xray').disabled=active>2;
    const sliders=$('sliders');sliders.replaceChildren();
    controls.style.display=cfg.knobs.length?'flex':'none';
    cfg.knobs.forEach((name,i)=>{
        const wrap=document.createElement('label');wrap.className='sliderline';
        wrap.innerHTML=`<span>${name}</span><input type="range" min="0" max="100" value="0" id="control${i}" aria-label="${name}"><output class="value" id="value${i}"></output>`;
        sliders.append(wrap);
        wrap.querySelector('input').oninput=e=>{
            setPlay(false);
            const v=e.target.valueAsNumber/100;
            if(active===6){
                if(i===0){tpsLift=v;if(v<.08)flip=0;}
                else{flip=v;if(tpsLift<.6&&v>.01)tpsLift=.8}
                if(preset>0){
                    // Preserve the captured input while switching to the stack view.
                    preset=0;probe.clear();isolate();frame(true);
                    $$('#presets button').forEach((b,j)=>b.setAttribute('aria-pressed',j===0));
                }
            }else if(active===0&&i===0){stageLift=v;frame(false,false)}
            else deflect=v;
            if(active===6&&preset===0&&!focused){
                target.y=.025+.272*tpsLift+.087*flip;
                view.ppm=Math.min(view.w/1.112,view.h/(.743+.27*tpsLift+.21*flip));
            }
            animT=manualTime();pose();readings();invalidate();
        };
    });
    if(clipped)addDepth();
    readings();
}
function addDepth(){
    const slider=document.createElement('label');slider.className='sliderline';slider.id='crossbar';
    slider.innerHTML='<span>剖切位置</span><input type="range" aria-label="剖切位置" min="-40" max="40" step="1" value="0"><output class="value"></output>';
    const bar=slider.querySelector('input'),out=slider.querySelector('output');
    function number(){
        const v=material.userData.slice.w;
        const val=v.toFixed(1)+' m';
        bar.style.setProperty('--fill',((v+4)*100/8)+'%');
        bar.setAttribute('aria-valuetext',val);out.textContent=val;
    }
    bar.value=Math.round(material.userData.slice.w*10);number();
    bar.oninput=()=>{probe.clear();material.userData.slice.w=bar.valueAsNumber/10;number();invalidate()};
    $('sliders').append(slider);
}
function readings(){
    const vals=active===6?[tpsLift,flip]:active===0?[stageLift,deflect]:[deflect];
    vals.forEach((v,i)=>{
        const slider=$('control'+i);if(!slider)return;
        const pct=Math.round(100*v);
        slider.value=pct;slider.style.setProperty('--fill',pct+'%');
        let value=pct+'%';
        if(active===0&&i===0)value=(15*v).toFixed(1)+' m';
        if(active===2)value=(24.5*v).toFixed(1)+'°';
        $('value'+i).textContent=value;slider.setAttribute('aria-valuetext',value);
    });
}
function isolate(){
    const main=active<5;
    vehicle.root.visible=main;pair.visible=active===5;sample.root.visible=active===6;
    ship.visible=active<=1 || (active===4&&preset===1);
    booster.visible=active===0||active===2||(active===4&&preset!==1);
    ring.visible=active===0||active===3;
    engA.visible=preset!==2;engB.visible=preset===0||preset===2;
    // Display hardware inside the flight deck only when that region is opened.
    for(const m of vehicle.objects)if(m.isMesh && (m.name.includes('• study')||m.userData.interior))m.visible=clipped;
    for(const ob of sample.objects){
        if(ob.userData.component==='petal')ob.visible=preset!==2;
        if(ob.userData.component==='layer'){
            const name=ob.userData.layer;
            ob.visible=preset===3?name==='steel':preset===2?name==='tile':true;
        }
    }
}
function pose(){
    if(!vehicle)return;
    ship.position.y=71+15*stageLift;
    ring.position.y=69+6.3*stageLift;
    for(const f of flaps)f.rotation.y=f.userData.side*deg*(f.userData.fore?45:32)*deflect;
    for(const g of grids)g.rotation.x=g.userData.side*deg*24.5*deflect;
    for(const layer of layers)layer.position.y=layer.userData.rest_m+tpsLift*layer.userData.lift_m;
    center.position.y=.12*tpsLift+.196*flip;
    center.rotation.x=-flip*2.04;
}
function cloneEngine(idx,x,angle){
    const engine=vehicle.by('engine').find(e=>e.parent===ship && e.userData.engine_index===idx);
    if (!engine)throw Error('Missing station '+idx);
    const clone=engine.clone(true);clone.position.set(x,0,0);clone.rotation.set(0,angle*deg,0);
    for (const child of clone.children)child.visible=!/apron|shroud/i.test(child.name);
    pair.add(clone);return clone;
}
// Coordinates are the GLB's right-handed, Y-up system. Angles are in degrees.
const close=(x,y,z,a,e,r,d,w,h)=>({x,y,z,a,e,r,d,w,h});
function spec(){
    const a=active,b=preset;
    if(a===0)return b===2?close(0,34,0,213,-45,67,89,91,49):{length:121,bottom:0,beam:15,angle:b===1?13:146,e:b===1?6:20};
    if(a===1)return [
        {length:50,bottom:71,beam:15,angle:139,e:11},
        {length:50,bottom:71,beam:16,angle:-19,e:6},
        close(0,114,0,142,10,14,33,18,16.6),
        close(0,100,-2.5,171,7,8,23,11.1,8.8)][b];
    if(a===2)return [
        {length:69,bottom:0,beam:15,angle:153,e:-14},
        close(5.10,67.75,-2.7,124,-19,14,14.3,9,6.9),
        close(0,67,0,1,79,0,26,18.4,13.8),
        close(0,22.1,0,145,19,9,30,16.5,14.2)][b];
    if(a===3)return [
        close(0,69.96,0,137,19,-9,17,11,7.8),
        close(0,69.88,0,47,66,6,18,11.7,10.9),
        close(0,69.84,0,63,-50,-15,17,11.8,10),
        close(4.36,70.05,-1.09,115,-16,12,9,5.64,3.86)][b];
    if(a===4)return [
        close(0,.89,0,152,width<height?-69:-61,-22,23,12.72,11.89),
        close(0,71.36,0,4,-76,6,13,18.4,11.4),
        close(0,.48,0,0,-89.94,0,23,11.6,11.6),
        close(0,2.65,0,203,-28,12,27,14.16,9.76)][b];
    if(a===5)return [
        close(0,1.74,0,4,-6,0,12,4.84,4.05),
        close(-1.304,1.31,0,21,-8,18,5.7,2.66,3.11),
        close(.81,1.60,0,-29,-16,-12,7.28,4.18,4.51),
        close(-1.304,1.994,.02,-14,16,9,3.42,2.15,1.755)][b];
    return [
        close(0,.304,0,28,16,0,2.21,1.185,1.003),
        close(0,.005,0,31,48,2,1.93,.922,.759),
        close(0,.78,0,10,17,-11,1.21,.398,.35),
        close(0,.008,0,57,29,0,1.51,1.03,.65)][b];
}
function available(){
    const small=innerHeight>=innerWidth || (innerWidth<=760&&innerHeight>=630);
    const bar=controls.style.display!=='none';
    const compact=innerHeight<=565 && !small;
    const tall=spec().length;
    let top=0,btm=0,left=0,right=0;
    if(small){
        top=$('presets').offsetTop+$('presets').offsetHeight+3;
        btm=bar?controls.offsetHeight+21:10;
        left=right=width*.037;
    }else if(tall || (active===0&&preset===2)){
        top=height*.012;btm=height*.032;
    }else{
        const clear=active===1&&preset>=2||active===2&&preset!==2||active===3&&preset===3||active===4&&preset===3;
        const nudge=width<940?.112:.063;
        left=width*(clear?.22:nudge);right=width*.016;
        top=height*.025;btm=height*(bar?.103:.045);
        if(height/width>.61&&width<1250){top=height*.096;left=width*.14}
        if(compact){left=width*.14;btm=height*.074}
    }
    const boxWidth=Math.max(20,width-left-right),boxHeight=Math.max(80,height-top-btm);
    return {w:boxWidth,h:boxHeight,cx:width/2+(left-right)/2,cy:height/2+(top-btm)/2,small};
}
function frame(resetAngles,resetZoom=true){
    if(bench.active()){detailFrame(resetAngles,resetZoom);return}
    if(!vehicle)return;
    const k=spec(),box=available();
    view={...k,...box,extra:0};
    if(k.length){
        view.extra=active===0?stageLift*15:0;
        const length=k.length+view.extra;
        const elevation=k.e*deg;
        dist=length*1.31;
        const half=length*.5;
        const offset=Math.sin(elevation)*2*half*half/(Math.sqrt(dist*dist+4*(half*Math.sin(elevation))**2)+dist);
        target.set(0,k.bottom+half+offset,0);
        const projected=2*(half-offset)*Math.cos(elevation)*dist/(dist-Math.sin(elevation)*(half-offset));
        const reach=(k.beam*.99)/projected;
        let dx,dy;
        if(box.small){
            dy=Math.min(box.h*(active===1?.821:.879),box.w*.8/reach);
            dx=Math.min(box.w*.43,dy*.36);
            if(active===1)dx=Math.min(dy*.32,box.w*.28);
        }else{
            dx=Math.min(box.w*(active===1?.765:.813),box.h*.747/reach);
            dy=Math.max(box.h*.20,box.h*.837-dx*reach*.82);
            if(box.w/box.h>2.85)dy=Math.max(box.h*.07,box.h*.796-dx*reach);
        }
        view.ppm=Math.hypot(dx,dy)/projected;
        if(resetAngles){
            yaw=k.angle*deg;pitch=elevation;roll=Math.atan2(dx,dy);
        }
    }else{
        target.set(k.x,k.y,k.z);
        dist=k.d;
        if(resetAngles){yaw=k.a*deg;pitch=k.e*deg;roll=k.r*deg}
        view.ppm=Math.min(box.w/k.w,box.h/k.h);
        if(active===6 && box.small && preset!==2)view.ppm*=1.163;
        if(active===0&&preset===2){
            const dx=Math.min(box.w*.80,box.h*3.5),dy=box.h*.61;
            view.ppm=Math.hypot(dx,dy)/83;
            if(box.small){view.ppm=Math.min(box.w/31,box.h/87);if(resetAngles)roll=.25}
            else if(resetAngles)roll=Math.atan2(dx,dy);
        }
    }
    if(resetZoom){zoom=1;pan.set(0,0,0);focused=false}
    invalidate();
}
function cameraUpdate(){
    const dir=new T.Vector3(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
    const pivot=target.clone().add(pan);
    camera.position.copy(pivot).addScaledVector(dir,dist);
    camera.up.set(0,1,0);
    camera.lookAt(pivot);camera.rotateZ(roll);
    camera.near=Math.max(.002,dist*(zoom>14?.05:.0013));camera.far=Math.max(dist*4,active===6?5:220);
    if(bench.active()){camera.near=dist*.105;camera.far=dist*3.3}
    camera.fov=2*Math.atan(height/(2*dist*view.ppm))/deg;
    camera.zoom=zoom;
    camera.setViewOffset(width,height,width/2-view.cx,height/2-view.cy,width,height);
    camera.updateProjectionMatrix();camera.updateMatrixWorld();
}
function cutaway(){
    if(bench.active()){cutDetail();return}
    if(active>2||!ready||piece)return;
    probe.clear();clipped=!clipped;press('xray',clipped);
    if(clipped){
        material.userData.slice.set(Math.sin(yaw),0,Math.cos(yaw),0);
        toast('纵向剖视  ·  内部为示意结构');
    }else material.userData.slice.set(0,0,0,10);
    updateNav();isolate();invalidate();
}
function choose(group=0,item=0){
    if(bench.loading()||bench.active())bench.leave(false);
    active=group;preset=item;
    if(!ready){updateNav();return}
    probe.clear(true);lastTap=null;animT=0;setPlay(false);setRotate(false);
    stageLift=group===0&&preset===3?1:0;deflect=0;
    tpsLift=group===6 && preset===1?0:1;
    flip=group===6 && preset===2?1:0;
    clipped=false;press('xray',false);material.userData.slice.set(0,0,0,10);
    updateNav();isolate();pose();frame(true);
    $('status').classList.remove('show');
}
function setRotate(v){rotating=!!v;press('orbit',v);invalidate()}
function setPlay(v){
    playing=!!v;press('play',v);icon('play',v?'pause':'play');
    if(playing)before=performance.now();
    invalidate();
}
// Map a hand-set pose to the nearest key interval before playback.
function manualTime(){
    const inverse=x=>.5-Math.sin(Math.asin(1-2*clamp(x,0,1))/3);
    if(active===0)return stageLift>.995&&deflect>0?4.07+1.55*inverse(deflect):.33+3.65*inverse(stageLift);
    if(active===6)return flip>0?6.29+1.58*inverse(flip):.21+2.64*inverse(1-tpsLift);
    return 5.5*Math.acos(clamp(1-2*deflect,-1,1))/tau;
}
function tick(dt){
    if(rotating)yaw+=dt*.258;
    if(playing){
        animT+=dt;
        const s=(lo,hi,t)=>{const p=clamp((t-lo)/(hi-lo),0,1);return p*p*(3-2*p)};
        const t=animT%11;
        if(active===0){
            stageLift=s(.33,3.98,t)-s(7.83,10.8,t);
            deflect=s(4.07,5.62,t)-s(6.17,7.69,t);frame(false,false);
        }else if(active===1||active===2)deflect=.5-.5*Math.cos(t*tau/5.5);
        else if(active===6){
            tpsLift=1-s(.21,2.85,t)+s(3.94,6.27,t);
            flip=s(6.29,7.87,t)-s(8.50,10.31,t);
            if(!focused){
                target.y=.025+.272*tpsLift+.087*flip;
                view.ppm=Math.min(view.w/1.112,view.h/(.743+.27*tpsLift+.21*flip));
            }
        }
        pose();readings();
    }
}
function invalidate(){dirty=true;if(ready&&!shouldFrame){shouldFrame=true;requestAnimationFrame(draw)}}
function redraw(){
    cameraUpdate();
    if(post)post(scene,camera,view);
    else renderer.render(scene,camera);
    probe.update(camera,width,height);
}
function draw(now){
    const dt=Math.min(.125,Math.max(0,(now-before)*.001));
    shouldFrame=false;before=now;
    if(!ready||$('partsBrowser').open||$('manual').open||$('gallery').open||$('tileLookup').open)return;
    if(rotating||playing)tick(dt);
    if(dirty||rotating||playing){
        redraw();dirty=false;
    }
    if((rotating||playing)&&!shouldFrame){shouldFrame=true;requestAnimationFrame(draw)}
}
function resize(){
    width=Math.max(stage.clientWidth,1);height=Math.max(stage.clientHeight,1);
    stars();
    if(!renderer)return;
    renderer.setPixelRatio(Math.min(Math.max(1.35,devicePixelRatio||1),2.1,Math.sqrt(3800000/(width*height))));
    renderer.setSize(width,height,false);
    if(vehicle)frame(!piece&&!bench.active(),false);
}
let fingers=new Map(),tap=null,lastTap=null;
const xy=e=>({x:e.clientX,y:e.clientY});
function translate(dx,dy){
    const x=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,0),y=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,1);
    pan.addScaledVector(x,-dx/(view.ppm*zoom)).addScaledVector(y,dy/(view.ppm*zoom));
    invalidate();
}
function magnify(by,x,y){
    const old=zoom;
    zoom=clamp(old*by,.32,active===6?75:1200);
    const rect=stage.getBoundingClientRect();
    translate((x-rect.left-view.cx)*(1-zoom/old),(y-rect.top-view.cy)*(1-zoom/old));
}
stage.addEventListener('wheel',event=>{
    if(!ready)return;
    event.preventDefault();
    magnify(Math.exp(-clamp(event.deltaY*(event.deltaMode===1?.041:.00123),-.6,.6)),event.clientX,event.clientY);
},{passive:false});
stage.addEventListener('contextmenu',e=>e.preventDefault());
stage.addEventListener('pointerdown',e=>{
    if(!ready)return;
    stage.setPointerCapture(e.pointerId);fingers.set(e.pointerId,xy(e));
    setRotate(false);
    tap={...xy(e),moved:fingers.size>1||e.button!==0,t:performance.now()};
    stage.classList.add((e.button!==0||e.shiftKey)?'pan':'grabbing');
});
stage.addEventListener('pointermove',e=>{
    if(!fingers.has(e.pointerId)||!ready)return;
    const prev=fingers.get(e.pointerId),loc=xy(e);
    const dx=loc.x-prev.x,dy=loc.y-prev.y;
    if(tap&&Math.hypot(tap.x-loc.x,tap.y-loc.y)>5)tap.moved=true;
    if(fingers.size===1){
        if((e.buttons&6)||e.shiftKey||e.altKey)translate(dx,dy);
        else{
            const k=tau/Math.max(460,Math.min(1260,Math.max(width,height)))/(piece?1:Math.max(1,Math.min(6,Math.sqrt(zoom)*.62)));
            // Account for camera roll: dragging across the vehicle spins around its long axis.
            yaw-=k*(dx*Math.cos(roll)+dy*Math.sin(roll));
            pitch=clamp(pitch+k*(dy*Math.cos(roll)-dx*Math.sin(roll)),-1.5704,1.5704);
            invalidate();
        }
    }else{
        const t=[...fingers].find(([id,p])=>id!==e.pointerId)[1];
        const ratio=Math.hypot(loc.x-t.x,loc.y-t.y)/Math.max(5,Math.hypot(prev.x-t.x,prev.y-t.y));
        translate(dx*.5,dy*.5);magnify(ratio,(loc.x+t.x)*.5,(loc.y+t.y)*.5);
    }
    fingers.set(e.pointerId,loc);
});
function pickAt(x,y){
    const rect=stage.getBoundingClientRect();
    const mouse=new T.Vector2(2*(x-rect.left)/width-1,1-2*(y-rect.top)/height);
    const ray=new T.Raycaster();ray.setFromCamera(mouse,camera);
    const meshes=[];scene.traverseVisible(o=>{if(o.isMesh&&!o.userData.reference)meshes.push(o)});
    const cut=material.userData.slice;
    return ray.intersectObjects(meshes,false).find(o=>o.point.dot(cut)<=cut.w);
}
function searchButton(){
    const link=document.createElement('button');
    link.id='locate';link.title='按模型编号查找防热瓦 (T)';
    link.innerHTML='<svg><use href="#i-search"/></svg>查瓦';
    link.onclick=openLookup;$('presets').append(link);
}
function openLookup(){
    if(!ready)return;
    $('tileLookup').showModal();$('reference').select();
}
function tileFocus(tile,single=false){
    const {axis,position,hit}=tile.target();
    let visible=true;
    if(!single){
        // Some cuff pieces face the narrow slot between a fixed hinge and
        // the cylindrical shell. Test several real sight lines before zooming.
        const obstacles=[];
        vehicle.root.traverseVisible(o=>{if(o.isMesh)obstacles.push(o)});
        const ray=new T.Raycaster();
        function seen(from){
            const origin=position.clone().addScaledVector(from,dist);
            const direction=hit.point.clone().sub(origin);
            ray.far=direction.length()+.0003;
            ray.set(origin,direction.normalize());
            const first=ray.intersectObjects(obstacles,false).find(o=>o.point.dot(material.userData.slice)<=material.userData.slice.w);
            return first?.object===tile.ob && first.object.geometry.userData.tileIds[first.face.a]===tile.id;
        }
        if(!seen(axis)){
            visible=false;
            const side=Math.sign(position.x);
            for(const c of [[-.052*side,0,1],[.16*side,0,1],[-.35*side,0,1],[side,0,.14],[.05*side,.55,1],[.05*side,-.55,1]]){
                const d=new T.Vector3(...c).normalize();
                if(seen(d)){axis.copy(d);visible=true;break}
            }
        }
    }
    setRotate(false);setPlay(false);
    yaw=Math.atan2(axis.x,axis.z);
    pitch=clamp(Math.asin(axis.y),-1.5704,1.5704);roll=0;
    pan.copy(position).sub(target);
    zoom=clamp(Math.min(view.w,view.h)*(single?.785:.434)/(view.ppm*tile.size),.45,1200);
    focused=true;cameraUpdate();invalidate();
    return visible;
}
function isolateTile(tile){
    if(piece){
        scene.remove(piece);piece.geometry.dispose();piece=null;
        yaw=snapshot.yaw;pitch=snapshot.pitch;roll=snapshot.roll;zoom=snapshot.zoom;
        pan.copy(snapshot.pan);focused=snapshot.focused;
        snapshot=null;
        $('numbers').style.display='';
        isolate();updateNav();invalidate();
    }
    if(!tile)return;
    setPlay(false);setRotate(false);
    snapshot={yaw,pitch,roll,zoom,pan:pan.clone(),focused};
    piece=tile.specimen();fidelity.sync();
    piece.material=uncut;
    scene.add(piece);
    vehicle.root.visible=false;controls.style.display='none';
    $('xray').disabled=true;
    $('viewname').textContent='单片隔热瓦';
    $('eyebrow').textContent='S30   /   TPS '+String(tile.id).padStart(5,'0');
    const {span,triangles}=tile.dimensions();
    $('numbers').innerHTML='<span class="metric">模型最大跨度<b>'+span+' mm</b></span><span class="metric">三角面<b>'+triangles+'</b></span>';
    const back=document.createElement('button');back.textContent='放回飞船';back.onclick=probe.separate;
    $('presets').replaceChildren(back);searchButton();
    tileFocus(tile,true);
}
function locate(number){
    if(!ready||!tileMap[number])return;
    $('tileLookup').close();
    choose(1,1);
    scene.updateMatrixWorld(true);
    const tile=getTile(tileMap[number],number);
    const visible=tileFocus(tile);
    probe.mark(tile.target().hit,active,camera);
    if(!visible){probe.separate();toast('这片瓦被相邻结构遮挡，已切换到单片视图')}
}
$('seek').onsubmit=e=>{e.preventDefault();locate($('reference').valueAsNumber)};
$$('#tileLookup [data-tile]').forEach(b=>b.onclick=()=>locate(+b.dataset.tile));
$('tileLookup').addEventListener('close',()=>invalidate());
function focusOn(p,tile=null){
    if(tile){tileFocus(tile,!!piece);return}
    pan.copy(p).sub(target);zoom=clamp(zoom*2.53,.5,96);focused=true;
    invalidate();
}
function finishDrag(e){
    if(!fingers.has(e.pointerId))return;
    fingers.delete(e.pointerId);
    if(e.type==='pointerup'&&tap&&!tap.moved&&performance.now()-tap.t<430){
        const hit=pickAt(e.clientX,e.clientY);
        const measuring=probe.enabled();
        if(!measuring&&lastTap&&tap.t-lastTap.t<360&&Math.hypot(lastTap.x-tap.x,lastTap.y-tap.y)<27){
            probe.clear(true);
            if(hit)focusOn(hit.point);else frame(true);
            lastTap=null;
        }else{
            probe.mark(hit,active,camera);
            lastTap=measuring?null:tap;
        }
    }
    if(!fingers.size){stage.classList.remove('grabbing','pan');tap=null}
}
for(const event of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(event,finishDrag);
function initGallery(){
    const buildThumb=(v,j,grid)=>{
        const b=document.createElement('button');
        b.title=v[1];b.className=grid?'':'tileThumb';b.setAttribute('aria-label',v[1]);
        b.innerHTML=grid?`<img alt=""><span><small>${pad(j+1)}</small>${v[1]}</span>`:'<img alt="">';
        b.querySelector('img').src=v[2];
        b.onclick=()=>displaySlide(j);
        $(grid?'shelf':'filmstrip').append(b);
    };
    gallery.forEach((v,j)=>{buildThumb(v,j,false);buildThumb(v,j,true)});
    $('gallery').addEventListener('close',()=>invalidate());
    $('manual').addEventListener('close',()=>invalidate());
    $$('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
    $('prev').onclick=()=>displaySlide(shelfIndex-1);
    $('next').onclick=()=>displaySlide(shelfIndex+1);
    $('gridbutton').onclick=()=>{
        const grid=$('gallery').classList.toggle('grid');
        if(grid){$('caption').textContent='渲染图集';$('gridbutton').querySelector('span').textContent='返回'}
        else displaySlide(shelfIndex);
    };
    let touchX=0;
    $('photo').addEventListener('touchstart',e=>{touchX=e.touches[0].pageX},{passive:true});
    $('photo').addEventListener('touchend',e=>{
        const dx=e.changedTouches[0].pageX-touchX;if(Math.abs(dx)>55)displaySlide(shelfIndex+(dx<0?1:-1));
    },{passive:true});
}
function displaySlide(i){
    if(!gallery.length)return;
    shelfIndex=(i+gallery.length)%gallery.length;
    const [name,title,url]=gallery[shelfIndex];
    $('gallery').classList.remove('grid');
    $('gridbutton').querySelector('span').textContent='全部视角';
    $('still').src=url;$('still').alt=title;
    $('caption').innerHTML=`<span>${pad(shelfIndex+1)} / ${gallery.length}</span>${title}`;
    $$('.tileThumb').forEach((b,j)=>{
        b.setAttribute('aria-pressed',j===shelfIndex);
        if(j===shelfIndex)b.parentElement.scrollTo({left:b.offsetLeft-b.parentElement.clientWidth/2+b.offsetWidth/2,behavior:'instant'});
    });
}
function showRelated(number){
    if(!$('gallery').open)$('gallery').showModal();
    displaySlide(Math.max(0,gallery.findIndex(g=>parseInt(g[0])===number)));
}
function openGallery(){
    if(bench.active()){showRelated(bench.photo());return}
    const section=active===1?38:active===2?(preset===3?40:39):37;
    showRelated(clipped?section:viewDefs[active].gallery[preset]);
}
function demo(){
    if(!ready||piece||bench.active()||active>2&&active!==6)return;
    if(active===6&&preset!==0)choose(6,0);
    if(active===0&&preset!==0){
        const lifted=stageLift,tilt=deflect;choose(0,0);
        stageLift=lifted;deflect=tilt;animT=manualTime();
    }
    setPlay(!playing);
}
async function fullscreen(){
    try{
        if(document.fullscreenElement)await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
    }catch{toast('浏览器未开放全屏，可使用系统全屏功能')}
}
$('orbit').onclick=()=>setRotate(!rotating);
$('xray').onclick=cutaway;$('reset').onclick=()=>{
    if(bench.active()){probe.clear(true);setRotate(false);if(clipped)cutDetail();frame(true)}
    else choose(active,preset);
};
$('play').onclick=demo;$('guide').onclick=()=>$('manual').showModal();$('pictures').onclick=openGallery;
$('screen').onclick=fullscreen;if(!document.fullscreenEnabled)$('screen').hidden=true;
window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.repeat&&e.key===' ')return;
    const k=e.key.toLowerCase();
    if($('manual').open||$('tileLookup').open||$('partsBrowser').open)return;
    if($('gallery').open){
        if(k==='arrowright')displaySlide(shelfIndex+1);
        if(k==='arrowleft')displaySlide(shelfIndex-1);
        if(k==='g')$('gallery').close();
        return;
    }
    if(e.target.matches('input[type=range]')&&(k.startsWith('arrow')||['home','end','pageup','pagedown'].includes(k)))return;
    if(k==='b'){e.preventDefault();bench.show();return}
    if(k==='d'){if(!e.repeat)fidelity.toggle();return}
    if(k==='m'){probe.toggle();return}
    if(k==='t'){openLookup();return}
    if(k==='i'){
        if(bench.active()&&!probe.active())bench.toggle();
        else probe.separate();
        return;
    }
    if(k==='escape'&&probe.active()){probe.cancel();return}
    if(bench.active()){
        if(k==='escape'){e.preventDefault();bench.leave();return}
        if(k==='arrowright'||k==='arrowleft'){e.preventDefault();bench.advance(k==='arrowright'?1:-1);return}
        if(k==='0'||k==='home'){$('reset').click();return}
    }
    if(k===' ') {e.preventDefault();demo()}
    else if('1234567'.includes(k)&&k.length===1)choose(+k-1);
    else if(k==='g')openGallery();
    else if(k==='r')setRotate(!rotating);
    else if(k==='f')fullscreen();
    else if(k==='c')cutaway();
    else if(ready&&(k==='q'||k==='e')){roll+=(k==='e'?5:-5)*deg;invalidate()}
    else if(k==='0'||k==='home')choose(active,preset);
    else if(k==='?'||k==='h')$('manual').showModal();
    else if(k==='arrowright'||k==='arrowleft')choose((active+7+(k==='arrowright'?1:-1))%7);
});
function failure(e){
    console.warn('3D preview unavailable',e);
    ready=false;intro.classList.remove('ready');intro.classList.add('alert');
    $('message').textContent='当前浏览器无法启动三维预览。点击这里打开离线渲染图集。';
    intro.onclick=openGallery;
    $('stage').style.background='center / contain no-repeat url("'+picture(1)+'")';
}
async function start(){
    buildNav();initGallery();updateNav();stars();
    renderer=new T.WebGLRenderer({antialias:true,alpha:true,depth:true,stencil:false,powerPreference:'high-performance',premultipliedAlpha:true});
    renderer.setClearColor(0,0);
    renderer.toneMapping=T.AgXToneMapping;
    renderer.toneMappingExposure=1.14;
    renderer.outputColorSpace=T.SRGBColorSpace;
    try{post=opticalPass(renderer)}catch(e){console.warn(e)}
    stage.append(renderer.domElement);
    renderer.domElement.addEventListener('webglcontextlost',event=>{event.preventDefault();failure('WebGL context lost')});
    renderer.domElement.addEventListener('webglcontextrestored',()=>location.reload());
    scene=new T.Scene();camera=new T.PerspectiveCamera(35,1,.01,800);
    material=paint();resize();
    const meshes=Promise.all([model('vehicle',material),model('detail',material)]);
    env=lights(renderer,scene);
    [vehicle,sample]=await meshes;
    ship=vehicle.by('ship')[0];ring=vehicle.by('ring')[0];booster=vehicle.by('booster')[0];
    grids=vehicle.by('grid');flaps=vehicle.by('flap');
    layers=sample.by('layer');center=sample.by('coupon')[0];
    pair=new T.Group();
    engA=cloneEngine(1,-1.304,8);engB=cloneEngine(4,.773,13);
    // The isolated specimen is drawn without a clip plane.
    uncut=paint();
    tileMap=catalogue(vehicle.objects,metadata.tps);
    scene.add(vehicle.root,sample.root,pair);
    if(!ship||!booster||!ring||!center||flaps.length!==4||grids.length!==4||vehicle.by('engine').length!==39)throw Error('Bad assembly');
    ready=true;
    // Standalone local links from the picture and movie catalogue.
    const anchor=/^#view=([0-6])\.([0-3])$/.exec(location.hash);
    const tile=/^#tile=([0-9]{1,5})$/.exec(location.hash);
    if(anchor)choose(+anchor[1],+anchor[2]);
    else if(location.hash==='#cut'){choose(0,0);cutaway()}
    else if(tile&&tileMap[+tile[1]])locate(+tile[1]);
    else choose(active,preset);
    $('message').textContent='正在准备材质';
    redraw();
    new ResizeObserver(()=>resize()).observe(stage);
    requestAnimationFrame(()=>{
        intro.classList.add('ready');
        document.documentElement.setAttribute('data-model','ready');
        invalidate();
    });
}
start().catch(failure);
