import {input,output,cached,inputKey,json,dep,release} from './env.mjs';
import {pack} from './pack.mjs';
import {source} from './env.mjs';
import {join} from 'node:path';

const sharp=dep('sharp');
sharp.concurrency(2);sharp.cache(false);
function labels(){
  const studies=json('Exploded/Studies.json').studies;
  const space=json('Flight/Timeline.json').shots;
  const albums={
    main:['Views/',json('Source/Viewer/gallery.json')],
    flight:['Flight/Views/',space.map(s=>[s.stem,s.title])],
    pad:['Starbase/Views/',Object.entries(json('Source/Starbase/gallery.json'))],
    parts:['Exploded/Views/',studies.map(s=>[s.stem,s.title+'拆解'])],
    desk:['Desktop_1-200/',[['Exploded','十四件分解'],['Assembled','带底座合装'],['Reverse','背风面'],['Bases','喷口与定位孔'],['Joint','分离环与接口'],['Hinges','栅格舵和翼根'],['Nose','鼻锥瓦纹'],['Stand','展示底座'],['Fit','插销与侧槽试配']]],
    plate:['Ortho/',[['lee','整箭背风面'],['wind','整箭迎风面'],['section','全长纵剖'],['s30_end','飞船底视'],['b12_end','助推器底视'],['hsr_end','分离环俯视'],['split','级间分解'],['forward','前翼热防护'],['pair','两种猛禽'],['coupon','隔热层样件'],['back','单片瓦背面']]]
  };
  let all=[];
  for(const [group,[prefix,rows]] of Object.entries(albums)){
    rows.forEach(([stem,title],i)=>{
      const head={desk:'P',plate:'O'}[group];
      const id=head?head+String(i+1).padStart(2,'0'):stem.split('_')[0];
      all.push({id,group,title,src:input(prefix+stem+'.png')});
    });
  }
  if(new Set(all.map(p=>p.id)).size!==112||all.length!==112)throw Error('Missing pictures');
  return all;
}
async function resize(p,mark,width,height,q,extra={}) {
  const {src,id}=p;
  const key=['webp-4',await inputKey(src),width,height,q,extra];
  const data=await cached(key,async()=>sharp(src,{sequentialRead:true})
    .resize({width,height,fit:'inside',withoutEnlargement:true,...extra})
    .webp({quality:q,effort:4,smartSubsample:true}).toBuffer());
  return output(id+mark,data,'webp');
}
export async function archive(){
  const photos=labels();
  const items=[];
  for(const [i,p] of photos.entries()){
    const {src,...meta}=p;
    const {width:w,height:h}=await sharp(src).metadata();
    const strip=w/h>4;
    if(release&&meta.group!=='plate'&&Math.max(w,h)<3000)throw Error('Not a final plate '+meta.id);
    const mini=await resize(p,'-s',strip?1280:812,840,81);
    const large=await resize(p,'-l',strip?6144:3000,3400,strip?94:89);
    items.push({...meta,w,h,mini,large});
    if((i+1)%12===0)console.log('Plates',i+1,'/ 112');
  }
  const by=id=>photos.find(p=>p.id===id);
  const covers={};
  for(const [id,sizes] of [['H01',[960,1680,2560]],['H12',[960,1920]],['01',[960,1920]],['F01',[960,1920]],['12',[1024]]]){
    const p=by(id);
    covers[id]={};
    for(const size of sizes)covers[id][size]=await resize(p,'-w'+size,size,Math.round(size*.63),size>1000?87:84);
  }
  return {items,covers};
}
export async function mesh(){
  const keys=await Promise.all(['Starship_F5.glb','TPS_detail.glb','Source/Viewer/asset.cjs'].map(p=>inputKey(join(source,p))));
  const data=await cached(['mesh-v2',keys],async()=>pack(source));
  return {url:await output('vehicle',data,'bin'),size:data.length};
}
