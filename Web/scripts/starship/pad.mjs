// Two independent display meshes. The first frame link chooses a single
// download. The alternate assembly is fetched only when the viewer switches.
import {source,file,raw,output,dep,deps,cached,inputKey} from './env.mjs';
import {pack} from './pack.mjs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const esbuild=dep('esbuild');
const base=join(source,'Source/Starbase');
const get=name=>raw(join(base,name));
const patch=(s,t,v)=>{
  assert.equal(s.split(t).length,2,'Update the Starbase integration for '+t);
  return s.replace(t,()=>v);
};
function client(s){
  s=patch(s,"import {model,paint,lights}","import {model} from 'tower-load';\nimport {paint,lights}");
  s=patch(s,"$('photo').src='data:image/jpeg;base64,'+bits;","$('photo').src=bits;");
  s=patch(s,"forEach(([name,bits],i)=>","forEach(([name,,mini],i)=>");
  s=patch(s,"image.src='data:image/jpeg;base64,'+bits;","image.src=mini;image.loading='lazy';");
  s=patch(s,"ready=false;console.error(e);","ready=false;");
  s=patch(s,"    photosInit();",[
    '    photosInit();',
    "    $('resume').onclick=()=>location.reload();",
    "    if(!window.WebGL2RenderingContext||!window.DecompressionStream)return failure();",
    "    const gl=document.createElement('canvas').getContext('webgl2');",
    "    if(!gl)return failure();",
    "    gl.getExtension('WEBGL_lose_context')?.loseContext();"
  ].join('\n'));
  s=patch(s,"$('fallback').hidden=false;","$('fallback').hidden=false;$('resume').hidden=false;");
  s=patch(s,"    if(i===mode&&active&&!force)return;","    if(!force&&!ready)return;\n    if(i===mode&&active&&!force)return;");
  return s;
}
async function geometry(name){
  const key=await Promise.all([join(source,'Starbase',name+'.glb'),file('pack.mjs'),file('records.mjs'),
    join(source,'Source/Starbase/assets.cjs'),join(source,'Source/Viewer/asset.cjs')].map(inputKey));
  const data=await cached(['pad',name,key],async()=>pack(source,name));
  return {url:'../'+await output(name,data,'bin'),size:data.length};
}
export async function pad(three,items){
  const index=items.filter(i=>i.group==='pad').map(p=>[p.title,'../'+p.large,'../'+p.mini]);
  assert.equal(index.length,24);
  const launch=await geometry('Launch'),rec=await geometry('Recovery');
  const program=await esbuild.build({entryPoints:[join(base,'site.js')],bundle:true,minify:true,format:'esm',write:false,
    platform:'browser',nodePaths:deps,legalComments:'none',charset:'utf8',target:'es2022',
    define:{__PAD__:JSON.stringify({launch,return:rec})},
    alias:{'three/addons':join(three,'examples/jsm'),three:join(three,'build/three.module.js'),
      'tower-load':file('pad-client.mjs'),'studio-lights':join(source,'Source/Viewer/model.js')},
    plugins:[{name:'site-display',setup(builder){
      builder.onLoad({filter:/[\\/]Starbase[\\/]site\.js$/},args=>({contents:client(raw(args.path)),loader:'js'}));
    }}]});
  const js=await output('starbase',program.outputFiles[0].contents,'js');
  const style=await esbuild.transform(get('site.css')+'\n'+raw(file('pad.css')),{loader:'css',target:'es2021',minify:true});
  const css=await output('starbase',style.code,'css');
  const back='<a class="to-film" href="../#film" aria-label="回到星舰放映室" title="回到星舰放映室"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12H3m7-7-7 7 7 7"/></svg><span>放映室</span></a>';
  const title='aria-label="Starbase，第五次飞行">';
  const page=get('site.html')
    .replace('<style>/*CSS*/</style>','<link rel="stylesheet" href="../'+css+'"><meta name="robots" content="noindex"><link rel="icon" href="data:," type="image/svg+xml">')
    .replace(title,title+back)
    .replace('<button id="fallback" hidden>浏览图集</button>',
      '<div class="retry-row"><button id="fallback" hidden>浏览图集</button><button id="resume" hidden>重试三维</button></div>'+back)
    .replace(/<script type="application\/octet-stream".*?<\/script>/g,'')
    .replace('@@GALLERY@@',()=>JSON.stringify(index).replace(/</g,'\\u003c'))
    .replace('<script>/*APP*/</script>','<script type="module" src="../'+js+'"></script>')
    .replace(/<!--\s*@@LICENSE@@\s*-->/,'');
  assert(!page.includes('@@')&&page.includes('id="resume"')&&page.includes(css)&&page.includes(js));
  console.log('Tower',launch.size,rec.size,'bytes');
  const url=await output('starbase',page,'html');
  return {url,stack:launch.size,catch:rec.size};
}
