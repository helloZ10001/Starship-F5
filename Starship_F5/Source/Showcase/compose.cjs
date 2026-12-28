'use strict';
// Offline composition from the original, lossless Cycles sequences.
// Each chapter can be encoded and reviewed independently before picture lock.
const {fps,shots,positions,chapters,count}=require('./edit.cjs');
const {graphics}=require('./graphics.cjs');
const {createCanvas,loadImage,clearAllCache}=require('@napi-rs/canvas');
const {spawn,execFileSync}=require('node:child_process');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {once}=require('node:events');
const argv=process.argv.slice(2);
const opt=(key,d)=>argv.includes('--'+key)?argv[argv.indexOf('--'+key)+1]:d;
const flag=name=>argv.includes('--'+name);
const ff=process.env.FFMPEG||'ffmpeg';
const work=path.resolve(opt('work','work')),root=path.resolve(__dirname,'../..');
const main=path.resolve(opt('main',path.join(work,'..','frames4k')));
const orbit=path.resolve(opt('orbit',path.join(work,'..','orb-final')));
const plates=opt('proof-plates','');
const draft=!!plates;
const result=path.resolve(opt('out',path.join(work,draft?'proofs':'clips')));
const selected=opt('select','');
const images=opt('images','');
const chapter=opt('chapters','');
const isSample=images||selected;
const fmt=(i,size=4)=>String(i).padStart(size,'0');
const width=+opt('width',isSample?1280:3840),height=width*9/16;
const preset=opt('preset','slow'),threads=+opt('threads',7),crf=+opt('crf',14.25);
const g=JSON.parse(fs.readFileSync(path.join(work,'tracks.json'),'utf8'));
assert(width%16===0&&width>=320);
if(!isSample&&(!chapter||(!draft&&width!==3840)||(draft&&width>1280)))throw Error('Encode requires a list of chapters, complete source sequences and 3840 px.');
if(draft&&(result===root||result.startsWith(root+path.sep)))throw Error('Proofs must be stored outside the delivery directory.');
const cache=new Map(),fileNames=new Map();
const locate=(folder,i,k=4,nearest=false)=>{
  let actual=i;
  const f=path.join(folder,fmt(i,k)+'.png');
  if(nearest&&!fs.existsSync(f)){
    if(!fileNames.has(folder))fileNames.set(folder,fs.readdirSync(folder).filter(s=>/^\d+\.png$/.test(s)).map(s=>parseInt(s)));
    actual=fileNames.get(folder).reduce((a,b)=>Math.abs(b-i)<Math.abs(a-i)?b:a);
  }
  return {file:path.join(folder,fmt(actual,k)+'.png'),actual};
};
function findShot(s){
  const {name,source}=s;
  let file,side,parts,track;
  const pick=(folder,pfx)=>path.join(folder,fs.readdirSync(folder).find(s=>s.startsWith(pfx+'_')&&s.endsWith('.png')));
  if(name==='opening'){
    file=locate(path.join(work, 'opening'),source).file;
    if(draft&&source>361&&!fs.existsSync(file))file=locate(path.join(work,'test-clock'),source).file;
  }else if(['wing','motor'].includes(name)){
    const dirs=name==='motor'?['engineMaster','engine2']:['wingMaster','wing2'];
    const base=path.join(work,dirs[0]),test=path.join(work,dirs[1]);
    const use=draft&&!fs.existsSync(locate(base,source).file)?test:base;
    file=locate(use,source,4,draft).file;
    const data=JSON.parse(fs.readFileSync(file.replace(/\.png$/,'.json'),'utf8'));
    if(!draft)assert.equal(data.n,source);
    parts=Object.fromEntries(Object.values(data.parts).map(p=>[p[2],p]));
  }else if(/^[THK]\d{2}$/.test(name)){
    const dir=path.join(work,'motion',name);
    const alt=path.join(work,'motion-proof',name);
    file=locate(dir,source).file;
    if(draft&&!fs.existsSync(file)){
      if(fs.existsSync(alt))file=locate(alt,source,4,true).file;
      else if(name.startsWith('H'))file=pick(path.join(plates,'Flight','Views'),name);
      else if(name==='K01')file=path.join(plates,'Desktop_1-200','Exploded.png');
      else file=pick(path.join(plates,'Starbase','Views'),({T01:'N01',T02:'F05',T03:'R03',T04:'R02'})[name]);
    }
    if(name==='T03'){
      side=locate(orbit,source,5).file;
      if(draft&&!fs.existsSync(side))side=locate(path.join(work,'..','orbit-b'),source,5,true).file;
      const data=path.join(path.dirname(file),'contacts.json');
      if(!draft||fs.existsSync(data)){
        if(!cache.has(data))cache.set(data,JSON.parse(fs.readFileSync(data,'utf8')));
        track=cache.get(data)[source];
        assert(track);
      }
    }
  }else{
    file=locate(main,source,5).file;
    if(draft&&!fs.existsSync(file))file=locate(main,source,5,true).file;
  }
  return {file,side,parts,track};
}
const canvas=createCanvas(width,height);
const c=canvas.getContext('2d');
let lastName,lastImg;
async function display(file,x=0,w=width,portrait=false){
  let img=lastName===file?lastImg:await loadImage(file);
  assert(img.width&&img.height,file);
  if(!draft){
    assert(img.width>=Math.min(1920,w*.75)&&img.height>=1080,file);
    assert(Math.abs(img.width/img.height-w/height)<.015,file);
  }
  const zoom=Math.max(w/img.width,height/img.height);
  const dx=(img.width-w/zoom)*.5,dy=(img.height-height/zoom)*.5;
  c.drawImage(img,dx,dy,w/zoom,height/zoom,x,0,w,height);
  if(!portrait){lastName=file;lastImg=img}
}
async function draw(frame){
  const s=positions(frame);
  const {file,side,parts,track}=findShot(s);
  c.resetTransform();
  c.globalAlpha=1;
  c.imageSmoothingEnabled=true;
  c.imageSmoothingQuality='high';
  if(side){
    const x=Math.round(height*9/16);
    await display(side,0,x,true);
    await display(file,x,width-x);
  }else await display(file);
  c.save();
  c.scale(width/1920,width/1920);
  if(s.name!=='opening')graphics(c,s,g,parts,track);
  if(draft){
    c.fillStyle='#20252db8';c.fillRect(0,1032,413,48);
    c.font='26px Consolas';c.fillStyle='#ffffff';c.textAlign='left';c.textBaseline='middle';
    c.fillText('PREVIEW   '+fmt(frame)+'   '+s.name,24,1055);
  }
  c.restore();
  return s;
}
function decode(file,n){
  const lines=execFileSync(ff,['-hide_banner','-nostdin','-v','error','-xerror','-threads','3','-i',file,
    '-map','0:v:0','-progress','pipe:1','-nostats','-f','null','-'],{encoding:'utf8',windowsHide:true});
  assert.equal(+[...lines.matchAll(/^frame=(\d+)/gm)].at(-1)[1],n);
}
// Yield between small writes. A 4K RGBA frame is 31.64 MiB, larger
// than the write quota of some Windows pipes under memory pressure.
async function streamFrame(pipe,rgba){
  const block=1024*512;
  assert.equal(rgba.byteLength,width*height*4);
  for(let i=0;i<rgba.byteLength;i+=block){
    const piece=rgba.subarray(i,i+block);
    await new Promise((resolve,reject)=>pipe.write(piece,err=>err?reject(err):resolve()));
  }
}
async function encode(ch){
  const dest=path.join(result,fmt(ch,2)+'.mp4');
  const tmp=dest+'.partial.mp4';
  const a=1+chapters[ch-1][0]*fps;
  const b=ch<chapters.length?chapters[ch][0]*fps:count;
  const n=b-a+1;
  assert(positions(a).chapter===ch&&positions(b).chapter===ch);
  if(fs.existsSync(dest)&&!flag('replace')){
    decode(dest,n);console.log('Verified',dest);return;
  }
  const p=spawn(ff,['-hide_banner','-nostdin','-v','warning','-xerror','-y','-filter_threads','2','-threads','2','-f','rawvideo',
    '-pixel_format','rgba','-video_size',width+'x'+height,'-framerate',fps,'-i','pipe:0',
    '-an','-sn','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
    '-c:v','libx264','-preset',preset,'-profile:v','high','-crf',String(crf),'-threads',String(threads),
    '-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
    '-x264-params','rc-lookahead='+Number(opt('ahead',20))+':sync-lookahead=1',
    '-g','60','-keyint_min','12','-video_track_timescale','90000','-frames:v',String(n),'-movflags','+faststart',tmp],
    {stdio:['pipe','ignore','inherit'],windowsHide:true});
  let failure;
  p.stdin.on('error',e=>{failure=e});
  const done=once(p,'close');
  const begin=Date.now();
  try{
    for(let i=a;i<=b;i++){
      if(failure)throw failure;
      const s=await draw(i);
      await streamFrame(p.stdin,canvas.data());
      if(i%30===0||i===b||s.local===0){
        const m=process.memoryUsage();
        console.log('Chapter',ch,fmt(i),'/',fmt(b),s.name,s.source,Math.round((Date.now()-begin)/1000)+'s','rss',Math.round(m.rss/1048576));
      }
      if(i%3===0){
        if(clearAllCache)clearAllCache();
        if(global.gc)global.gc();
      }
    }
  }finally{p.stdin.end()}
  const [code]=await done;
  assert.equal(code,0);
  decode(tmp,n);
  fs.renameSync(tmp,dest);
  console.log('Encoded',ch,n,dest);
}
async function render(){
  fs.mkdirSync(result,{recursive:true});
  if(isSample){
    const indices=images?images.split(',').map(Number):selected.split(',').map(k=>{
      const [nm,local]=k.split('@'),s=shots.find(o=>o.name===nm);
      assert(s&&Number(local)>0&&Number(local)<=s.n,k);
      return s.start+Number(local);
    });
    for(const i of indices){
      const s=await draw(i);
      const outfile=path.join(result,fmt(i)+'.png');
      fs.writeFileSync(outfile,canvas.toBuffer('image/png'));
      console.log(s.name,i,s.source,path.basename(outfile));
      if(global.gc)global.gc();
    }
  }else{
    for(const n of chapter.split(',').map(Number)){
      if(!Number.isInteger(n)||n<1||n>chapters.length)throw Error('Invalid chapter');
      await encode(n);
      lastName=lastImg=null;
      if(clearAllCache)clearAllCache();
      if(global.gc)global.gc();
    }
  }
}
render().catch(err=>{console.error(err);process.exitCode=1});
