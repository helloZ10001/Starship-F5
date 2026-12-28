'use strict';
// Titles and tracked annotations. Positions use a 1920 by 1080 layout space
// with independent antialiasing on the native 3840 by 2160 output surface.
const {GlobalFonts}=require('@napi-rs/canvas');
const W=1920,H=1080;
const pale='#eef4fa',ice='#b4cee3',gold='#f4b471',copper='#c07f44',navy='#091828',night='#030912';
const CJK=process.env.TITLE_FONT||'Microsoft YaHei';
const Latin=process.env.DISPLAY_FONT||'Bahnschrift';
const Mono=process.env.MONO_FONT||'Consolas';
for(const fn of [CJK,Latin,Mono])if(!GlobalFonts.has(fn))throw Error('Missing font '+fn);
const PI=Math.PI;
const pad=k=>String(k).padStart(2,'0');
const clamp=t=>Math.min(1,Math.max(0,t));
const ease=(a,b,t)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u)};
const lift=(a,b,t)=>1-(1-clamp((t-a)/(b-a)))**3;
const opacity=(t,start,end,up=.25,down=.23)=>ease(start,start+up,t)*(1-ease(end-down,end,t));
const mix=(a,b,t)=>a+t*(b-a);
function graphics(ctx,s,tracks,layers,contact){
  const {t,u,n,name,local,source}=s;
  const len=n/30;
  const pos=tracks[source];
  function save(alpha,fn){
    if(alpha<=0)return;
    ctx.save();ctx.globalAlpha*=clamp(alpha);fn();ctx.restore();
  }
  function rect(x,y,w,h,color){ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
  function gradient(x1,y1,x2,y2,color,level){
    const g=ctx.createLinearGradient(x1,y1,x2,y2);
    g.addColorStop(0,color+level);g.addColorStop(.55,color+Math.round(parseInt(level,16)*.36).toString(16).padStart(2,'0'));
    g.addColorStop(1,color+'00');rect(0,0,W,H,g);
  }
  function line(points,color,sw=2,progress=1){
    if(progress<=0)return;
    ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=sw;
    let l=0,d=[];
    for(let i=1;i<points.length;i++){
      const [x,y]=points[i-1],[a,b]=points[i];
      const dist=Math.hypot(x-a,y-b);d.push(dist);l+=dist;
    }
    let target=progress*l;
    ctx.moveTo(...points[0]);
    for(let j=0;j<d.length;j++){
      const [x,y]=points[j],[a,b]=points[j+1],q=clamp(target/(d[j]||1));
      ctx.lineTo(mix(x,a,q),mix(y,b,q));
      target-=d[j];if(target<0)break;
    }
    ctx.stroke();
  }
  function arc(x,y,r,stroke,sw=1,start=-PI/2,end=1.5*PI,fill=null){
    ctx.beginPath();
    if(end-start>PI*1.999)ctx.arc(x,y,r,0,2*PI);
    else ctx.arc(x,y,r,start,end);
    if(fill){ctx.fillStyle=fill;ctx.fill()}
    if(stroke){ctx.lineWidth=sw;ctx.strokeStyle=stroke;ctx.stroke()}
  }
  function text(label,x,y,size,ink=pale,weight=400,align='left',font=CJK){
    ctx.font=weight+' '+size+'px "'+font+'"';
    ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=ink;
    ctx.fillText(label,x,y);
  }
  function tag(label,x,y,color=gold,b=1){
    line([[x,y],[x+47,y]],color,3,b);
    text(label,x+65,y,26,color,400,'left',Mono);
  }
  function pin(x,y,q,clr=gold,s=1){
    if(q<.001)return;
    arc(x,y,11*s,night+'aa',4.5*s,-PI/2,(2*q-.5)*PI);
    arc(x,y,11*s,clr,2.3*s,-PI/2,(2*q-.5)*PI);
    arc(x,y,3.6*s*q,null,0,0,2*PI,clr);
  }
  function lead(label,x,y,p,start,end,opts={}){
    const {clr=gold,anchor='left',size=33,elbow=.43,scale=.96,span=155}=opts;
    const b=opacity(t,start,end,.24,.25);
    if(!b)return;
    const tx=p[0]*W,ty=p[1]*H;
    const left=anchor==='left',dx=left?1:-1;
    const q=lift(start+.015,start+.515,t);
    save(b,()=>{
      text(label,x-dx*13*(1-b),y,size,pale,400,anchor);
      const root=x+span*dx,ex=mix(root,tx,elbow);
      const a=Math.atan2(ty-y,tx-ex);
      const linePts=[[root,y],[ex,y],[tx-14*scale*Math.cos(a),ty-14*scale*Math.sin(a)]];
      line(linePts,'#06101b80',3.6,q);
      line(linePts,clr,1.75,q);
      pin(tx,ty,lift(start+.125,start+.56,t),clr,scale);
    });
  }
  function heading(kicker,title,note,start=.04,end=len-.045,opt={}){
    const {x=110,y=123,accent=gold,fg=pale,fg2=ice,size=61,small=33}=opt;
    const b=opacity(t,start,end,.3,.26),shift=32*(1-lift(start,start+.56,t));
    save(b,()=>{
      tag(kicker,x,y,accent,lift(start,start+.6,t));
      text(title,x-2,y+83+shift,size,fg,500);
      if(note)save(ease(start+.21,start+.53,t),()=>text(note,x,y+157+shift,small,fg2));
    });
  }
  function metric(x,y,num,unit,caption,start,end,options={}){
    const {fg=pale,fg2=ice,accent=gold,scale=1}=options;
    const a=opacity(t,start,end,.35,.24);
    save(a,()=>{
      ctx.translate(x,y+(1-lift(start,start+.7,t))*34);ctx.scale(scale,scale);
      text(num,-6,0,116,fg,400,'left',Latin);
      const w=ctx.measureText(num).width;
      text(unit,w+19,16,41,accent);
      text(caption,0,98,34,fg2);
    });
  }
  function foot(title,note,start=.02,end=len-.035,x=112,y=874){
    const b=opacity(t,start,end,.38,.36);
    save(b,()=>{
      gradient(0,1080,0,y-208,'#020813','a4');
      const z=20*(1-lift(start,start+.53,t));
      line([[x,y-60],[x+76,y-60]],gold,3.5,lift(start,start+.53,t));
      text(title,x-2,y+z,51,pale,500);
      if(note)text(note,x,y+79+z,32,'#dfebf5');
    });
  }
  const part=i=>layers[i];
  ctx.lineCap='round';ctx.lineJoin='round';
  switch(name){
    case 'sockets':
      heading('S30   /   TPS','一片隔热瓦','背面的三处卡槽',.03,2.47,{x:112,y:176,size:66});
      pos.slots.forEach(([x,y],i)=>{
        const start=1.05+i*.122;
        save(opacity(t,start,2.49,.23,.135),()=>{
          pin(W*x,H*y,lift(start,start+.31,t),gold,1.57);
        });
      });
      save(1-ease(.0,.41,t),()=>rect(0,0,W,H,night));break;
    case 'layers':{
      heading('S30   /   TPS','防热结构','',.015,4.48,{size:54});
      const rows=[['陶瓷瓦','tile',354],['隔热毡','felt',526],['烧蚀层','char',700],['钢壳与固定销','steel',868]];
      for(let j=0;j<rows.length;j++){
        const [label,id,y]=rows[j];
        lead(label,112,y,pos[id],1.32+.248*j,4.46,{size:35,span:j===3?242:139,elbow:.4});
      }
      save(opacity(t,2.32,4.455),()=>text('局部展平示意',1804,968,28,ice,400,'right'));
      break;
    }
    case 'skin':break;
    case 'shield':
      metric(112,142,'18,350','片','飞船模型上的独立隔热瓦',.01,3.48,{scale:.91});
      break;
    case 'canard':
      heading('S30','前襟翼','绕翼根转轴偏转',.07,3.395,{y:159,size:59});
      break;
    case 'wing':
      heading('S30   /   FLAP','前襟翼装配','',.02,5.39,{y:142,size:58});
      lead('铰链',122,401,part(5),.17,3.05,{span:99});
      lead('翼面骨架',1112,178,part(3),.66,3.40,{span:163,elbow:.24});
      lead('翼面隔热瓦',1787,931,part(1),1.125,4.59,{span:197,anchor:'right',elbow:.27});
      lead('铰链隔热瓦',121,756,part(7),1.71,4.62,{span:194});
      save(opacity(t,4.06,5.433,.19,.22),()=>text('八组部件合拢',112,306,35,ice));
      break;
    case 'ship':
      heading('S30','星舰飞船','',.02,2.44,{y:122,size:61});
      break;
    case 'section':
      heading('S30  +  B12','纵向剖视','内部结构示意',.01,3.46,{y:122,size:60});
      break;
    case 'truss':
      save(opacity(t,.1,2.94),()=>text('头部舱段与桁架',110,137,40,pale));break;
    case 'dome':
      save(opacity(t,.02,2.42),()=>text('贮箱隔板',111,142,42,pale));break;
    case 'separate':
      heading('S30  +  B12','两级拆分','',.025,2.80,{size:57});
      lead('热分离环',1527,827,pos.HSR,3.17,5.44,{anchor:'right',size:38,span:145});
      break;
    case 'motor':
      heading('RAPTOR  2','组装一台猛禽','海平面型',.015,6.945,{size:59,y:111});
      lead('喷管与内衬',110,864,part(1),.05,1.99,{span:202,elbow:.30});
      lead('金属管路',981,104,part(7),.31,2.99,{span:164,elbow:.46});
      lead('控制盒与固定架',110,472,part(5),.73,4.67,{span:267,elbow:.39});
      lead('柔性隔热裙',110,803,part(3),2.05,5.485,{span:195});
      lead('环形集管',1808,895,part(2),2.57,5.33,{span:165,anchor:'right'});
      lead('管夹与紧固件',1811,175,part(8),3.25,5.39,{span:226,anchor:'right'});
      save(opacity(t,5.32,6.89),()=>{
        text('八组部件依次就位',114,442,38,pale);
        line([[115,514],[416,514]],gold,2.55,ease(5.3,5.95,t));
      });
      break;
    case 'power':
      heading('RAPTOR  2','动力头','管路与线束',.02,3.413,{y:146,size:59});break;
    case 'pair':
      save(opacity(t,.06,3.445),()=>{
        tag('SL',112,128);
        text('海平面型',112,205,51,pale,500);
        text('真空型',1808,205,51,pale,500,'right');
        text('RVac',1740,128,27,gold,400,'right',Mono);
        line([[1758,128],[1807,128]],gold,3);
      });break;
    case 'array':
      heading('B12','超级重型','助推器底部',.11,3.94,{size:59,y:145});break;
    case 'count':{
      // The centres come directly from B12 / R-01 through R-33 in Blender.
      const rows=[[0,3,'中心',gold],[3,13,'中圈','#e1f4fa'],[13,33,'外圈','#78ceee']];
      for(let j=0;j<rows.length;j++){
        const [a,b,name,clr]=rows[j];
        const start=.043+j*.385;
        for(let k=a;k<b;k++){
          const p=pos.jets[k];
          const x=p[0]*W,y=p[1]*H;
          const h=start+.34*(k-a)/(b-a);
          save(opacity(t,h,2.47,.135,.25),()=>{
            const q=lift(h,h+.25,t);
            arc(x,y,38,'#00000065',6,-PI/2,(2*q-.5)*PI);
            arc(x,y,38,clr,3.3,-PI/2,(2*q-.5)*PI);
            arc(x,y,4.1*q,null,0,0,PI*2,clr);
          });
        }
        save(opacity(t,start,2.49),()=>{
          text(name,138,459+j*107,40,pale);
          text(String(b-a),390,460+j*107,51,clr,400,'right',Latin);
        });
      }
      metric(1460,487,'33','台','猛禽发动机',.88,2.49);
      break;
    }
    case 'K01':
      gradient(0,0,720,0,'#f7f4ec','bc');
      save(opacity(t,.018,4.93,.34,.3),()=>{
        tag('1 : 200',116,227,'#74401d',lift(0,.53,t));
        text('桌面装配模型',112,340,65,'#122436',600);
        text('14 件可拆分零件',116,438,39,'#20384b');
        line([[117,506],[480,506]],'#6f7c84',2);
      });
      metric(116,640,'605','mm','不含底座',1.16,4.93,{fg:'#112536',fg2:'#24394b',accent:'#74401d',scale:.95});
      break;
    case 'whole':{
      metric(119,151,'121','m','合装模型高度',.02,4.88,{scale:.91});
      const [a,b]=pos.heel,[c,d]=pos.nose;
      const r=Math.atan2((d-b)*H,(c-a)*W);
      const f=opacity(t,.21,4.93,.59,.32);
      save(f,()=>{
        const z=134,hx=-Math.sin(r),hy=Math.cos(r);
        const foot=[a*W+hx*z,b*H+hy*z];
        const tip=[c*W+hx*z,d*H+hy*z];
        line([foot,tip],ice+'cd',1.37,lift(.27,1.38,t));
        for(const [x,y] of [foot,tip]){
          line([[x-hx*21,y-hy*21],[x+hx*8,y+hy*8]],gold,2.4);
          arc(x,y,3.7,null,0,0,Math.PI*2,gold);
        }
        const [x,y]=pos.union;
        arc(x*W+hx*z,y*H+hy*z,5,null,0,0,Math.PI*2,gold);
      });
      break;
    }
    case 'T01':
      foot('星舰与发射塔','美国得克萨斯州 · Starbase 发射场',.1,4.86);break;
    case 'H01':
      save(opacity(t,.015,2.49),()=>{
        tag('FLIGHT   05',111,107);
        text('两级分离',110,182,53,pale,500);
        text('飞行演示',1807,107,30,ice,400,'right');
      });break;
    case 'H05':
      save(opacity(t,.06,2.435),()=>{
        text('S30   /   高空滑行',114,120,40,pale);
      });break;
    case 'H09':
      foot('再入','',.11,2.38,115,921);break;
    case 'T02':
      foot('B12 返场','三台中心发动机点火',.025,2.44);break;
    case 'T03':{
      const f=local+1;
      const x=607.5;
      line([[x,0],[x,H]],'#081622',5.5);
      save(opacity(t,0,8,.18,.25),()=>{
        gradient(0,1080,0,773,'#071328','d7');
        gradient(0,0,0,189,'#091724','aa');
        text('B12',85,77,32,pale,500,'left',Latin);
        text('助推器跟拍',162,76,29,pale);
        text('同步特写',676,76,31,pale);
        text('F '+String(f).padStart(3,'0')+' / 240',1806,76,28,pale,400,'right',Mono);
        if(contact?.pin&&contact?.plate){
          const onScreen=([a,b])=>[(x+(W-x)*a)/W,b];
          const call=(label,px,py,p,from,end,anchor,span)=>{
            const amount=opacity(t,from,end,.24,.25);
            save(amount,()=>{
              rect(anchor==='left'?px-23:px-span-1,py-33,span+23,66,'#06111bc9');
            });
            lead(label,px,py,onScreen(p),from,end,{size:33,anchor,span:span+2,elbow:.32});
          };
          call('捕获销',696,236,contact.pin,.255,3.335,'left',126);
          call('承托轨面',1802,618,contact.plate,.74,3.69,'right',158);
          const [cx,cy]=onScreen(contact.plate);
          // At the first frame of contact the outline is already readable when paused.
          save(f<132?0:1-ease(4.68,5.26,t),()=>{
            const r=32+53*ease(4.365,5.134,t);
            arc(cx*W,cy*H,r,'#06111b94',5.7);
            arc(cx*W,cy*H,r,gold,2.9);
          });
        }
        const a=692,b=1814,dy=999,target=mix(a,b,131/239),cut=mix(a,b,u);
        line([[a,dy],[b,dy]],'#bacdde8a',2.8);
        line([[a,dy],[cut,dy]],gold,3.9);
        line([[target,dy-15],[target,dy+15]],pale,2.8);
        arc(cut,dy,7.5,null,0,0,2*PI,gold);
        const captions=['接近塔臂','双臂合拢','捕获销接触轨面','双臂承托','滑架下移'];
        const points=[1,32,132,159,185,241];
        const idx=points.findLastIndex(v=>v<=f);
        const z=Math.min(1,idx===2?1:(f-points[idx]+1)/6,(points[idx+1]-f)/6);
        save(z,()=>text(captions[idx],691,916,46,pale,500));
        const label=f<132?'接触前':'已接触';
        text('F 132',1810,920,36,f<132?pale:gold,400,'right',Mono);
        if(contact&&f>=132&&contact.gap>.0001)throw Error(label+' 轨面位置');
        save(opacity(t,4.31,5.03,.065,.58),()=>arc(target,dy,11+34*ease(4.326,5.06,t),gold,3.1));
      });
      break;
    }
    case 'T04':break;
    case 'return':{
      save(opacity(t,.06,5.412,.55,.55),()=>{
        tag('FLIGHT   05     /     S30  +  B12',112,111);
        text('星舰',109,216,84,pale,500);
        text('从一片瓦到一枚火箭',112,316,44,ice);
        line([[1304,864],[1799,864]],ice+'9f',1.25,lift(.41,1.34,t));
        text('三维模型与动画演示',1802,811,34,pale,400,'right');
        text('STARSHIP   /   FLIGHT 05',1801,925,32,gold,400,'right',Mono);
      });
      save(ease(4.72,5.477,t),()=>rect(0,0,W,H,'#010205'));break;
    }
  }
}
module.exports={graphics};
