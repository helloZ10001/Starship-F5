// Publish a static, independent detail view. Each group of reusable geometry
// is fetched once, only when inspected. The offline HTML itself stays local.
import {source,file,raw,output,dep,deps} from './env.mjs';
import {join} from 'node:path';
import {gzipSync,gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';

const esbuild=dep('esbuild');
const base=join(source,'Source/Exploded');
const get=name=>raw(join(base,name));

async function fragments(items){
  const html=raw(join(source,'Exploded/Parts_3D.html'));
  const read=id=>{
    const marker=' id="'+id+'" type="application/json">';
    const a=html.indexOf(marker),b=html.indexOf('</script>',a);
    assert(a!==-1&&b>a,id);
    return JSON.parse(html.slice(a+marker.length,b));
  };
  const manifest=read('manifest'),studies=read('studies');
  const {parts,blocks}=manifest;
  const tab=new Map(parts.map(p=>[p.num,p])),use=new Map();
  const slides=[];
  assert.equal(tab.size,502);
  assert.equal(studies.studies.length,8);
  for(const d of studies.studies){
    const {code,title}=d;
    const img=items.find(i=>i.id===code);
    assert(img,code);
    slides.push({code,title,path:'../'+img.large});
    const ids=d.groups.flatMap(s=>s.ids);
    assert.equal(new Set(ids).size,d.objects);
    let count=0;
    for(const id of ids){
      const part=tab.get(id);
      assert(part&&part.tri*3===blocks[part.block][1]);
      count+=part.tri;
      if(!use.has(part.block))use.set(part.block,new Set());
      use.get(part.block).add(d.n);
    }
    assert.equal(count,d.triangles);
    // Keep just the tiny navigation preview embedded in this metadata.
    assert.match(d.thumb,/^data:image\/png;base64,/);
  }
  assert.equal(use.size,88);
  const files=new Map(),pages={},sizes={};
  for(const m of html.matchAll(/ id="detail-(\d+)">([a-zA-Z0-9+/=]+)<\/script>/g)){
    const id=Number(m[1]),chunk=[...use.get(id)].sort().join('');
    const bytes=Buffer.from(m[2],'base64');
    const [n,k]=blocks[id];
    assert.equal(gunzipSync(bytes).length,n*24+k*(n>65534?4:2));
    if(!files.has(chunk))files.set(chunk,[]);
    files.get(chunk).push({id,bytes});
  }
  assert.equal(files.size,9);
  let total=0;
  for(const [group,entries] of files){
    const bytes=Buffer.concat(entries.map(p=>p.bytes));
    const uri='../'+await output('parts-'+group,bytes,'bin');
    sizes[uri]=bytes.length;
    let pos=0;
    for(const entry of entries){
      assert(!pages[entry.id]);
      pages[entry.id]=[uri,pos,entry.bytes.length];
      pos+=entry.bytes.length;
    }
    total+=pos;
  }
  assert.equal(Object.keys(pages).length,use.size);
  const table=JSON.stringify({studies,manifest,pages,sizes});
  assert(!/file:\/\/|[a-z]:[\\/]Users[\\/]|\.cache\/|archive-proof/i.test(table));
  const index=gzipSync(table,{level:9});
  const listing='../'+await output('inventory',index,'bin');
  console.log('Detail',use.size,'unique blocks',files.size,'request groups',total,'bytes, table',index.length);
  return {slides,listing,bytes:index.length};
}

// Use the same camera, object transforms, selection and timeline as the
// offline viewer. Fail the build if its integration points have changed.
function patch(code,old,replace){
  assert.equal(code.split(old).length,2,'Review changed viewer code '+old);
  return code.replace(old,()=>replace);
}
const online={
  name:'study-transport',
  setup(build){
    build.onLoad({filter:/[\\/]Viewer[\\/]library\.js$/},args=>({
      contents:"import {blockBuffer} from 'web-transport';\n"+
        patch(raw(args.path),"await unzip('detail-'+block)",'await blockBuffer(block)'),
      loader:'js'
    }));
    build.onLoad({filter:/[\\/]Exploded[\\/]viewer\.js$/},args=>{
      let program=raw(args.path);
      program=patch(program,"if(error)console.error(error);","showStatic(state.current?.code);");
      program=patch(program,"$('app').dataset.objects=String(state.current.objects);",
        "$('app').dataset.objects=String(state.current.objects);\n    address(state.current.n,s?.m?.p?.id,!!state.solo,state.frame);");
      program=patch(program,"if(e.isComposing||","if($('app').hidden||e.isComposing||");
      return {contents:"import {showStatic,address} from 'web-transport';\n"+program,loader:'js'};
    });
  }
};

export async function bench(three,items){
  const details=await fragments(items);
  const build=await esbuild.build({entryPoints:[file('parts-client.mjs')],bundle:true,minify:true,
    charset:'utf8',format:'esm',legalComments:'none',platform:'browser',target:'es2021',write:false,nodePaths:deps,
    alias:{three:join(three,'build/three.module.js'),'study-view':join(base,'viewer.js'),'web-transport':file('parts-client.mjs')},
    plugins:[online],define:{__DATA__:JSON.stringify(details)}});
  assert.equal(build.outputFiles.length,1);
  const script=await output('workshop',build.outputFiles[0].contents,'js');
  const styles=await esbuild.transform(get('studies.css')+'\n'+raw(file('parts.css')),{loader:'css',target:'es2021',minify:true});
  const css=await output('workshop',styles.code,'css');
  const title='星舰部件拆解';
  const back='<a class="exit-bench" href="../#parts" aria-label="返回星舰展览" title="返回星舰展览"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12H3m7-7-7 7 7 7"/></svg><span>星舰展览</span></a>';
  const fallback='<section id="stills" hidden><header>'+back+'<button id="repeat">重试三维</button></header>'+
    '<div><p>暂时无法加载三维模型，已切换到拆解图。</p><h2 id="alt-title"></h2></div>'+
    '<a id="full-image" aria-label="单独打开大图"><img id="alt-image" alt=""></a><nav id="sheet-list" aria-label="选择拆解图"></nav></section>';
  let shell=get('index.html').replace(/<meta http-equiv="Content-Security-Policy".*?>/,
    '<meta name="robots" content="noindex"><link rel="icon" href="data:," type="image/svg+xml">')
    .replace('<style>/* --style-- */</style>','<link rel="stylesheet" href="../'+css+'">')
    .replace('<!-- --license-- -->','')
    .replace('<header class="top">','<header class="top">'+back)
    .replace(/<noscript>.*?<\/noscript>/,fallback+'<noscript><a href="../#parts">返回星舰展览</a>　请开启 JavaScript 查看拆解模型。</noscript>')
    .replace('@@MANIFEST@@','').replace('@@STUDIES@@','')
    .replace('<!-- --vault-- -->','').replace('<script>/* --app-- */</script>','<script type="module" src="../'+script+'"></script>');
  assert(shell.includes(title)&&shell.includes('id="stills"')&&!shell.includes('@@')&&!shell.includes('unsafe-inline'));
  return output('workshop',shell,'html');
}
