// Derive a transverse section instrument from the model's own offline edition.
// All 219 gzip-covered payloads are copied without reducing vertex precision.
import {source,file,raw,output,dep} from './env.mjs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {gzipSync,gunzipSync} from 'node:zlib';
const base=join(source,'Source/Sections');
const get=name=>raw(join(base,name));
const compiler=dep('esbuild');
const patch=(s,a,b)=>{
  const value=s.replace(a,()=>b);
  assert.notEqual(value,s,'Update the section integration for '+String(a));
  return value;
};
function makeWorker() {
  let s=get('worker.js');
  s=patch(s,'manifest,buffer,cache','manifest,cache');
  s=patch(s,'buffer.subarray(v[2],v[3])','loaded.get(id)');
  s=patch(s,'const loads=Array.from(used);','const loads=Array.from(used);await preload(loads);');
  s=patch(s,'manifest=data.meta;buffer=data.bytes;','manifest=data.meta;');
  s=patch(s,/ {12}if\(buffer\.length[^\n]+/,'');
  const geometry=get('section.js').replace(/if\(typeof module[^\n]+/,'');
  return [geometry,raw(file('intervals.js')),s].join('\n');
}
function makeClient(images,kernel,meta) {
  let s=get('station.js');
  s=patch(s,"const meta=JSON.parse(take('section-meta')),parts=meta.parts;","const meta=dataset,parts=meta.parts;");
  s=patch(s,/const images=\{lee:[^\n]+/,'const images='+JSON.stringify(images)+';');
  s=patch(s,/    const mp=new Blob\([\s\S]+?URL\.revokeObjectURL\(url\);/,
    '    worker=new Worker('+JSON.stringify('../'+kernel)+');');
  s=patch(s,/    const b=take\('section-data'\);[\s\S]+?\[bytes\.buffer\]\);/,
    '    running=true;worker.postMessage({height,number:version,init:true,meta,lite:mobile()});');
  s=patch(s,/function fail\(text\)\{[\s\S]+?\n\}/,'function fail(){showFailure()}');
  return [
    "function showFailure(){",
    " const box=document.getElementById('loading');box.hidden=false;box.querySelector('span').hidden=true;",
    " box.querySelector('b').textContent='本次横剖数据未能载入。请检查连接，或在新版浏览器中重试。';",
    " document.getElementById('try-section').hidden=false;",
    "}",
    "document.getElementById('try-section').onclick=()=>location.reload();",
    'async function begin(){',
    ' const res=await fetch('+JSON.stringify('../'+meta)+');',
    " if(!res.ok)throw Error('No manifest');",
    " const dataset=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json();",
    s,
    '}',
    'begin().catch(showFailure);'
  ].join('\n');
}
const js=async (name,source,define={})=>{
  const built=await compiler.transform(source,{charset:'utf8',target:'es2022',format:'iife',minify:true,define});
  return output(name,built.code,'js');
};
export async function sections(items){
  const page=raw(join(source,'Starship_Sections.html'));
  const extract=id=>{
    const mark='id="'+id+'">',at=page.indexOf(mark),end=page.indexOf('</script>',at);assert(at>0&&end>at);
    return page.slice(at+mark.length,end);
  };
  const table=extract('section-meta'),data=Buffer.from(extract('section-data'),'base64');
  const index=JSON.parse(table);
  assert(!/(?:file:\/\/|:\\[\\/]|[\\/]Users[\\/]|archive-proof)/i.test(table));
  assert.equal(index.tiles.filter(Boolean).length,18350);assert.equal(index.parts.length,651);
  assert.equal(index.blocks.length,219);assert.equal(index.parts.reduce((s,p)=>s+p.tri,0),10642549);
  let offset=0;
  for(const [n,k,start,end] of index.blocks){
    assert.equal(offset,start);assert(end<=data.length);
    const bytes=gunzipSync(data.subarray(start,end));
    assert.equal(bytes.length,n*12+k*(n>65534?4:2));
    offset=end;
  }
  assert.equal(offset,data.length);
  const geometry=await output('triangles',data,'bin'),meta=await output('planes',gzipSync(table,{level:8}),'bin');
  const images=Object.fromEntries(['lee','wind','section'].map((key,i)=>[key,'../'+items.find(o=>o.id==='O0'+(1+i)).large]));
  const kernel=await js('axial',makeWorker(),{__MODEL__:JSON.stringify('../'+geometry)});
  const client=await js('slices',makeClient(images,kernel,meta));
  const style=await compiler.transform(get('station.css')+'\n'+raw(file('sections.css')),{loader:'css',target:'es2021',minify:true});
  const css=await output('slices',style.code,'css');
  const back='<a href="../#inside" aria-label="返回星舰纵剖" title="返回星舰纵剖"><svg class="leave" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12H3m7-7-7 7 7 7"/></svg><h1>星舰横剖</h1></a>';
  const html=get('index.html')
    .replace('<style><!--CSS--></style>','<link rel="stylesheet" href="../'+css+'"><meta name="robots" content="noindex"><link rel="icon" href="data:," type="image/svg+xml">')
    .replace(/<svg viewBox="0 0 40 40" class="mark".+?<\/svg><h1>星舰横剖<\/h1>/,back)
    .replace('<b>读取横剖数据</b>','<b>正在计算截面</b><button type="button" id="try-section" hidden>重新加载</button>')
    .replace(/<script type="application\/json"[\s\S]+?<script><!--APP--><\/script>/,'<script type="module" src="../'+client+'"></script>');
  assert(html.includes(back)&&html.includes(client)&&html.includes(css)&&html.includes('try-section')&&!html.includes('<!--META-->'));
  console.log('Section',data.length,'bytes',index.blocks.length,'ranges');
  const url=await output('slices',html,'html');
  return {url,geometry,meta};
}
