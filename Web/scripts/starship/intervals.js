// The reassembled triangle buffers are byte-for-byte equivalent to the offline
// reader. Merge nearby byte ranges, retain each compressed block once and
// bound the memory used for decoded geometry with the reader's LRU.
const loaded=new Map();
let entire=null,canRequest=false;
async function chunk(start,end) {
  if(entire)return entire.subarray(start,end);
  const length=manifest.blocks.at(-1)[3];
  const res=await fetch(__MODEL__,{headers:{Range:'bytes='+start+'-'+(end-1)}});
  if(!res.ok)throw Error('Request failed');
  const bytes=new Uint8Array(await res.arrayBuffer());
  if(res.status===200&&bytes.length===length){
    entire=bytes;return bytes.subarray(start,end);
  }
  if(res.status!==206||res.headers.get('content-range')!=='bytes '+start+'-'+(end-1)+'/'+length||
    bytes.length!==end-start)throw Error('Invalid geometry range');
  canRequest=true;
  return bytes;
}
async function preload(ids){
  const missing=ids.filter(i=>!loaded.has(i)&&!cache.has(i)).sort((a,b)=>a-b);
  if(!missing.length)return;
  const groups=[];
  for(const i of missing){
    const [,,lo,hi]=manifest.blocks[i],last=groups.at(-1);
    if(last&&(lo-last.end<=32768)&&(hi-last.start<1850000)){
      last.end=hi;last.b=i;
    }else groups.push({start:lo,end:hi,a:i,b:i});
  }
  async function fill({start,end,a,b}){
    const bytes=await chunk(start,end);
    for(let i=a;i<=b;i++){
      const [,,lo,hi]=manifest.blocks[i];
      loaded.set(i,bytes.subarray(lo-start,hi-start));
    }
  }
  if(!canRequest&&!entire)await fill(groups.shift());
  for(let i=0;i<groups.length;i+=6)await Promise.all(groups.slice(i,i+6).map(fill));
}
