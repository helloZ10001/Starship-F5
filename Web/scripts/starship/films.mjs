import {readFile,mkdir,copyFile,rename,writeFile,stat} from 'node:fs/promises';
import {existsSync,createReadStream} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {input,hash,raw,output,scratch,source,release,site,written} from './env.mjs';
import {addStreaming} from './stream.mjs';
const ff=process.env.FFMPEG||'ffmpeg';
const cuts=[
  [0,"整箭","第五次试飞构型  ·  S30 飞船与 B12 超级重型助推器"],
  [5,"飞船背风面","飞船背风面  ·  不锈钢壳体、环焊缝与检修盖"],
  [9,"前翼偏转","前翼绕翼根转轴偏转"],
  [12.5,"迎风面","迎风面  ·  六边形隔热瓦延伸到前后翼面"],
  [16,"隔热瓦和翼根","翼根附近使用异形瓦和窄条填缝材料"],
  [19,"热防护分层","热防护分层示意  ·  陶瓷瓦、隔热毡、烧蚀层与钢壳"],
  [23.5,"背部卡位","中心瓦翻转，露出三处卡槽"],
  [26,"纵向剖视","纵向剖视  ·  内部构造为示意"],
  [29.5,"头部舱段","头部舱段  ·  贮箱与支承桁架"],
  [32.5,"贮箱隔板","助推器贮箱  ·  隔板和贯穿管路"],
  [35,"两级拆分","拆分展示  ·  飞船抬升，热分离环随后移开"],
  [40.5,"飞船发动机","飞船尾部  ·  三台海平面型猛禽和三台真空型猛禽"],
  [44,"热分离环","热分离环  ·  排气开口与内部挡板"],
  [46.5,"栅格舵","助推器头部  ·  四片栅格舵绕轴转动"],
  [50,"助推器动力段","助推器尾部  ·  整流罩、接口与发动机防护结构"],
  [53,"33 台猛禽","33 台猛禽  ·  由内向外分为 3、10、20 三组"],
  [57,"两型发动机","左侧为海平面型，右侧为大喷管真空型"],
  [60.5,"管路和线束","动力头  ·  控制盒、线束与金属管路"],
  [64,"合装复位","分级部件复位  ·  完成合装"]
];
const features=[
  {id:'showcase',src:'Starship_Showcase.mp4',tag:'展示片',poster:'H12',title:'从一片瓦到一枚火箭',seconds:120,
    alt:'星舰迎风面掠过暗红的地平线',note:'从隔热瓦的卡槽出发，沿着整枚火箭走到发射塔。原声配乐，含飞行和回收演示。',
    chapters:[]},
  {id:'study',src:'Starship_F5.mp4',tag:'结构巡览',poster:'01',title:'从整箭靠近细节',seconds:70,
    alt:'星舰整箭摄影棚渲染',note:'19 个连续运镜，逐层看清飞船和助推器。无声，带可选中文字幕。',chapters:cuts.map(c=>c.slice(0,2))},
  {id:'catch',src:'Starbase/B12_Return.mp4',tag:'返场慢看',poster:'F01',title:'接住 B12 的八秒',seconds:8,
    alt:'清晨返场的 B12 助推器',note:'竖屏无声镜头。选取第 132 帧，再点「捕获销特写」，从侧面看它如何落到轨面上。',
    chapters:[[1,'末段接近'],[32,'双臂合拢'],[105,'双轨就位'],[132,'捕获销接触'],[159,'双臂承托'],[226,'滑架下移']].map(([f,name])=>[(f-1)/30,name])}
];
function time(t){return new Date(Math.round(t*1000)).toISOString().slice(11,23)}
function track(rows,end){
  return 'WEBVTT\n\n'+rows.map(([t,label,detail],i)=>time(t)+' --> '+time(rows[i+1]?.[0]??end)+'\n'+(detail||label)).join('\n\n')+'\n';
}
export async function sha(p){
  const digest=createHash('sha256');
  for await(const b of createReadStream(p))digest.update(b);
  return digest.digest('hex');
}
async function clip(f,q){
  const key=f.id+'-'+q;
  const src=input(f.src);
  const srcHash=await sha(src);
  let file=src;
  if(release||f.id==='showcase'){
    const cache=join(scratch,'exports');
    await mkdir(cache,{recursive:true});
    const dim=(f.id==='catch'?q+':'+q*16/9:q*16/9+':'+q);
    const bit=q===720?3150:q===1080?6900:19500;
    const head=[];
    const opts=['-map','0:v:0',...(f.id==='showcase'?['-map','0:a:0','-af','atrim=end_sample=5760000,asetpts=N/SR/TB','-c:a','aac','-ar','48000','-b:a','320k','-force_key_frames',f.chapters.map(([t])=>t).join(',')]:['-an']),
      '-sn','-dn','-map_metadata','-1','-map_chapters','-1',
      '-vf','scale='+dim+':flags=lanczos:out_color_matrix=bt709,setsar=1',
      '-c:v','libx264','-preset','slow','-crf',f.id==='showcase'?'17':q===2160?'18.5':'19.5',
      '-maxrate',bit+'k','-bufsize',(bit*2)+'k','-threads',f.id==='showcase'?'14':'7','-profile:v','high',
      '-g',f.id==='catch'?'15':'60','-keyint_min','12','-pix_fmt','yuv420p',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
      '-movflags','+faststart','-metadata','title='+f.title];
    const sig=hash(JSON.stringify([...head,opts,srcHash]));
    file=join(cache,key+'.'+sig.slice(0,16)+'.mp4');
    if(!existsSync(file)||!existsSync(file+'.sha')||raw(file+'.sha')!==await sha(file)){
      console.log('Encoding',key);
      const temp=join(cache,key+'.partial.mp4');
      execFileSync(ff,['-nostdin','-hide_banner','-v','error','-xerror','-y','-threads','3',...head,'-i',src,...opts,temp],{windowsHide:true});
      const result=execFileSync(ff,['-nostdin','-hide_banner','-v','error','-xerror','-threads','4','-i',temp,'-progress','pipe:1','-nostats','-f','null','-'],{encoding:'utf8',windowsHide:true});
      assert.equal(Number([...result.matchAll(/^frame=(\d+)/gm)].at(-1)?.[1]),f.seconds*30);
      await rename(temp,file);await writeFile(file+'.sha',await sha(file));
    }
  }
  const digest=await sha(file);
  const rel='files/'+key+'.'+digest.slice(0,14)+'.mp4',dest=join(site,rel);
  if(!existsSync(dest)||await sha(dest)!==digest)await copyFile(file,dest);
  if(release)assert((await stat(file)).size>f.seconds*53000);
  written.add(rel);
  return {q,src:rel};
}
export async function films(){
  const data=[];
  const chapters=join(source,'Source/Showcase/chapters.json');
  assert(existsSync(chapters));
  const sourceChapters=JSON.parse(raw(chapters));
  assert.equal(sourceChapters[0][0],0);
  features[0].chapters=sourceChapters;
  for(const f of features){
    const {id,src,...record}=f;
    record.tracks=[];
    for(const q of f.id==='showcase'?[720,1080,2160]:[720,1080])record.tracks.push(await clip(f,q));
    if(id==='study')record.vtt=await output('subtitles',track(cuts,f.seconds),'vtt');
    if(id==='showcase'){
      const cues=JSON.parse(raw(join(source,'Source/Showcase/captions.json')));
      assert.equal(cues.at(-1)[1],f.seconds);
      const all=cues.map(([a,b,line],i)=>{
        assert(a<b&&a===(i?cues[i-1][1]:0));
        return time(a+.068)+' --> '+time(b-.088)+'\n'+line+'\n';
      }).join('\n');
      // Reuse the same small timed-text file in the player bundle. Turning
      // captions on during playback must not wait behind the MP4 transfer.
      record.inlineVtt='WEBVTT\n\n'+all;
      record.vtt=await output('description',record.inlineVtt,'vtt');
    }
    if(id==='showcase'&&release)await addStreaming(record,sha);
    data.push(record);
  }
  return data;
}
