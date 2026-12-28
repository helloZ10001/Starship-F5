import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { lights } from '../Viewer/model.js';
import { contactShading } from './contact.js';
const $=id=>document.getElementById(id);
const $$=q=>Array.from(document.querySelectorAll(q));
const payload=JSON.parse($('manifest').textContent);
$('manifest').remove();
const {parts,positions,boards,photos}=payload;
const list=Object.values(parts);
const stack='Assembly_1-200.3mf';
const boardNames=Object.keys(boards);
const s=['A　助推器','B　飞船','C　底座','试配板'];
const atlas=[
  '',
  '底端带 33 个喷口，朝下竖放。将顶部大小插销对准 02 的底孔，合缝时对齐纵向管线。',
  '下接 01，上接 03。上方四处矩形侧槽安装同一种栅格舵。最高处含顶部插销。',
  '双排开窗露在外侧。定位销朝上，下端与 02 配合，上端接入 04 的两个孔。',
  '带瓦面的一侧向前。底面三大三小为喷口，另有一对装配孔。左右两侧安装 07 与 08。',
  '将隔热面与 04 接续。短襟翼 09 和 10 装在鼻锥两侧的斜槽内。',
  '四片完全相同。舵根插入 02 的侧槽，带凸缘的一面朝上。试配板另含一片样品。',
  '正对隔热面看，装在飞船左下侧。两枚插片同时进入 04，瓦纹面朝向观察者。',
  '正对隔热面看，装在飞船右下侧。平整的刻线面向后，瓦纹朝前。',
  '装在 05 的左侧斜肩。较宽插片在下，向内对准铰座，瓦纹朝前。',
  '装在 05 的右侧斜肩。较宽插片在下，左右件的倾斜方向相反。',
  '先核对底部 33 个喷口，再居中放入浅座。铭牌面朝前，收纳时托住底座与筒体。',
  '两枚大小不同的插销与 01 使用相同的直径和插入长度。先测试大小孔的松紧。',
  '大孔靠近端面的方形浅凹。将 06 插入横槽，将 C 的带瓦短翼根插入竖槽。',
  '从 08 截取的局部，包含真实翼根插片和瓦纹。试配后再制作四片襟翼。'
];
const colorSpecs=[
 ['b4bfc5',.80,.267],['87929b',.76,.29],['222933',.18,.55],['37424c',.15,.48],
 ['7c5544',.61,.32],['485361',.53,.38],['dce1e2',.75,.26],['172e40',.38,.38],
 ['374e61',.56,.36],['daa157',.56,.29],['dc9040',.45,.39],['7688a0',.5,.32],['a7b8be',.21,.45]];
const materials=colorSpecs.map(([h,m,r])=>new T.MeshStandardMaterial({color:'#'+h,metalness:m,roughness:r}));
const selectedPaint=materials.map(m=>{
  const o=m.clone();o.color.lerp(new T.Color('#f3a455'),.33);o.emissive.setHex(0x803008);o.emissiveIntensity=.32;return o
});
let w,h,mode=0,bed=0,selected=null,solo=false,pinMode=true,pct=1,playing=0,t0=0,progressFrom=1;
let scene,camera,controls,renderer,group,contact,grid,viewSize,spare,saved,raf=0,need=true;
const shapes=[],pins=[],v3=(...p)=>new T.Vector3(...p),D=Math.PI/180;
const tag=p=>p.id>11?'ABC'[p.id-12]:String(p.id).padStart(2,'0');
const format=x=>String(Math.round(x*1000)/1000);
const matrix=a=>new T.Matrix4().set(...a.flat());
const clamp=t=>Math.max(0,Math.min(1,t));
function ease(t){t=clamp(t);return t*t*(3-2*t)}
function decode(s){
    if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s);
    const t=atob(s),b=new Uint8Array(t.length);
    for(let i=0;i<t.length;i++)b[i]=t.charCodeAt(i);
    return b;
}
const next=()=>new Promise(resolve=>requestAnimationFrame(resolve));
function save(data,name,type){
  const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');
  a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)
}
async function parse(part){
  const stream=new Blob([decode(part.data)]).stream().pipeThrough(new DecompressionStream('gzip'));
  const bin=await new Response(stream).arrayBuffer();
  const view=new DataView(bin),n=view.getUint32(80,true);
  if(n!==part.n||bin.byteLength!==84+n*51)throw Error('Invalid mesh '+tag(part));
  part.raw=new Uint8Array(bin,0,84+n*50);delete part.data;
  const paint=new Uint8Array(bin,84+n*50,n);
  const count=new Uint32Array(materials.length),start=count.slice();
  for(let i=0;i<n;i++)count[paint[i]]++;
  const geom=new T.BufferGeometry();
  let a=0;
  for(let i=0;i<count.length;i++){
    start[i]=a;
    if(count[i])geom.addGroup(3*a,3*count[i],i);
    a+=count[i];
  }
  const p=new Float32Array(n*9),norm=new Int16Array(n*9);
  for(let i=0;i<n;i++){
     const at=84+i*50,k=9*start[paint[i]]++;
     const x=Math.round(32767*view.getFloat32(at,true)),y=Math.round(32767*view.getFloat32(at+4,true)),z=Math.round(32767*view.getFloat32(at+8,true));
     for(let j=0;j<9;j+=3){
        norm[k+j]=x;norm[k+j+1]=y;norm[k+j+2]=z;
        p[k+j]=view.getFloat32(at+12+j*4,true);
        p[k+j+1]=view.getFloat32(at+16+j*4,true);
        p[k+j+2]=view.getFloat32(at+20+j*4,true);
     }
  }
  geom.setAttribute('position',new T.BufferAttribute(p,3));geom.setAttribute('normal',new T.BufferAttribute(norm,3,true));
  geom.computeBoundingBox();geom.computeBoundingSphere();part.geom=geom;
}
function stage(){
  scene=new T.Scene();
  group=new T.Group();scene.add(group);
  camera=new T.OrthographicCamera(-100,100,100,-100,.5,9000);camera.up.set(0,0,1);
  renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});
  renderer.setClearColor(0x000000,0);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.07;
  const surface=$('surface'),canvas=renderer.domElement;
  canvas.setAttribute('aria-label','三维零件　拖动旋转，滚轮缩放');surface.append(canvas);
  lights(renderer,scene);
  scene.environmentIntensity=.90;
  scene.environmentRotation.set(Math.PI*.5,0,-.27);
  const tilt=new T.Quaternion().setFromEuler(scene.environmentRotation);
  scene.children.filter(o=>o.isLight).forEach(o=>o.position.applyQuaternion(tilt));
  contact=contactShading(renderer);
  const boardSurface=new T.Mesh(new T.PlaneGeometry(180,180),new T.MeshBasicMaterial({color:0xe5ebef,side:T.DoubleSide,toneMapped:false}));
  grid=new T.Group();grid.position.set(90,90,-.48);grid.add(boardSurface);
  const ruler=new T.GridHelper(180,18,0x97a8b5,0xc5cfd7);
  ruler.rotation.x=Math.PI/2;ruler.position.z=.15;grid.add(ruler);
  const rim=new T.LineSegments(new T.EdgesGeometry(boardSurface.geometry),new T.LineBasicMaterial({color:0x71879c}));
  rim.position.z=.15;grid.add(rim);scene.add(grid);
  controls=new OrbitControls(camera,canvas);
  controls.enableDamping=false;controls.zoomToCursor=true;controls.screenSpacePanning=true;
  controls.rotateSpeed=.73;controls.minZoom=.40;controls.maxZoom=48;
  controls.addEventListener('change',invalidate);
  controls.addEventListener('start',()=>{if(playing)pause()});
  const picker=new T.Raycaster();let down=null;
  canvas.addEventListener('pointerdown',e=>{down=e.isPrimary?[e.clientX,e.clientY]:null});
  canvas.addEventListener('pointerup',e=>{
     if(!down||e.button!==0||solo||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;
     const b=canvas.getBoundingClientRect();
     picker.setFromCamera(new T.Vector2((e.clientX-b.x)/b.width*2-1,1-(e.clientY-b.y)/b.height*2),camera);
     const hit=picker.intersectObjects(shapes,false)[0];select(hit?.object.userData.p||null)
  });
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('图形上下文已丢失。请重新打开手册或点右上角查看说明。')});
  new ResizeObserver(resize).observe(surface);
}
function invalidate(){
  need=true;
  if(!raf)raf=requestAnimationFrame(render)
}
function render(t){
  raf=0;
  if(playing){
     const nextPct=clamp(progressFrom+playing*(t-t0)/(mode===1?2000:5600));
     progress(nextPct);
     if((playing<0&&nextPct===0)||(playing>0&&nextPct===1))pause()
  }
  if(need){
     need=false;
     if(contact&&w*h*renderer.getPixelRatio()**2<=4700000)contact(scene,camera);
     else renderer.render(scene,camera);
     project();
  }
}
function resize(){
  if(!camera)return;
  w=$('surface').clientWidth;h=$('surface').clientHeight;
  if(!w||!h)return;
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));
  renderer.setSize(w,h,false);framing();invalidate()
}
function framing(){
  if(!viewSize||!w||!h)return;
  const top=w<625?54:48,bottom=w<625?68:h<645?92:123;
  const scale=Math.min((w-(w<550?26:72))/viewSize[0],(h-top-bottom)/viewSize[1]);
  const unit=Math.max(scale,.15);
  camera.left=-w/(2*unit);camera.right=-camera.left;camera.top=h/(2*unit);camera.bottom=-camera.top;
  camera.setViewOffset(w,h,0,(bottom-top)*.5,w,h);camera.updateProjectionMatrix()
}
function target(){
  if(solo)return v3(0,0,0);
  if(mode===1)return v3(11,-1,6.6+10*pct);
  if(mode===2)return v3(90,90,0);
  const axial=ease((pct-.22)/.225),spread=ease((pct-.68)/.32);
  return v3(0,0,306+86*axial-166*spread)
}
function angle(az,el){
  return v3(Math.sin(az*D)*Math.cos(el*D),-Math.cos(az*D)*Math.cos(el*D),Math.sin(el*D)).multiplyScalar(1650)
}
function recenter(){
  controls.target.copy(target());camera.zoom=1;
  camera.position.copy(controls.target).add(solo ? angle(35,23):mode===0?angle(17,13):mode===1?angle(57,17):angle(0,89.99));
  controls.update();framing();invalidate()
}
function progress(fraction){
  const before=target();pct=fraction;
  const delta=target().sub(before);
  camera.position.add(delta);controls.target.add(delta);controls.update();
  const wing=ease(pct/.22),z1=ease((pct-.22)/.225),z2=ease((pct-.445)/.235),d=ease((pct-.68)/.32);
  if(mode===0)viewSize=[214+283*z2,681+177*z1-328*d];
  if(mode===1)viewSize=[48+17*pct,35+18*pct];
  if(mode===2)viewSize=[219,219];
  for(const item of shapes){
    const {m,p,i}=item.userData;
    item.matrix.copy(m);
    let x=0,y=0,z=0;
    if(mode===0){
      const k=p.id,ship=k===4||k===5||(k>=7&&k<=10);
      if(k===6){x=m.elements[0]*43*wing;y=m.elements[1]*43*wing;z=57*z1}
      if(k>=7&&k<=10){const dir=(k%2===0?1:-1)*38*wing;x=m.elements[0]*dir;z=m.elements[2]*dir}
      if(k===1)z=26*z1;
      if(k===2)z=57*z1;
      if(k===3)z=89*z1;
      if(ship)z+=126*z1-430*d;
      if(k===5||k===9||k===10)z+=49*z1;
      x+=(ship?112:-105)*z2*Math.cos(17*D);y+=(ship?112:-105)*z2*Math.sin(17*D);
    }else if(mode===1){x=[0,0,15,21][i]*pct;z=i?20*pct:0}
    const e=item.matrix.elements;e[12]+=x;e[13]+=y;e[14]+=z;item.matrixWorldNeedsUpdate=true
  }
  $('range').value=String(Math.round(pct*1000));$('ratio').textContent=Math.round(pct*100)+'%';
  $('stage').textContent=mode===2?s[bed]:mode===1?'插接试配':pct===0?'合装全貌':pct<.23?'翼面拆装':pct<.45?'筒体分段':pct<.98?'两级分列':'整箭分解';
  framing();invalidate()
}
function pause(){
  playing=0;
  $('play').innerHTML='<i>▶</i><span>'+(pct>.5?'合拢':'分解')+'</span>';invalidate()
}
function toggle(){
  if(solo||mode===2)return;
  if(playing)return pause();
  progressFrom=pct;t0=performance.now();playing=pct>.5?-1:1;
  $('play').innerHTML='<i>Ⅱ</i><span>暂停</span>';invalidate()
}
function button(text,handler,type='btn'){
  const b=document.createElement('button');b.textContent=text;b.className=type;b.addEventListener('click',handler);return b
}
function plateButton(i){
  const file=boardNames[i];return button('保存 '+(i===3?'试配板':String.fromCharCode(i+65)+' 板')+' 3MF',()=>save(decode(boards[file]),file.split('/').at(-1),'model/3mf'),'btn dm')
}
function selection(){
  const p=selected,box=$('actions');
  box.replaceChildren();$('clear').hidden=!p;
  if(p){
    $('name').textContent=tag(p)+'　'+p.title;$('story').textContent=atlas[p.id];
    $('dims').textContent=p.size.map(format).join(' × ')+' mm　/　'+p.n.toLocaleString('zh-CN')+' 面';
    box.append(button(solo?'返回':'单独查看',inspect),button('保存 STL',()=>save(p.raw,p.key+'.stl','model/stl'),'btn dm'));
  }else if(mode===2){
    $('name').textContent=s[bed];$('dims').textContent='180 × 180 mm　/　10 mm 网格';
    $('story').textContent=['四片 06 已同时排入。助推器上段高 178.15 mm，请核对设备的实际可用打印高度。','两段主体竖放，四片襟翼的瓦纹面朝上。打印前请检查从首层开始的附着和支撑。','底座宽 150 mm，深 123 mm。让铭牌和环形托座朝上。','两片试配块、一段翼根和一片 06 可验证三种接口和细纹。'][bed];
    box.append(plateButton(bed))
  }else if(mode===1){
    $('name').textContent='三种接口试配';$('dims').textContent='插销 0.25 mm　/　侧槽 0.22 mm';
    $('story').textContent='数值为单边留量。先试配两枚插销，再将 06 插入横槽，短翼根 C 插入竖槽。';
    box.append(plateButton(3),button('查看排板',()=>{bed=3;switchTo(2)}));
  }else{
    $('name').textContent='整箭与底座';$('dims').textContent='150 × 123 × 625.4 mm';
    $('story').textContent='点击编号查看零件。琥珀色标出插接位置。试配件与正式件分开，打印前请先检查配合。';
    box.append(button('看试配件',()=>switchTo(1)),button('查看排板',()=>{bed=0;switchTo(2)},'btn dm'))
  }
}
function select(p){
  if(solo&&selected!==p){inspect();if(!p)return select(null)}
  if(!solo)pause();
  selected=p;
  for(const shape of shapes)shape.material=p===shape.userData.p&&!solo?selectedPaint:materials;
  for(const b of $$('.part,.pin')){
    const on=b.dataset.key===p?.key;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))
  }
  if(p){
    const row=$('rows').querySelector('[data-key="'+p.key+'"]');
    if(row){
       if(innerWidth>760){
          const b=row.getBoundingClientRect(),r=$('rows').getBoundingClientRect();
          if(b.bottom>r.bottom||b.top<r.top)$('rows').scrollTop+=b.top-r.top-(r.height-b.height)*.5
       }else if($('view').getBoundingClientRect().top<-30)$('view').scrollIntoView({block:'start'})
    }
  }
  selection();invalidate()
}
function inspect(){
  if(!selected)return;
  const prev=selected;
  if(solo){
    solo=false;scene.remove(spare);spare=null;
    group.visible=true;grid.visible=mode===2;
    camera.position.copy(saved.position);controls.target.copy(saved.target);camera.zoom=saved.zoom;viewSize=saved.sizes;
    framing();controls.update();$('stage').textContent=saved.title;$('micro').textContent=saved.sub;
    select(prev)
  }else{
    pause();
    saved={position:camera.position.clone(),target:controls.target.clone(),zoom:camera.zoom,sizes:viewSize.slice(),title:$('stage').textContent,sub:$('micro').textContent};
    solo=true;group.visible=grid.visible=false;
    spare=new T.Mesh(selected.geom,materials);
    const pose=positions[stack].find(x=>x[0]===selected.key)||positions.Fit.find(x=>x[0]===selected.key);
    const m=matrix(pose[1]);m.setPosition(0,0,0);
    const bb=spare.geometry.boundingBox.clone().applyMatrix4(m),size=bb.getSize(v3());
    m.setPosition(bb.getCenter(v3()).negate());
    spare.matrix.copy(m);spare.matrixAutoUpdate=false;scene.add(spare);
    const maxHorizontal=Math.hypot(size.x,size.y)*1.18;
    viewSize=[maxHorizontal,Math.max(maxHorizontal*.63,(size.z*.935+maxHorizontal*.38)*1.14)];
    $('stage').textContent=tag(selected)+'　'+selected.title;$('micro').textContent='单件　/　'+format(selected.volume)+' cm³';
    recenter();selection()
  }
  controlsUi();invalidate()
}
function controlsUi(){
  $('control').hidden=solo||mode===2;$('plates').hidden=solo||mode!==2;$('exit').hidden=!solo;
  $('tags').hidden=solo;$('pins').hidden=solo||!pinMode;
  $('tags').setAttribute('aria-pressed',String(pinMode));
  $('tip').textContent=solo?'拖动旋转　·　滚轮缩放　·　Esc 返回':'拖动旋转　·　滚轮缩放　·　点选查看零件'
}
function switchTo(nextMode){
  if(solo)inspect();
  pause();selected=null;mode=nextMode;pct=1;
  const key=mode===0?stack:mode===1?'Fit':boardNames[bed];
  const layout=positions[key];
  grid.visible=mode===2;group.clear();shapes.length=0;
  for(const [i,[key,pose]] of layout.entries()){
    const p=parts[key],o=new T.Mesh(p.geom,materials);
    o.userData={m:matrix(pose),p,i};o.matrixAutoUpdate=false;shapes.push(o);group.add(o)
  }
  for(const b of $$('[data-mode]')){
    const on=Number(b.dataset.mode)===mode;
    b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))
  }
  for(const b of $$('[data-board]')){
    const on=Number(b.dataset.board)===bed;
    b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))
  }
  $('code').textContent=['FLIGHT 05　/　1 : 200','TEST FIT　/　1 : 200','BUILD PLATE　/　MM'][mode];
  $('micro').textContent=['S30 + B12　·　14 件','A + B　·　06 + C','板面　180 × 180 mm'][mode];
  $('rows').replaceChildren();$('pins').replaceChildren();pins.length=0;
  const kinds=Array.from(new Set(layout.map(o=>parts[o[0]])));
  $('caption').textContent='零件清单　/　'+kinds.length+' 种';
  for(const p of kinds){
    const groupItems=shapes.filter(o=>o.userData.p===p);
    const row=button('',()=>select(p),'part');row.dataset.key=p.key;
    row.innerHTML='<b>'+tag(p)+'</b><em>'+p.title+'</em><i>×'+groupItems.length+'</i>';
    $('rows').append(row);
    const pin=button(tag(p),()=>select(p),'pin');
    pin.setAttribute('aria-label',tag(p)+' '+p.title);pin.dataset.key=p.key;
    const ns='http://www.w3.org/2000/svg';
    const svg=document.createElementNS(ns,'svg');
    svg.setAttribute('style','width:100%;height:100%;position:absolute;inset:0;pointer-events:none');
    const ln=document.createElementNS(ns,'line');
    ln.setAttribute('stroke','#6c8290');ln.setAttribute('stroke-width','1');ln.setAttribute('opacity','.68');
    const dot=document.createElementNS(ns,'circle');
    dot.setAttribute('r','2.5');dot.setAttribute('fill','#c96e22');dot.setAttribute('stroke','#fff');dot.setAttribute('stroke-width','1');
    svg.append(ln,dot);$('pins').append(svg,pin);
    pins.push({o:groupItems[0],pin,svg,ln,dot,p})
  }
  $('rows').scrollTop=0;progress(1);recenter();controlsUi();select(null)
}
function project(){
  if(!pinMode||solo)return;
  const used=[],small=w<560;
  const margin=small?17:23,minY=small?48:47,maxY=h-(small?65:98);
  const scale=(w*camera.zoom)/(camera.right-camera.left);
  for(const el of pins){
    const {o,p,svg,pin,ln,dot}=el;
    const center=o.geometry.boundingBox.getCenter(v3()).applyMatrix4(o.matrixWorld).project(camera);
    const x=(center.x+1)*w*.5,y=(1-center.y)*h*.5;
    const show=x>0&&x<w&&y>0&&y<h;
    svg.style.display=show?'block':'none';pin.hidden=!show;if(!show)continue;
    const k=p.id;
    let side=mode===2?(x>w/2?1:-1):mode===1?([6,14].includes(k)?1:-1):([4,5,6,8,10].includes(k)?1:-1);
    const dx=mode===2?Math.min(48,scale*p.size[0]*.42):mode===1?Math.min(88,scale*8):Math.min(65,Math.max(15,scale*p.size[0]*.58));
    const delta=small?14:22,dist=Math.min(dx+delta+2,Math.max(23,y));
    let sx=Math.max(margin,Math.min(w-margin,x+side*dist)),sy=Math.max(minY,Math.min(maxY,y));
    if(mode===1||mode===2){
      const ext=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
      const centerX=ext.getCenter(v3()).project(camera).x;
      const a=ext.min,b=ext.max;
      const zz=mode===2?ext.min.z:(a.z+b.z)*.5;
      let span=0;
      for(const j of [a.x,b.x])for(const l of [a.y,b.y])
        span=Math.max(span,Math.abs(v3(j,l,zz).project(camera).x-centerX)*w*.5);
      sx=Math.max(margin,Math.min(w-margin,x+side*(span+(small?15:22))));
      if(mode===2&&k===6){sy=Math.min(maxY,y+scale*12);sx=x}
    }
    if(mode===0&&pct>.88&&k===5)sy+=small?15:20;
    if(mode===0&&pct>.88&&k===4)sy-=small?13:17;
    if(mode===1&&k===14)sy-=small?23:35;
    if(mode===1&&k===6)sy+=small?11:18;
    for(let j=0;j<20;j++){
      if(!used.some(([xx,yy])=>Math.abs(xx-sx)<(small?26:36)&&Math.abs(yy-sy)<(small?23:30)))break;
      sy=Math.max(minY,Math.min(maxY,y+(j%2===0?1:-1)*(1+Math.floor(j/2))*(small?22:30)))
    }
    used.push([sx,sy]);
    pin.style.left=sx+'px';pin.style.top=sy+'px';
    for(const [key,v] of [['x1',x],['y1',y],['x2',sx],['y2',sy]])ln.setAttribute(key,v);
    dot.setAttribute('cx',x);dot.setAttribute('cy',y)
  }
}
function fail(reason){
   $('loading').hidden=false;$('progress').hidden=true;$('message').textContent=reason;
}
function hooks(){
   $('play').onclick=toggle;
   $('range').oninput=()=>{playing=0;progress(Number($('range').value)/1000);pause()};
   $('clear').onclick=()=>select(null);$('exit').onclick=inspect;
   $('tags').onclick=()=>{pinMode=!pinMode;controlsUi();invalidate()};
   $('reset').onclick=()=>{pause();recenter()};
   for(const b of $$('[data-mode]'))b.onclick=()=>switchTo(+b.dataset.mode);
   for(const b of $$('[data-board]'))b.onclick=()=>{bed=+b.dataset.board;switchTo(2)};
   window.addEventListener('keydown',e=>{
     if(e.altKey||e.ctrlKey||e.metaKey||$('guide').open||$('photos').open)return;
     const k=e.key.toLowerCase();
     if(e.key===' '&&document.activeElement.tagName!=='BUTTON'){e.preventDefault();toggle()}
     if(k==='i')inspect();
     if(k==='r')$('reset').click();
     if(k==='escape')solo?inspect():select(null);
     if(['1','2','3'].includes(k))switchTo(+k-1)
   });
}
const gallery=[
 ['Assembled','整箭与底座','1∶200 缩比模型渲染，示意配色。'],
 ['Reverse','背风面','左右襟翼之间可以看到背风面的管线和舱门。'],
 ['Exploded','十四件分解图','按大小插销区分各段的装配方向。'],
 ['Fit','试配样件','横槽测试栅格舵，竖槽测试短翼根。'],
 ['Bases','两级底面','33 与 6 个喷口。琥珀色孔对应分离环插销。'],
 ['Joint','热分离环','桌面版将双排开窗和六处支柱做成连体结构。'],
 ['Hinges','翼根与栅格舵','四片栅格舵向外伸展，根部位于分离环下方。'],
 ['Nose','鼻锥与前襟翼','瓦纹朝向迎风面，小片轮廓随鼻锥缩小。'],
 ['Stand','底座与铭牌','分度圈和铭牌文字是底座网格的一部分。']
].filter(a=>photos[a[0]]);
let current=0;
function showPhoto(index){
  if(!gallery.length)return;
  current=(index+gallery.length)%gallery.length;
  const [key,title,text]=gallery[current];
  $('photo').src=photos[key];$('photo').alt=title;
  $('pageNo').textContent=(current+1)+' / '+gallery.length;
  $('photoTitle').textContent=title;$('photoText').textContent=text
}
$('pictures').hidden=gallery.length===0;
$('pictures').onclick=()=>{if(playing)pause();showPhoto(current);$('photos').showModal()};
$('photoExit').onclick=()=>$('photos').close();
$('prev').onclick=()=>showPhoto(current-1);
$('next').onclick=()=>showPhoto(current+1);
$('photos').addEventListener('click',e=>{if(e.target===$('photos'))$('photos').close()});
$('photos').addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft')showPhoto(current-1);
  if(e.key==='ArrowRight')showPhoto(current+1)
});
for(const img of $$('[data-photo]')){
   if(photos[img.dataset.photo])img.src=photos[img.dataset.photo];else img.parentElement.hidden=true
}
$('help').onclick=()=>{if(playing)pause();$('guide').showModal()};
$('close').onclick=()=>$('guide').close();
$('guide').addEventListener('click',e=>{if(e.target===$('guide'))$('guide').close()});
if(document.fullscreenEnabled){
  $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>{});
  document.addEventListener('fullscreenchange',()=>$('full').textContent=document.fullscreenElement?'退出全屏':'全屏')
}else $('full').hidden=true;
async function boot(){
  for(const p of list){
    await parse(p);
    $('progress').value=p.id;
    if(p.n>45000)await next()
  }
  stage();hooks();resize();switchTo(0);
  $('loading').hidden=true;$('message').textContent='就绪';
  document.documentElement.dataset.model='ready';
}
boot().catch(e=>{
   console.error(e);
   fail('当前设备无法加载三维图形。请用支持 WebGL 2 的新版浏览器打开，或点击右上角「装配说明」。')
});
