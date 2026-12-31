import {desk} from './desk.mjs';
import {sections} from './sections.mjs';
import {pad} from './pad.mjs';
import {bench} from './bench.mjs';
import {init,site,scratch,source,output,release,dep,raw,file,here,deps,written} from './env.mjs';
import {archive,mesh} from './archive.mjs';
import {films,sha} from './films.mjs';
import {writeFile,stat} from 'node:fs/promises';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const esbuild=dep('esbuild');
await init();
const {items,covers}=await archive();
const model=await mesh();
const movies=await films();
const three=process.env.STARSHIP_THREE||join(root,'node_modules/three');
assert.equal(JSON.parse(raw(join(three,'package.json'))).version,'0.180.0');
const bundle=async (name,opt)=>{
  const entry=file(name+'.mjs');
  const build=await esbuild.build({entryPoints:[entry],format:'esm',bundle:true,minify:true,
    legalComments:'none',platform:'browser',target:'es2021',write:false,nodePaths:deps,
    alias:{'three':join(three,'build/three.module.js'),'studio-lights':join(source,'Source/Viewer/model.js')},...opt});
  return output(name,build.outputFiles[0].contents,'js');
};
const viewer=await bundle('viewer');
const workshop=await bench(three,items);
const starbase=await pad(three,items);
const transverse=await sections(items);
const kit=await desk(three,items);
const manifest={kit,sections:transverse,starbase,workshop,items,covers,model,viewer,films:movies};
const entry=await bundle('main',{define:{__EXHIBIT__:JSON.stringify(manifest)}});
const data=await esbuild.transform(raw(file('style.css')),{loader:'css',target:'es2021',minify:true});
const style=await output('starship',data.code,'css');
const notice=await output('three',raw(join(source,'Source/Viewer/THREE-LICENSE.txt')),'txt');
const share=await output('share',await dep('sharp')(join(site,covers.H01[1680])).resize(1200,630).jpeg({quality:88}).toBuffer(),'jpg');
const set=o=>Object.entries(o).map(([w,path])=>path+' '+w+'w').join(', ');
const cards=items.filter(p=>p.group==='parts').map(({id,mini,title})=>{
  const name=title.replace(/拆解$/,'').replace('栅格舵与驱动平台','栅格舵').replace('左前','前').replace('左后','后');
  return '<a href="'+workshop+'#'+id+'" aria-label="拆解 '+name+'"><figure><img decoding="async" alt="" width="400" height="300" data-preview="'+mini+'"></figure>'+
    '<b><i>'+id+'</i>'+name+'<svg><use href="#next"/></svg></b></a>'
}).join('\n');
const params={desk:kit.url,tower:starbase.url,benches:cards,sky:covers.H01[1680],skyset:set(covers.H01),skysizes:'(max-width:580px) 125vw, (max-width:760px) 112vw, (max-width:1860px) 84vw, 1560px',
  share,entry,style,size:(model.size/1e6).toFixed(2),model:covers['01'][1920],wholemini:items.find(i=>i.id==='O01').mini,cutmini:items.find(i=>i.id==='O03').mini,whole:items.find(i=>i.id==='O01').large,
  cut:items.find(i=>i.id==='O03').large,poster:covers.H12[960],posterset:set(covers.H12),notice,direct:movies[0].tracks[0].src};
const html=raw(file('index.html')).replace(/@@([a-z]+)@@/g,(m,k)=>{
  if(!params[k])throw Error(k);return params[k]
});
const ids=Array.from(html.matchAll(/\sid="([^"]+)"/g),m=>m[1]);assert.equal(new Set(ids).size,ids.length);
assert(!html.includes('@@'));
assert(!html.includes('file:///'));
await writeFile(join(site,'index.html'),html+'\n');written.add('index.html');
const list=[...written].sort();
const stats={};
let total=0;
for(const p of list){
  const local=join(site,p);
  const digest=await sha(local),size=(await stat(local)).size;
  if(p!=='index.html')assert(p.includes('.'+digest.slice(0,14)+'.'));
  stats[p]={size,sha256:digest};
  total+=size;
}
const report={release,files:stats,home:{...covers.H01},manifest};
await writeFile(join(scratch,release?'release.json':'preview.json'),JSON.stringify(report,null,2));
console.log(release?'Verified release':'Local preview',items.length,'plates',model.size,'model bytes',list.length,'files',total,'bytes',site);
