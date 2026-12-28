'use strict';
// node capture.cjs --out ./opening --width 3840 --start 1 --stop 540
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
const path=require('node:path'),fs=require('node:fs');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const args=process.argv.slice(2);
const option=(k,d)=>args.includes('--'+k)?args[args.indexOf('--'+k)+1]:d;
const width=Number(option('width',3840)),start=Number(option('start',1)),stop=Number(option('stop',540));
const out=path.resolve(option('out','opening'));
const frames=option('frames','')?option('frames').split(',').map(Number):
  Array.from({length:stop-start+1},(_,i)=>i+start);
assert(frames.length&&frames.every(x=>Number.isInteger(x)&&x>=1&&x<=540));
assert(width%16===0&&width>=320&&width<=7680);
const dir=__dirname;
(async()=>{
  const browser=await chromium.launch({
    headless:true,executablePath:process.env.CHROMIUM_PATH||undefined,
    args:['--no-first-run','--disable-background-networking','--disable-gpu']
  });
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1280,height:720}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(pathToFileURL(path.join(dir,'opening.html')).href+'?record',{waitUntil:'load'});
    await page.evaluate(()=>document.fonts.ready);
    const info=await page.evaluate(()=>[window.opening.request,window.timing]);
    assert.equal(info[0],'给我建模一个星舰，越精细越好，我不在意时间和成本的消耗');
    const totalMs=Number(option('total-ms',info[1]?.totalMs));
    assert(Number.isSafeInteger(totalMs)&&totalMs>0,'Expected a single total duration in milliseconds.');
    const test=await page.evaluate(ms=>{
      const {typed,settings,formatTime,elapsedAt,model}=window.opening;
      const ramp=Array.from({length:540},(_,i)=>elapsedAt(i/30,ms).seconds);
      const sample=t=>{const s=settings(t);return [s.stage,s.ratified,Math.round(s.speed)]};
      return {
        text:typed(4.8),model,ramp,last:formatTime(ramp.at(-1)),
        samples:[5.9,6.88,7.125,7.4,8.26,9.27,10.425].map(sample)
      }
    },totalMs);
    assert.equal(test.text,info[0]);
    assert.equal(test.model,'GPT-6.3 Astra');
    assert.deepEqual(test.samples,[
      ['极高','极高',0],['Max','极高',0],['Ultra','极高',0],
      ['Persistent','极高',0],['Ultra','Ultra',0],['Persistent','Persistent',0],
      ['Persistent','Persistent',1]
    ]);
    assert.equal(test.ramp[359],0);
    for(let i=1;i<test.ramp.length;i++)assert(test.ramp[i]>=test.ramp[i-1]);
    if(totalMs===140777371){
      assert.equal(test.ramp[394],641);
      assert.equal(test.last,'39小时 06分钟 17秒');
      for(let i=395;i<=491;i++)assert(test.ramp[i]>test.ramp[i-1]);
    }
    assert.equal(test.ramp.at(-1),Math.floor(totalMs/1000));
    console.log('Verified original prompt, 7 menu states and one continuous timer',test.last);
    console.log('FRAME RATE 30','RESOLUTION',width,width*9/16,'RANGES',frames[0],frames.at(-1),'TOTAL',totalMs);
    fs.mkdirSync(out,{recursive:true});
    let i=0;
    const begin=Date.now();
    for(const n of frames){
      const file=path.join(out,String(n).padStart(4,'0')+'.png');
      const encoded=await page.evaluate(([t,w,ms])=>{
        window.opening.render(t,ms,w);
        return document.querySelector('#film').toDataURL('image/png').split(',')[1];
      },[(n-1)/30,width,totalMs]);
      const blob=Buffer.from(encoded,'base64');
      assert.equal(blob.readUInt32BE(16),width);
      assert.equal(blob.readUInt32BE(20),width*9/16);
      assert.deepEqual(errors,[]);
      fs.writeFileSync(file+'.tmp',blob);
      fs.renameSync(file+'.tmp',file);
      if(++i%30===0||i===frames.length)console.log(i,'/',frames.length,'F',n,'ELAPSED',Date.now()-begin);
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
