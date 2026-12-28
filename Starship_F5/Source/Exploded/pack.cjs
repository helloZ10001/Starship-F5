/* Build an offline inspection tool from the existing full-resolution catalogue.
 * Requires Source/Viewer's npm dependencies. See 重新生成.md in Source.
 * node pack.cjs [directory with Studies.json] [output.html]
 */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const diagram=require('./schematics.cjs');
const here=__dirname,out=path.resolve(here,'../..'),viewer=path.join(here,'../Viewer');
const dest=path.resolve(process.argv[2]||path.join(out,'Exploded'));
const output=path.resolve(process.argv[3]||path.join(dest,'Parts_3D.html'));
const read=n=>fs.readFileSync(path.resolve(here,n),'utf8');
const roots=[path.join(viewer,'node_modules'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)];
function dependency(pkg){
    const dir=roots.map(r=>path.join(r,pkg)).find(x=>fs.existsSync(path.join(x,'package.json')));
    if(!dir)throw Error('Run npm ci in Source/Viewer or supply NODE_PATH.');
    return dir;
}
function compile(){
    const three=dependency('three'),esbuild=require(dependency('esbuild'));
    const src=esbuild.buildSync({
        entryPoints:[path.join(here,'viewer.js')],write:false,bundle:true,format:'iife',
        alias:{three:path.join(three,'build/three.module.js')},minify:true,
        charset:'utf8',logLevel:'warning',target:'es2021',legalComments:'none'
    }).outputFiles[0].text;
    const license=fs.readFileSync(path.join(three,'LICENSE'),'utf8');
    return [src.replace(/<\/script/gi,'<\\/script'),license];
}
const asText=obj=>JSON.stringify(obj).replace(/</g,'\\u003c');
function catalog(){
    const meta=JSON.parse(fs.readFileSync(path.join(dest,'Studies.json'),'utf8'));
    const source=fs.readFileSync(path.join(out,'Starship_3D.html'));
    function textOf(id,from){
        const needle=' id="'+id+'">',at=source.indexOf(needle,from);
        assert.ok(at>=0,'Absent '+id);
        const start=at+needle.length,end=source.indexOf('</script>',start);
        assert.ok(end>start,'Incomplete '+id);
        return [source.toString('utf8',start,end),end];
    }
    const original=JSON.parse(textOf('manifest',0)[0]);
    const byId=new Map(),inUse=new Set(),selected=new Map(),families=new Set();
    let total=0;
    for(const d of meta.studies){
        const seen=new Set();let tri=0;
        assert.equal(d.framing.length,150);
        for(const g of d.groups){
            const ids=g.carriers.flatMap(c=>c.ids);
            assert.deepEqual([...ids].sort((a,b)=>a-b),[...g.ids].sort((a,b)=>a-b));
            for(const id of ids){
                const p=original.parts[id-1];
                assert.equal(p.id,'P'+String(id).padStart(3,'0'));
                assert.equal(p.tri*3,original.blocks[p.block][1]);
                assert.ok(!seen.has(id));
                seen.add(id);tri+=p.tri;
                if(!byId.has(id)){
                    const {name,stage,id:pid,group,parent,title,tri,block,mat,bounds,tag}=p;
                    byId.set(id,{name,stage,id:pid,group,parent,title,tri,block,mat,bounds,tag,num:id});
                    inUse.add(block);families.add(group);
                }
            }
        }
        assert.equal(seen.size,d.objects);assert.equal(tri,d.triangles);
        total+=d.objects;
    }
    assert.equal(byId.size,meta.distinct_objects);assert.equal(total,524);
    const tags=[],blocks={};let pos=0;
    for(const id of [...inUse].sort((a,b)=>a-b)){
        const [b64,end]=textOf('detail-'+id,pos);pos=end;
        tags.push('<script type="application/octet-stream" id="detail-'+id+'">'+b64+'</script>');
        blocks[id]=original.blocks[id];
        selected.set(id,diagram.decode(Buffer.from(b64,'base64'),...blocks[id]));
    }
    const T=require(dependency('three'));
    diagram.annotate(T,meta.studies,byId,selected);
    const groups=original.groups.filter(g=>families.has(g.group));
    const manifest=asText({blocks,groups,parts:[...byId.values()].sort((a,b)=>a.num-b.num)});
    console.log(byId.size,'identifiers',total,'instances,',inUse.size,'reusable blocks');
    return {meta:asText(meta),manifest,markup:tags.join('\n')};
}
function build(){
    const [src,license]=compile(),data=catalog();
    const shell=read('index.html').replace('/* --style-- */',()=>read('studies.css'))
        .replace('<!-- --license-- -->',()=>'<!-- Three.js\n'+license+'\n-->')
        .replace('@@MANIFEST@@',()=>data.manifest).replace('@@STUDIES@@',()=>data.meta)
        .replace('/* --app-- */',()=>src);
    const [a,b]=shell.split('<!-- --vault-- -->');
    assert.ok(a&&b&&!a.includes('@@')&&!b.includes('@@STUDIES@@'));
    fs.writeFileSync(output,a,'utf8');fs.appendFileSync(output,data.markup,'ascii');
    fs.appendFileSync(output,b,'utf8');
    console.log(output,Math.round(fs.statSync(output).size/1024),'KiB');
}
if(require.main===module)build();
module.exports={catalog,dependency};
