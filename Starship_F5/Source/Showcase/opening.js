// The composer, reasoning popover, pointer and elapsed indicator are vector
// drawings. Only the reviewed sequence is played. No account or app actions.
'use strict';
const canvas=document.getElementById('film');
const ctx=canvas.getContext('2d',{alpha:true});
const request='给我建模一个星舰，越精细越好，我不在意时间和成本的消耗';
const model='GPT-6.3 Astra';
const zh='"Microsoft YaHei UI","Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif';
const ui='"Segoe UI","Inter",'+zh;
const weightDark='#18191b',grey='#656669',purple='#332055';
const sat=x=>Math.max(0,Math.min(1,x));
const mix=(a,b,u)=>a+(b-a)*u;
const progress=(a,b,t)=>sat((t-a)/(b-a));
const smooth=u=>u*u*(3-2*u);
const ease=(a,b,t)=>smooth(progress(a,b,t));
const glide=(a,b,t)=>{const u=progress(a,b,t);return u*u*u*(10+u*(6*u-15))};
const cubic=(a,b,t)=>1-(1-progress(a,b,t))**3;
const show=(t,a,b,c,d)=>ease(a,b,t)*(1-ease(c,d,t));
const tau=2*Math.PI;
function local(x,y,k,a,render){
  if(a<=.0001||k<=.0001)return;
  ctx.save();ctx.translate(x,y);ctx.scale(k,k);ctx.globalAlpha*=sat(a);render();ctx.restore();
}
const layer=(a,f)=>local(0,0,1,a,f);
function font(px,weight=400,family=ui){
  ctx.font=weight+' '+px+'px '+family;
  ctx.textBaseline='middle';ctx.textAlign='left';
}
function measure(s,px,w,f){font(px,w,f);return ctx.measureText(s).width}
function label(s,x,y,size,color=weightDark,weight=400,align='left',family=ui) {
  font(size,weight,family);ctx.textAlign=align;ctx.fillStyle=color;ctx.fillText(s,x,y);
}
function centered(s,x,y,size,color=weightDark,weight=400,family=ui){
  label(s,x,y,size,color,weight,'center',family);
}
function color(fill,edge=null,lw=1){
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(edge){ctx.strokeStyle=edge;ctx.lineWidth=lw;ctx.stroke()}
}
function box(x,y,w,h,r,fill,edge,lw){
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);color(fill,edge,lw);
}
function dot(x,y,r,fill,edge,lw){ctx.beginPath();ctx.arc(x,y,r,0,tau);color(fill,edge,lw)}
function stroke(path,edge=weightDark,width=1.45,fill=null){
  const p=new Path2D(path);ctx.lineCap=ctx.lineJoin='round';
  if(fill){ctx.fillStyle=fill;ctx.fill(p)}
  if(edge){ctx.strokeStyle=edge;ctx.lineWidth=width;ctx.stroke(p)}
}
function shadow(x,y,w,h,r,ink,blur,dy){
  ctx.save();
  const k=Math.hypot(ctx.getTransform().a,ctx.getTransform().b);
  ctx.shadowColor=ink;ctx.shadowBlur=blur*k;ctx.shadowOffsetY=k*dy;
  box(x,y,w,h,r,'#fff');
  ctx.restore();
}
function flash(x,y,k,a=0,ink=purple){
  local(x,y,k,1,()=>{
    const p='M .55 -8.75 C 1.55 -9.95 2.7 -9.2 2.44 -7.9 L 1.71 -2.13 L 7.65 -2.13 Q 9.47 -2.12 8.15 -.54 L -.46 8.77 C -1.48 9.84 -2.68 9.15 -2.39 7.78 L -1.56 2.08 L -7.67 2.08 Q -9.54 2.04 -8.20 .4 Z';
    stroke(p,a>0?ink:'#48494b',1.35);
    layer(a,()=>stroke(p,ink,1.39,ink));
  });
}
const infinityPath='M 0 0 C -1.92 -2.05 -3.13 -3.64 -5.4 -3.64 A 3.62 3.62 0 1 0 -5.4 3.60 C -3.25 3.60 -1.71 1.78 0 0 C 1.72 -1.86 3.24 -3.64 5.4 -3.64 A 3.62 3.62 0 1 1 5.4 3.60 C 3.16 3.60 1.67 1.84 0 0 Z';
function infinity(x,y,k,ink='#393a3b',width=1.43){
  local(x,y,k,1,()=>stroke(infinityPath,ink,width));
}
function reset(x,y){
  local(x,y,1,1,()=>stroke('M -8 -7.4 V -2.7 H -3.3 M -7.6 -3 A 8.2 8.2 0 1 1 -7.3 4.12','#4d5054',1.34));
}
function mic(x,y) {
  local(x,y,1,1,()=>{
    box(-4.48,-9.57,8.96,13.44,4.48,null,'#28292a',1.45);
    stroke('M -7.9 .7 C -7.28 9.28 7.28 9.28 7.9 .7 M 0 7.27 V 10.33','#28292a',1.59);
  });
}
function meter(x,y) {
  local(x,y,1,1,()=>{
    const arc=(a,b,c)=>{ctx.beginPath();ctx.arc(0,0,7.23,a,b);ctx.lineWidth=2.73;ctx.lineCap='round';ctx.strokeStyle=c;ctx.stroke()};
    arc(0,tau,'#e7e7e7');
    arc(-1.49,1.5,'#64656a');
  });
}
// The last keystroke confirms the completed Chinese phrase.
const types=[
  [0,'给我'],[.25,'建模'],[.53,'一个'],[.74,'星舰'],[1.27,'，'],[1.44,'越精细'],
  [1.63,'越好，'],[2.63,'我'],[2.86,'不在意'],[3.02,'时间'],[3.76,'和'],
  [4.04,'成本'],[4.23,'的消耗'],[4.70,'']
];
function typed(t){return types.filter(([at])=>t+.004>=at).map(row=>row[1]).join('')}
if(typed(5)!==request)throw Error('Incorrect prompt');
const clicks=[5.36,6.52,7.61,8.68,9.96,11.51];
const W=1120,H=136,ty=H-30;
const menuRight=W-102,menuWidth=352,L=menuRight-menuWidth;
const railStart=L+16,railEnd=menuRight-61,xInf=menuRight-32;
const xHigh=railStart+20+(railEnd-railStart-40)*.6,xMax=railEnd-20-(railEnd-railStart-40)*.2,xUltra=railEnd-20;
const xSpeed=L+28,yRail=ty-57;
const popBottom=ty-24;
const clickPulse=(t,a)=>show(t,a-.055,a,a,a+.123);
function position(t,points){
  let prev=points[0];
  for(const p of points.slice(1)){
    if(t<p[0]){
      const w=progress(prev[0],p[0],t),q=smooth(w),bend=4*q*(1-q)*(p[3]||0);
      const dx=p[1]-prev[1],dy=p[2]-prev[2],len=Math.max(1,Math.hypot(dx,dy));
      return [mix(prev[1],p[1],q)-bend*dy/len,mix(prev[2],p[2],q)+bend*dx/len];
    }
    prev=p;
  }
  return prev.slice(1,3);
}
// Positions and hover delays are in the same local space as the controls.
const path=[
  [4.33,W-221,-21],[4.83,W-167,ty+1,8],[5.20,W-166,ty+1],[5.49,W-166,ty+1],
  [5.98,xHigh-9,yRail+6,-3.4],[6.43,xHigh-4,yRail+3],[6.55,xHigh-4,yRail+3],
  [6.91,xMax+1,yRail+1],[7.33,xInf+38,yRail+2,-2],[7.61,xInf+38,yRail+2],
  [7.94,xInf+11,yRail+3],[8.22,xInf+1.3,yRail+3],[8.73,xInf+1.3,yRail+3],
  [9.36,xSpeed-7,-23,8],[9.48,xSpeed-9.5,-26],[10.12,xSpeed-9.5,-26],
  [10.69,menuRight+26,-4,-26],[11.36,W-34,ty-2,8.3],[11.67,W-34,ty-2]
];
function pointer(t,x,y) {
  const alpha=show(t,4.36,4.603,11.596,11.744);
  const down=Math.max(...clicks.map(a=>clickPulse(t,a)),show(t,6.41,6.52,7.55,7.65)*.48);
  local(x,y,1.08-.077*down,alpha,()=>{
    ctx.save();ctx.shadowBlur=2*ctx.getTransform().a;ctx.shadowColor='#0003';ctx.shadowOffsetY=ctx.getTransform().a;
    const p='M -.1 -.6 L -.04 18.15 L 4.23 13.72 L 7.82 21.18 L 10.81 19.8 L 7.34 12.37 L 13.72 12.14 Z';
    stroke(p,'#fff',2.1,'white');
    ctx.restore();
    stroke(p,'#171717',.96,'#fff');
  });
}
function tooltip(x,bottom,alpha,draw) {
  local(x,bottom+2*(1-alpha),.97+.03*alpha,alpha,()=>{
    ctx.shadowColor='#0002';ctx.shadowBlur=4.5*ctx.getTransform().a;ctx.shadowOffsetY=ctx.getTransform().a;
    draw();
  });
}
function selectTip(t){
  const alpha=show(t,4.932,5.052,5.339,5.407);
  tooltip(menuRight-86,ty-23,alpha,()=>{
    box(-129,-39,258,39,19.5,'#19191b');
    ctx.shadowColor='transparent';
    label('选择推理强度',-113,-19.4,17.2,'#fff',400,'left',zh);
    box(-3,-31.8,124,25.2,13,'#343436');
    centered('Ctrl+Shift+M',59,-19.3,16.4,'#f4f4f4',400);
  });
}
// The slider crosses six detents. Ultra and Persistent share the particle
// field, but the extension into the infinity control occurs only on selection.
function settings(t) {
  const [x,y]=position(t,path);
  const hold=show(t,7.135,7.305,7.61,7.755);
  const persistent=cubic(8.68,8.94,t);
  const stage=t<6.73?'极高':t<6.969?'Max':t<7.2?'Ultra':t<7.625?'Persistent':t<8.68?'Ultra':'Persistent';
  const ratified=t<7.61?'极高':t<8.68?'Ultra':'Persistent';
  const speed=cubic(9.96,10.19,t);
  const drag=t<6.54?xHigh:t<7.61?Math.max(xHigh,Math.min(xUltra,x+4)):xUltra;
  const all=mix(drag,xInf,persistent);
  const luminous=ease(6.96,7.26,t);
  const expanded=show(t,6.942,7.115,7.195,7.325)+show(t,7.72,7.915,8.675,8.844);
  return {t,x,y,drag,all,hold,persistent,stage,ratified,speed,luminous,expanded};
}
let seed=23824;
const rand=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const particles=Array.from({length:42},(_,id)=>({
  u:rand(),v:rand(),radius:.66+1.12*rand(),phase:tau*rand(),speed:.115+.077*rand(),
  weight:.32+rand()*.65,gleam:id%13===0
}));
function starFill(s,base,limit){
  const {t,persistent}=s;
  const width=limit-base,y=yRail-16;
  layer(s.luminous,()=>{
    ctx.beginPath();ctx.roundRect(base,y,width,32,16);ctx.clip();
    const tail=ctx.createLinearGradient(base,0,limit,0);
    tail.addColorStop(0,'#1931bb');tail.addColorStop(.46,'#672bdd');tail.addColorStop(.73,'#843ee0');tail.addColorStop(1,'#5a24ae');
    ctx.fillStyle=tail;ctx.fillRect(base,y,width,32);
    layer(persistent,()=>{
      const night=ctx.createLinearGradient(base,0,limit,0);
      night.addColorStop(0,'#241043');night.addColorStop(.30,'#3e1d69');
      night.addColorStop(.56,'#512780');night.addColorStop(.78,'#311552');night.addColorStop(1,'#1e103c');
      ctx.fillStyle=night;ctx.fillRect(base,y,width,32);
    });
    // Stars travel under the white knob rather than on top of it.
    const shift=t-6.96;
    for(const {u,v,radius,phase,speed,weight,gleam} of particles){
      const dt=shift*(1.25-.35*persistent);
      const p=(u+dt*speed*.50+.005*Math.sin(2*dt+phase)+1)%1;
      const y0=y+5.2+v*21.6+Math.cos(phase+dt*1.8)*2.95;
      const x0=mix(base,base+325,p);
      const shine=.48+.52*Math.sin(phase+dt*3.2)**2;
      const alpha=shine*weight*(1-.161*persistent)*ease(base+1,base+14,x0);
      const size=radius*(.8+.31*shine);
      dot(x0,y0,size,'rgba(255,255,255,'+alpha+')');
      if(gleam){
        dot(x0,y0,2.2*size,'rgba(239,201,255,'+(.087*alpha)+')');
        dot(x0,y0,3.5*size,'rgba(233,204,255,'+(.067*alpha)+')');
      }
    }
  });
}
function slider(s) {
  const {t,persistent,all,drag,hold}=s;
  const isHeld=show(t,6.5,6.6,7.62,7.73);
  const extend=hold*(1-persistent);
  const trackEnd=mix(railEnd,xInf+15,Math.max(extend,persistent));
  const thumbSpan=(xInf-xUltra)*extend*.93;
  const spot=drag;
  const cut=Math.min(trackEnd,all+9);
  box(railStart,yRail-16,trackEnd-railStart,32,16,'#ebebec');
  const blue=ctx.createLinearGradient(railStart,yRail,xUltra,yRail);
  blue.addColorStop(0,'#1773e4');blue.addColorStop(1,'#1864de');
  box(railStart,yRail-16,cut-railStart,32,16,blue);
  layer(1-s.luminous,()=>{
    for(let k=0;k<6;k++){
      const x=mix(railStart+20,xUltra,k/5);
      dot(x,yRail,2.64,x<=spot?'#ffffff57':'#b7b7bb');
    }
  });
  starFill(s,railStart,cut);
  const hover=show(t,7.925,8.03,8.68,8.87);
  const k=.36*isHeld+.74*clickPulse(t,8.68);
  const r=19.5+k;
  const alpha=(1-persistent)*(1-extend);
  layer(alpha,()=>{
    dot(xInf,yRail,18.65,hover>.7?'#eeedef':'#fbfbfb','#ececef',1);
  });
  const x=all-r;
  const wid=2*r+thumbSpan;
  shadow(x,yRail-r,wid,2*r,r,'#00000023',3.1,.95);
  box(x,yRail-r,wid,2*r,r,'#fff','#dcdde0',.77);
  local(xInf,yRail,1-.12*clickPulse(t,8.68),1,()=>infinity(0,0,1.035,'#29292d',1.46));
}
function heading(s) {
  const {t,expanded}=s;
  const top=popBottom-136-21*expanded;
  const cx=(L+menuRight)/2;
  const draw=(title,ink,hasModel,note,opacity,offset)=>{
    layer(opacity,()=>{
      const y=top+28.5+offset;
      centered(title,cx,y,19.3,ink,600);
      if(hasModel){
        centered(model,cx-5.2,y+24.3,16.85,'#2c2e31');
        local(cx+50.7,y+24.5,1,1,()=>stroke('M -2 -3.65 L 1.5 0 L -2 3.7','#717274',1.25));
      }
      if(note)centered(note,cx,y+(hasModel?49.4:24.6),16.3,'#48494f',400,zh);
    });
  };
  const state=[
    [-1,'极高','#182f66',true,''],
    [6.73,'Max','#132c66',true,''],
    [6.969,'Ultra','#6426c5',true,'使用额度消耗更快'],
    [7.20,'Persistent',purple,false,'继续按住即可启用'],
    [7.625,'Ultra','#6426c5',true,'使用额度消耗更快'],
    [8.68,'Persistent',purple,false,'使用额度消耗更快']
  ];
  for(let j=0;j<state.length;j++){
    const [at,name,ink,modelVisible,note]=state[j],next=state[j+1]?.[0]??50;
    const q=ease(at-.004,at+.080,t),leave=ease(next-.028,next+.046,t);
    draw(name,ink,modelVisible,note,q*(1-leave),(1-q)*5-3*leave);
  }
}
function popover(s){
  const {t,speed,expanded}=s;
  const appears=cubic(5.36,5.576,t),hides=ease(10.48,10.675,t);
  const height=136+21*expanded;
  const top=popBottom-height;
  const anchor=menuRight-80;
  const hover=show(t,9.295,9.38,10.19,10.33);
  const opacity=ease(5.367,5.46,t)*(1-hides);
  local(anchor,popBottom+4*(1-appears)+3*hides,.926+.074*appears-.032*hides,opacity,()=>{
    ctx.translate(-anchor,-popBottom);
    shadow(L,top,menuWidth,height,18.8,'#17192116',17,7.0);
    shadow(L,top,menuWidth,height,18.8,'#0000000b',4.5,1.25);
    box(L,top,menuWidth,height,18.8,'#fff','#e8e8ea',.85);
    layer(hover,()=>dot(xSpeed,top+26,17.7,'#f1f1f1'));
    flash(xSpeed,top+26,1.015-clickPulse(t,9.96)*.145,speed);
    reset(menuRight-27,top+26.2);
    heading(s);
    slider(s);
    const infTip=show(t,8.005,8.155,8.665,8.752);
    tooltip(xInf,yRail-25,infTip,()=>{
      box(-51,-39,102,39,18,'#18191b');ctx.shadowColor='transparent';
      centered('Persistent',0,-19.3,16.6,'#fff',400);
    });
    const fastTip=show(t,9.465,9.585,9.944,10.068);
    tooltip(xSpeed,top+3,fastTip,()=>{
      box(-54,-63,108,63,17.55,'#17181a');
      ctx.shadowColor='transparent';
      centered('1.5 倍速度',0,-41.9,17.2,'#fff',400);
      centered('用量更多',0,-19.85,16.5,'#c0c0c2');
    });
  });
}
function pill(s) {
  const {t,speed}=s;
  const names=['极高','Ultra','Persistent'],tones=['#6a6a6c','#6924bc','#483260'];
  const fm=16.55,mw=measure(model,fm);
  const measureTitle=title=>measure(title,fm);
  const a=glide(7.61,7.795,t),b=glide(8.68,8.9,t);
  const space=mix(mix(measureTitle(names[0]),measureTitle(names[1]),a),measureTitle(names[2]),b);
  const right=menuRight-13,left=right-space-5.1-mw;
  const gap=speed*23;
  meter(left-24-gap,ty);
  const start=left-11.6-gap;
  const hover=show(t,4.734,4.866,10.46,10.74);
  layer(hover,()=>box(start,ty-17,menuRight-start,34,17,'#f1f1f1'));
  local(left-15,ty,.72+.28*speed,speed,()=>flash(0,0,.804,1,'#18191a'));
  label(model,left,ty-.1,fm,'#29292b');
  const x=left+mw+5.1;
  const q=ease(7.605,7.766,t),r=ease(8.677,8.852,t);
  for(let i=0;i<3;i++){
    const alpha=[1-q,q*(1-r),r][i];
    const dy=[-q,1-q-r,1-r][i]*4;
    layer(alpha,()=>label(names[i],x,ty+dy-.1,fm,tones[i]));
  }
  selectTip(t);
}
function drawSend(t) {
  const press=clickPulse(t,11.51);
  local(W-34,ty,1-.125*press,1,()=>{
    dot(0,0,19.85,'#111213');
    stroke('M 0 8.65 V -8.9 M -8.4 -.62 L 0 -9.06 L 8.4 -.62','#fff',2.08);
  });
}
function composer(s){
  const {t}=s;
  const zoom=glide(5.09,6.064,t)*(1-glide(10.37,11.337,t));
  const push=ease(0,4.65,t);
  const k=mix(1.466+.05*push,3.375,zoom);
  const end=mix(960+W*(1.466+.05*push)/2,1848,zoom);
  const left=end-W*k;
  const top=mix(466,484,zoom);
  const send=glide(11.566,12.185,t);
  const messageOut=glide(12.12,12.93,t);
  const typedText=typed(t);
  const textSize=mix(22.15,19.10,zoom);
  const x0=mix(left,916,send);
  const y0=mix(top,209,send)-211*messageOut;
  const boxW=mix(W*k,877,send),boxH=mix(H*k,97,send);
  const tx=x0+mix(21*k,32,send);
  const ty0=y0+mix(30.7*k,48.6,send);
  const sz=mix(textSize*k,28.72,send);
  const brand=1-ease(5.07,5.365,t);
  local(960,top-99,1+.023*push,brand,()=>{
    ctx.letterSpacing='-1.35px';
    centered('ChatGPT',0,0,54.8,'#151517',600,'"Segoe UI",Arial,sans-serif');
    ctx.letterSpacing='0px';
  });
  layer(1-ease(11.53,11.94,t),()=>{
    shadow(x0,y0,boxW,boxH,32.5*k,'#2228390b',26,6.2);
    shadow(x0,y0,boxW,boxH,32.5*k,'#05071006',6,1.2);
  });
  layer(1-ease(12.20,12.79,t),()=>{
    const r=mix(32.5*k,43,send);
    box(x0,y0,boxW,boxH,r,'#fff','#e6e6e6',1.45);
    layer(send,()=>box(x0-1,y0-1,boxW+2,boxH+2,r+1,'#f3f3f3'));
    label(typedText,tx,ty0,sz,'#191a1b',400,'left',zh);
    if(t<5.337){
      const last=types.filter(([at])=>t>=at).at(-1)?.[0]??0;
      const on=1-show(t,last+.432,last+.488,last+.825,last+.909);
      layer(on,()=>box(tx+measure(typedText,sz,400,zh)+1.05*k,ty0-.55*sz,1.18*k,sz*1.15,.42*k,'#141416'));
    }
  });
  local(left,top,k,1-ease(11.51,11.655,t),()=>{
    local(30,ty,1,1,()=>stroke('M 0 -8.25 V 8.25 M -8.25 0 H 8.25','#202123',1.78));
    label('帮我批准',62,ty+.02,17.65,'#606164',400,'left',zh);
    pill(s);mic(W-82.35,ty);
    drawSend(t);
    popover(s);
  });
  local(left,top,k,1,()=>pointer(t,s.x,s.y));
}
const CLOCK_START=12.29, CLOCK_STOP=16.43;
function elapsedAt(t,durationMs){
  const full=Math.floor(durationMs/1000);
  const u=progress(CLOCK_START,CLOCK_STOP,t);
  // A single continuous acceleration and deceleration, including the
  // reference time of 10 min 41 s. There are no intermediate stops.
  const anchor=progress(CLOCK_START,CLOCK_STOP,394/30);
  const b=2.4;
  const a=full>641?Math.log(641/(full-641)*(1-anchor)**b)/Math.log(anchor):3.55;
  const s=u**Math.max(1.75,a);
  const seconds=Math.round(full*s/(s+(1-u)**b));
  return {seconds,full};
}
function formatTime(seconds){
  const h=Math.floor(seconds/3600),m=Math.floor(seconds%3600/60),s=seconds%60;
  const pad=n=>('0'+n).slice(-2);
  return (h?h+'小时 ':'')+(h||m?(h?pad(m):m)+'分钟 ':'')+(h||m?pad(s):s)+'秒';
}
function clockGlyph(t) {
  const base=ctx.createLinearGradient(-9,0,9,0);
  base.addColorStop(0,'#5725ac');base.addColorStop(.34,'#7152bd');
  base.addColorStop(.68,'#ab92dd');base.addColorStop(1,'#b6a1dc');
  stroke(infinityPath,base,1.78);
  const q=t*.815+.24;
  layer(.255*(1-ease(16.23,16.51,t)),()=>{
    ctx.setLineDash([6.8,49.25]);ctx.lineDashOffset=-q*56.05;
    stroke(infinityPath,'#5e2cbf',1.67);
  });
}
function clockPill(t,durationMs){
  const seconds=elapsedAt(t,durationMs).seconds;
  const amount=formatTime(seconds);
  const zoom=glide(12.04,13.13,t);
  const y=mix(589,540,zoom);
  const scale=mix(1.72,4.52,zoom);
  const pixels=measure(amount,16);
  // Fractionally expand the pill on changes in digit count. Every frame
  // uses the same center and baseline, including the final reading.
  const anticipation=[1,5,6,3,1];
  let broad=0;
  for(let i=-1;i<=3;i++)broad+=measure(formatTime(elapsedAt(t+i/30,durationMs).seconds),16)*anticipation[i+1]/16;
  broad=Math.max(broad,pixels-3.3);
  const w=121.3+broad;
  local(960,y,scale,ease(11.997,12.303,t),()=>{
    const a=-.5*w;
    box(a,-20.55,w,41.1,20.55,'#fff','#eeeeef',.95);
    local(a+25.75,0,1,1,()=>clockGlyph(t));
    label('处理中',a+45.5,-.1,16,'#242628',400,'left',zh);
    label(amount,a+105.2+(broad-pixels)*.34,-.05,16,'#707275');
  });
}
function drawOpening(t,totalMs=window.timing.totalMs,width=3840) {
  if(canvas.width!==width){canvas.width=width;canvas.height=Math.round(width*9/16)}
  ctx.setTransform(width/1920,0,0,width/1920,0,0);
  const back=ctx.createLinearGradient(0,0,0,1080);
  back.addColorStop(0,'#fff');back.addColorStop(.54,'#fdfdfd');back.addColorStop(1,'#fafafa');
  ctx.fillStyle=back;ctx.fillRect(0,0,1920,1080);
  layer(1-ease(11.61,12.21,t),()=>label('界面复现',1837,78,21.5,'#83858a',400,'right',zh));
  if(t<=12.82)composer(settings(t));
  if(t>=11.995)clockPill(t,totalMs);
  layer(ease(17.58,18,t),()=>box(0,0,1920,1080,0,'#030912'));
}
// Integrate a short shutter during camera moves. The original vector UI is
// redrawn at each sub-frame. Typed glyphs and the count retain hard edges.
let accumulator;
function render(t,totalMs,width=3840,shutter=true){
  const move=show(t,5.135,5.417,5.738,6.037)+show(t,10.417,10.677,11.065,11.316)+show(t,11.52,11.723,11.958,12.18);
  if(!shutter||move<.08){drawOpening(t,totalMs,width);return}
  if(!accumulator||accumulator.width!==width){
    accumulator=document.createElement('canvas');accumulator.width=width;accumulator.height=width*9/16;
  }
  const g=accumulator.getContext('2d',{alpha:false});
  const radius=Math.max(1,Math.ceil(move*width/480)),half=.097*move/30;
  let accumulated=0;
  for(let i=-radius;i<=radius;i++){
    const u=i/(radius+.125);
    const sampleWeight=1-.91*u*u;
    drawOpening(t+half*u,totalMs,width);
    accumulated+=sampleWeight;
    g.globalAlpha=sampleWeight/accumulated;
    g.drawImage(canvas,0,0);
  }
  ctx.resetTransform();ctx.drawImage(accumulator,0,0);
}
window.opening={request,model,typed,settings,elapsedAt,formatTime,render};
if(!location.search.includes('record')){
  let begin,runner;
  const watch=stamp=>{
    const t=Math.max(0,(stamp-begin)*.001);
    const size=Math.min(3840,Math.max(1280,Math.ceil(canvas.clientWidth*devicePixelRatio/16)*16));
    drawOpening(Math.min(t,17.5),window.timing.totalMs,size);
    if(t<17.5)runner=requestAnimationFrame(watch);
  };
  const start=()=>{cancelAnimationFrame(runner);begin=performance.now();runner=requestAnimationFrame(watch)};
  canvas.onclick=start;
  canvas.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();start()}};
  start();
}

