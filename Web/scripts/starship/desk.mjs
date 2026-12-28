// Adapt the local assembly viewer to public display. Source documents and
// embedded printer downloads stay in the owner’s offline edition.
import {source,file,raw,output,dep,deps} from './env.mjs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {deskData} from './display.mjs';
const esbuild=dep('esbuild');
const base=join(source,'Source/Desktop');
const get=name=>raw(join(base,name));
function client(){
  const code=get('manual.js')
    .replace(/const payload=JSON[\s\S]+?const list=Object.values\(parts\);/,
      'const {parts,positions,photos,small}=__GUIDE__;const list=Object.values(parts);')
    .replace(/const stack=.+\nconst boardNames=.+/,"const stack='stack',boardNames=['bed0','bed1','bed2','bed3'];")
    .replace('({color:\'#\'+h,metalness:',"({flatShading:true,color:'#'+h,metalness:")
    .replace(/function decode\(s\)[\s\S]+?function stage\(\)\{/,
      ()=>raw(file('read-desk.js'))+'\nconst next=()=>new Promise(resolve=>requestAnimationFrame(resolve));\nfunction stage(){')
    .replace(/function plateButton\(i\)[\s\S]+?function selection\(\)\{/,'function selection(){')
    .replace(/,button\('保存 STL'.+?'btn dm'\)/,'')
    .replace("box.append(plateButton(bed))","box.append(button('查看整箭',()=>switchTo(0)))")
    .replace('box.append(plateButton(3),button','box.append(button')
    .replace("powerPreference:'low-power'","powerPreference:'default'")
    .replace("img.src=photos[img.dataset.photo]","img.src=small[img.dataset.photo]")
    .replace(/async function boot\(\)\{[\s\S]*?switchTo\(0\);/,()=>[
      "async function boot(){",
      "  $('again').onclick=()=>location.reload();",
      "  const gl=window.WebGL2RenderingContext&&window.DecompressionStream&&document.createElement('canvas').getContext('webgl2');",
      "  if(!gl)throw Error('Unsupported');",
      "  gl.getExtension('WEBGL_lose_context')?.loseContext();",
      "  await readDisplay();",
      "  stage();hooks();resize();orient();",
      "  $('stage').setAttribute('aria-live','polite');"
    ].join('\n'))
    .replace('   console.error(e);',"   $('again').hidden=false;document.documentElement.dataset.model='failed';")
    .replace('当前设备无法加载三维图形。请用支持 WebGL 2 的新版浏览器打开，或点击右上角「装配说明」。',
      '未能装入三维模型。可以点上方「看成品」或「装配说明」，也可在支持 WebGL 2 的新版浏览器重试。');
  assert(code.includes('await readDisplay()')&&code.includes('flatShading:true'));
  assert(!/STL|3mf|plateButton|part\.raw|part\.data|save\(/i.test(code));
  return code;
}
export async function desk(three,items){
  const {parts,positions,bytes}=await deskData();
  const packet=await output('kit-view',bytes,'bin');
  const photos={},small={};
  const names=['Exploded','Assembled','Reverse','Bases','Joint','Hinges','Nose','Stand','Fit'];
  names.forEach((key,i)=>{
    const item=items.find(p=>p.id==='P0'+(i+1));
    photos[key]='../'+item.large;small[key]='../'+item.mini;
  });
  const js=await esbuild.build({
    stdin:{resolveDir:base,sourcefile:'display.js',loader:'js',contents:client()},
    bundle:true,minify:true,write:false,platform:'browser',format:'esm',charset:'utf8',legalComments:'none',target:'es2022',nodePaths:deps,
    alias:{'three/addons':join(three,'examples/jsm'),three:join(three,'build/three.module.js')},
    define:{__FILE__:JSON.stringify('../'+packet),__GUIDE__:JSON.stringify({parts,positions,photos,small})}
  });
  const script=await output('desk',js.outputFiles[0].contents,'js');
  const template=get('manual.html');
  const layout=template.match(/<style>([\s\S]+?)<\/style>/)[1];
  const min=await esbuild.transform(layout+'\n'+raw(file('desk.css')),{loader:'css',minify:true,target:'es2021'});
  const css=await output('desk',min.code,'css');
  const home='<a id="go-back" href="../#parts" aria-label="回到星舰展览" title="回到星舰展览"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12H3m7-7-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg></a>';
  const page=template
    .replace(/<meta http-equiv="Content-Security-Policy"[^>]+>/,'<link rel="icon" href="data:," type="image/svg+xml"><meta name="robots" content="noindex">')
    .replace(/<style>[\s\S]+?<\/style>/,'<link rel="stylesheet" href="../'+css+'">')
    .replace('<div id="brand">','<div id="brand">'+home)
    .replace('星舰装配手册</h1>','桌面星舰</h1>')
    .replace('FLIGHT 05　/　S30 + B12','FLIGHT 05　/　1:200')
    .replace('每个 STL 和每组打印排板都可在本手册中单独保存。模型使用毫米，STL 导入时选毫米、缩放 100%。','装配尺寸以毫米标注，标示色显示插接位置。')
    .replace('每组排板中的零件可在右侧单独保存。','')
    .replace('按 STL 的放置姿态','按零件的摆放姿态')
    .replace('正在读取套件网格…','正在装入 '+(bytes.length/1e6).toFixed(2)+' MB 的装配模型…')
    .replace('</progress>','</progress><button id="again" class="btn" hidden>重试三维</button>')
    .replace(/<!-- Three\.js[\s\S]+?%%APP%%<\/script>/,'<script type="module" src="../'+script+'"></script>');
  assert(!/%%|STL|3mf|Content-Security-Policy/i.test(page));
  assert(page.includes('again')&&page.includes(home)&&page.includes(css)&&page.includes(script));
  const url=await output('desk',page,'html');
  console.log('Display: 14 parts and fit samples',bytes.length,'bytes');
  return {url,size:bytes.length,packet};
}
