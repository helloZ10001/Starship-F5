const {slides,listing,bytes}=__DATA__;
const cache=new Map();
const $=id=>document.getElementById(id);
let pages,sizes,current=0;

function buffer(path,n){
  if(!cache.has(path))cache.set(path,(async()=>{
    const r=await fetch(path,{mode:'same-origin',credentials:'omit'});
    if(!r.ok)throw Error('Cannot retrieve display data');
    const data=await r.arrayBuffer();
    if(data.byteLength!==n)throw Error('Truncated display data');
    return data;
  })().catch(e=>{cache.delete(path);throw e}));
  return cache.get(path);
}
const unpack=b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')));
export async function blockBuffer(id){
  const [path,at,length]=pages[id];
  const raw=await buffer(path,sizes[path]);
  return unpack(new Uint8Array(raw,at,length)).arrayBuffer();
}
export function address(n,p,solo,frame){
  const id='E0'+n;
  const hash=p?'#e='+n+'&p='+p+(solo?'&solo=1':'')+'&f='+frame:'#'+id;
  if(location.hash!==hash)history.replaceState(null,'',hash);
}
function photograph(n){
  current=(n+slides.length)%slides.length;
  const {code,title,path}=slides[current];
  $('alt-image').src=path;
  $('full-image').href=path;
  $('alt-image').alt=title+'拆解图';
  document.title=$('alt-title').textContent=code+'　'+title;
  Array.from($('sheet-list').children).forEach((b,i)=>b.setAttribute('aria-current',String(i===current)));
  address(current+1);
}
export function showStatic(code){
  if(!$('stills').hidden)return;
  $('app').hidden=true;
  $('stills').hidden=false;
  for(const [i,d] of slides.entries()){
    const b=document.createElement('button');
    b.type='button';b.textContent=d.code;b.title=d.title;
    b.setAttribute('aria-label',d.code+' '+d.title);
    b.onclick=()=>photograph(i);
    $('sheet-list').appendChild(b);
  }
  const h=location.hash.slice(1);
  const pick=code||h.match(/^E0[1-8]$/i)?.[0]?.toUpperCase()||'E0'+new URLSearchParams(h).get('e');
  photograph(Math.max(0,slides.findIndex(p=>p.code===pick)));
  $('repeat').onclick=()=>location.reload();
  window.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey)return;
    if(e.key==='ArrowLeft')photograph(current-1);
    if(e.key==='ArrowRight')photograph(current+1);
  });
}

async function begin(){
  if(!window.WebGL2RenderingContext||!window.DecompressionStream)return showStatic();
  // Some browsers expose the type even when rendering has been disabled.
  const probe=document.createElement('canvas').getContext('webgl2');
  if(!probe)return showStatic();
  probe.getExtension('WEBGL_lose_context')?.loseContext();
  const data=await unpack(await buffer(listing,bytes)).json();
  cache.delete(listing);
  pages=data.pages;sizes=data.sizes;
  for(const id of ['manifest','studies'])$(id).textContent=JSON.stringify(data[id]);
  await import('study-view');
  for(const id of ['manifest','studies'])$(id).textContent='';
}
begin().catch(()=>showStatic());
