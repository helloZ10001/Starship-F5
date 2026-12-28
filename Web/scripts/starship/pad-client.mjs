import {load,read} from './viewer.mjs';

export async function model(code,paint){
  const {url,size}=__PAD__[code];
  const label=code==='return'?'回收模型':'总装模型';
  let prev=-1;
  const report=n=>{
    if(n===prev)return;
    document.getElementById('msg').textContent='装入'+label+'　'+n+'%　/　'+(size/1e6).toFixed(2)+' MB';
    prev=n;
  };
  report(0);
  const {vehicle}=await load(url,undefined,report,size);
  const data=read(vehicle,paint);
  for(const o of data.objects)o.name=o.userData.name||'';
  return {root:data.group,objects:data.objects,by:data.by};
}
