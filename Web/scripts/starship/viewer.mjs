import * as T from 'three';
import {paint,lights} from 'studio-lights';
import {records} from './records.mjs';
import {views} from './views.mjs';
const D=Math.PI/180,clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const smooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const turn=(a,b,t)=>smooth((t-a)/(b-a));
const V=T.Vector3;
export async function load(url,signal,progress,size){
  const res=await fetch(url,{signal,cache:'force-cache'});
  if(!res.ok)throw Error('Model '+res.status);
  const chunks=[];
  let count=0;
  if(res.body){
    const reader=res.body.getReader();
    while(true){
      const {done,value}=await reader.read();
      if(done)break;
      chunks.push(value);count+=value.length;progress(Math.min(89,Math.round(88*count/size)));
    }
  }else chunks.push(await res.arrayBuffer());
  const stream=new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'));
  const bytes=await new Response(stream).arrayBuffer();
  progress(91);
  return records(new Uint8Array(bytes));
}
export function read(spec,material){
  const buffers=spec.meshes.map(({pos,nrm,tint,surface,indices})=>{
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(pos,3));
    g.setAttribute('normal',new T.BufferAttribute(nrm,3));
    g.setAttribute('aTint',new T.BufferAttribute(tint,3,true));
    g.setAttribute('aSurface',new T.BufferAttribute(surface,3,true));
    g.setIndex(new T.BufferAttribute(indices,1));
    g.computeBoundingBox();g.computeBoundingSphere();
    return g;
  });
  const objects=spec.nodes.map(n=>{
    const o=n.mesh!=null?new T.Mesh(buffers[n.mesh],material):new T.Group();
    o.userData=n;
    if(n.matrix)new T.Matrix4().fromArray(n.matrix).decompose(o.position,o.quaternion,o.scale);
    else{
      if(n.translation)o.position.fromArray(n.translation);
      if(n.rotation)o.quaternion.fromArray(n.rotation);
      if(n.scale)o.scale.fromArray(n.scale);
    }
    return o;
  });
  spec.nodes.forEach((o,i)=>o.children?.forEach(j=>objects[i].add(objects[j])));
  const group=new T.Group();
  for(const i of spec.scene)group.add(objects[i]);
  return {group,objects,by:key=>objects.filter(o=>o.userData.component===key),buffers};
}
export async function mount(canvas,info,onProgress,onChange,onLoss) {
  if(!window.DecompressionStream||!window.WebGL2RenderingContext)throw Error('Unsupported');
  const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
  if(!gl)throw Error('WebGL2 unavailable');
  const abort=new AbortController(),signal=abort.signal;
  let scene,renderer,env,mat,vehicle,sample,raf=0,last=0,dirty=true,visible=true,disposed=false;
  const teardown=()=>{
    disposed=true;
    abort.abort();cancelAnimationFrame(raf);
    vehicle?.buffers.forEach(g=>g.dispose());sample?.buffers.forEach(g=>g.dispose());
    env?.dispose();mat?.dispose();renderer?.dispose();
  };
  const waitForFrame=()=>new Promise(r=>requestAnimationFrame(()=>r()));
  try{
    const {vehicle:body,sample:detail}=await load(info.url,signal,onProgress,info.size);
    await waitForFrame();
    renderer=new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true});
    renderer.setClearColor(0,0);
    renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=1.14;
    scene=new T.Scene();
    const cam=new T.PerspectiveCamera(35,1,.01,1200);
    mat=paint();env=lights(renderer,scene);
    vehicle=read(body,mat);sample=read(detail,mat);
    const ship=vehicle.by('ship')[0],ring=vehicle.by('ring')[0],booster=vehicle.by('booster')[0];
    const flaps=vehicle.by('flap'),grids=vehicle.by('grid'),layers=sample.by('layer'),center=sample.by('coupon')[0];
    const pair=new T.Group(),engines=[];
    for(const [i,x,a] of [[1,-1.304,8],[4,.773,13]]){
      const parent=vehicle.by('engine').find(e=>e.parent===ship&&e.userData.engine_index===i);
      const copy=parent.clone(true);copy.position.set(x,0,0);copy.rotation.set(0,a*D,0);
      for(const c of copy.children)if(c.userData.cover)c.visible=false;
      engines.push(copy);pair.add(copy);
    }
    scene.add(vehicle.group,pair,sample.group);
    onProgress(95);
    const target=new V(),pan=new V(),pivot=new V(),dir=new V(),xaxis=new V(),yaxis=new V();
    let width=1,height=1,zoom=1,dist=160,scale=4,yaw=0,pitch=0,roll=0;
    let mode=0,shot=0,params={},spin=false,animate=false,clip=false,phase=0;
    let k=views[0].shots[0];
    const current=()=>({mode,shot,spin,animate,clip,zoom,params:{...params}});
    const notify=()=>onChange(current());
    const setPose=()=>{
      if(mode===0){ship.position.y=71+15*params.lift;ring.position.y=69+6.3*params.lift}
      else {ship.position.y=71;ring.position.y=69}
      for(const f of flaps) f.rotation.y=f.userData.side*D*(f.userData.fore?45:32)*params.deflect;
      for(const g of grids) g.rotation.x=g.userData.side*D*24.5*params.deflect;
      for(const layer of layers)layer.position.y=layer.userData.rest_m+params.layers*layer.userData.lift_m;
      center.position.y=.12*params.layers+.196*params.flip;center.rotation.x=-params.flip*2.04;
    };
    function fit(reset=false){
      setPose();
      const w=width*.952,h=Math.max(50,height-66);
      if(k.h){
        const len=k.h+(mode===0?15*params.lift:0);
        const a=k.el*D,half=len*.5;
        dist=len*1.41;
        const shift=Math.sin(a)*2*half*half/(Math.sqrt(dist*dist+4*(half*Math.sin(a))**2)+dist);
        target.set(0,k.b+half+shift,0);
        const projected=2*(half-shift)*Math.cos(a)*dist/(dist-Math.sin(a)*(half-shift));
        const reach=k.beam/projected;
        let dx,dy;
        if(w/h<1.12){
          dy=Math.min(h*.864,w*.79/reach);
          dx=Math.min(w*.51,dy*(mode===1?.286:.435));
        }else{
          dx=Math.min(w*(mode===1?.767:.858),h*.736/reach);
          dy=Math.max(h*.077,h*.857-dx*reach*.87);
        }
        scale=Math.hypot(dx,dy)/projected;
        roll=Math.atan2(dx,dy);
      }else{
        target.set(k.x,k.y,k.z);dist=k.dist;
        scale=Math.min(w/k.span,h/k.high);
        if(mode===5&&shot!==2){
          target.y=.024+.267*params.layers+.102*params.flip;
          scale=Math.min(w/1.13,h/(.796+.27*params.layers+.22*params.flip));
        }
        roll=k.roll*D;
      }
      if(reset){yaw=k.az*D;pitch=k.el*D;zoom=1;pan.set(0,0,0)}
    }
    function update(){
      pivot.copy(target).add(pan);
      dir.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
      cam.position.copy(pivot).addScaledVector(dir,dist);cam.up.set(0,1,0);
      cam.lookAt(pivot);cam.rotateZ(roll);
      cam.near=Math.max(.004,dist*.004);cam.far=Math.max(dist*5,mode===5?6:206);
      cam.fov=2*Math.atan(height/(2*dist*scale))/D;
      cam.aspect=width/height;cam.zoom=zoom;cam.updateProjectionMatrix();cam.updateMatrixWorld();
      if(clip)mat.userData.slice.set(Math.sin(yaw),0,Math.cos(yaw),0);
      else mat.userData.slice.set(0,0,0,100);
    }
    function invalidate(){
      dirty=true;
      if(!raf&&visible&&!document.hidden&&!disposed)raf=requestAnimationFrame(draw);
    }
    function draw(ts) {
      raf=0;
      if(!visible||document.hidden||disposed)return;
      const delta=Math.min(.076,last?(ts-last)*.001:0);last=ts;
      if(spin)yaw+=delta*.294;
      if(animate) {
        phase+=delta;
        if(mode===0){
          const t=phase%10;
          params.lift=turn(.14,3.4,t)-turn(6.57,9.84,t);
          params.deflect=turn(3.15,4.8,t)-turn(5.03,6.69,t);
        }else if(mode===5){
          const t=phase%9;
          params.layers=turn(.14,2.43,t)-turn(6.45,8.85,t);
          params.flip=turn(2.61,4.15,t)-turn(4.79,6.31,t);
        }else params.deflect=.5-.5*Math.cos(phase*1.121);
        fit();notify();
      }
      if(dirty||spin||animate){
        update();
        renderer.render(scene,cam);dirty=false;
      }
      if(spin||animate)invalidate();
    }
    function select(m=mode,p=0){
      mode=m;shot=p;k=views[mode].shots[shot];
      spin=animate=clip=false;phase=0;
      params={lift:mode===0&&shot===2?1:0,deflect:0,layers:shot===1?0:1,flip:shot===2?1:0};
      pairs();
      fit(true);notify();invalidate();
    }
    function pairs(){
      vehicle.group.visible=mode<=3;pair.visible=mode===4;sample.group.visible=mode===5;
      ship.visible=mode===0||mode===1;
      booster.visible=mode===0||mode===2;ring.visible=mode===0||mode===3;
      engines[0].visible=shot!==2;engines[1].visible=shot===0||shot===2;
      for(const l of layers)l.visible=mode!==5||shot!==2||l===center.parent;
      for(const tile of sample.by('petal'))tile.visible=mode!==5||shot!==2;
    }
    function adjust(name,value){
      animate=false;phase=0;
      if(mode===5&&shot!==0){select(5,0);if(name==='flip')params.layers=1}
      params[name]=clamp(value,0,1);
      if(name==='layers'&&value<.7)params.flip=0;
      if(name==='flip'&&value>0)params.layers=1;
      fit();notify();invalidate();
    }
    function toggle(name){
      if(name==='spin')spin=!spin;
      if(name==='animate'){
        if(!animate){
          if(mode===5&&shot!==0)select(mode,0);
          if(mode===5)phase=4.4*params.flip+2.5*(1-params.flip)*params.layers;
          else if(mode===0)phase=params.lift*3.5;
          else phase=Math.acos(clamp(1-2*params.deflect,-1,1))/1.121;
        }
        animate=!animate;
      }
      if(name==='clip')clip=!clip;
      notify();invalidate();
    }
    function resize() {
      const w=Math.max(1,canvas.clientWidth),h=Math.max(1,canvas.clientHeight);
      const dpr=Math.min(2,window.devicePixelRatio||1,Math.sqrt(3800000/w/h),4096/w,4096/h);
      width=w;height=h;renderer.setSize(Math.round(w*dpr),Math.round(h*dpr),false);
      fit();invalidate();
    }
    function translate(dx,dy,factor=zoom){
      xaxis.setFromMatrixColumn(cam.matrixWorld,0);
      yaxis.setFromMatrixColumn(cam.matrixWorld,1);
      pan.addScaledVector(xaxis,-dx/(scale*factor)).addScaledVector(yaxis,dy/(scale*factor));
      pan.clampLength(0,Math.max(height,width)*1.2/scale);invalidate();
    }
    function enlarge(ratio,x=width/2,y=height/2){
      const old=zoom;
      zoom=clamp(zoom*ratio,.52,mode===5?24:124);
      translate((x-width/2)*(old/zoom-1),(y-height/2)*(old/zoom-1),old);
      notify();invalidate();
    }
    function rotate(dx,dy){
      const speed=4.25/Math.max(Math.min(width,height),310)/Math.pow(zoom,.34);
      yaw-=speed*(dx*Math.cos(roll)+dy*Math.sin(roll));
      pitch=clamp(pitch+speed*(dy*Math.cos(roll)-dx*Math.sin(roll)),-1.57036,1.57036);
      spin=false;notify();invalidate();
    }
    const pointers=new Map();
    const listen=(type,fn,opts={})=>canvas.addEventListener(type,fn,{signal,...opts});
    const pos=e=>{
      const r=canvas.getBoundingClientRect();
      return {x:e.clientX-r.x,y:e.clientY-r.y};
    };
    const pinch=()=>{
      const [a,b]=pointers.values();
      return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(.1,Math.hypot(a.x-b.x,a.y-b.y))};
    };
    listen('contextmenu',e=>e.preventDefault());
    let start,tap=0;
    listen('pointerdown',e=>{
      canvas.setPointerCapture(e.pointerId);
      pointers.set(e.pointerId,pos(e));
      if(pointers.size===1){
        start={...pos(e),time:e.timeStamp};canvas.focus({preventScroll:true});
      }else start=null;
    });
    listen('pointermove',e=>{
      if(!pointers.has(e.pointerId))return;
      const a=pointers.get(e.pointerId),b=pos(e);
      const before=pointers.size===2?pinch():null;
      pointers.set(e.pointerId,b);
      if(before){
        const after=pinch();
        enlarge(after.d/before.d,before.x,before.y);
        translate(after.x-before.x,after.y-before.y);return;
      }
      if(pointers.size!==1)return;
      const drag=zoom>1.32&&e.pointerType==='touch'||e.shiftKey||e.buttons&6;
      if(drag)translate(b.x-a.x,b.y-a.y);else rotate(b.x-a.x,b.y-a.y);
    });
    function end(e){
      if(!pointers.has(e.pointerId))return;
      pointers.delete(e.pointerId);
      const p=pos(e);
      if(start&&e.type==='pointerup'&&e.button===0&&e.timeStamp-start.time<310&&Math.hypot(p.x-start.x,p.y-start.y)<6){
        if(tap&&e.timeStamp-tap.time<360&&Math.hypot(tap.x-p.x,tap.y-p.y)<24){
          if(zoom>=1.75){pan.set(0,0,0);zoom=1;notify();invalidate()}
          else enlarge(2.8,p.x,p.y);
          tap=null;
        }else tap={...p,time:e.timeStamp};
      }else tap=null;
      start=null;
    }
    for(const action of ['pointerup','lostpointercapture','pointercancel'])listen(action,end);
    listen('wheel',e=>{
      e.preventDefault();
      const p=pos(e);
      enlarge(Math.exp(clamp(-e.deltaY*(e.deltaMode ? .035 : .00165),-.51,.51)),p.x,p.y);
    },{passive:false});
    listen('keydown',e=>{
      if(e.ctrlKey||e.metaKey||e.altKey)return;
      const actions={ArrowUp:[0,-32],ArrowDown:[0,32],ArrowLeft:[-32,0],ArrowRight:[32,0]};
      if(actions[e.key])(e.shiftKey?translate:rotate)(...actions[e.key]);
      else if(e.key==='+'||e.key==='=')enlarge(1.23);
      else if(e.key==='-')enlarge(1/1.23);
      else if(e.key==='0')select(mode,shot);
      else return;
      e.preventDefault();
    });
    listen('webglcontextlost',e=>{e.preventDefault();onLoss()});
    const ro=new ResizeObserver(resize);ro.observe(canvas);
    const io=new IntersectionObserver(([it])=>{visible=it.isIntersecting;last=0;if(visible)invalidate()});
    io.observe(canvas);
    document.addEventListener('visibilitychange',()=>{last=0;invalidate()},{signal});
    signal.addEventListener('abort',()=>{ro.disconnect();io.disconnect()},{once:true});
    resize();select(0,0);
    onProgress(100);
    return {select,enlarge,toggle,adjust,dispose:teardown,current,resize,
        pause(){animate=false;spin=false;notify();invalidate()}};
  } catch(e) {
    teardown();
    throw e;
  }
}
