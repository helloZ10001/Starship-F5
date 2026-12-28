/* Build the self-contained viewer, no runtime file requests or CDNs.
 * npm ci && node pack.cjs
 * Inputs: two animated GLBs, three full-resolution stages, rendered thumbnails.
 */
'use strict';
const fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const dir = __dirname, read = p => fs.readFileSync(path.resolve(dir,p),'utf8');
const out = path.resolve(dir,'../..');
const extraPaths = (process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean);
const moduleOf = n => require.resolve(n,{paths:[dir,...extraPaths]});
const esbuild = require(moduleOf('esbuild'));
const license = fs.readFileSync(path.resolve(path.dirname(moduleOf('three')),'../LICENSE'),'utf8');
const readAsset=require('./asset.cjs');
function pack(file){
    const {g,buffers:read}=readAsset(file);
    // A single draw group per source mesh. Preserve linked instances and hinges.
    // Different materials meeting at a shared position need separate render vertices.
    const buffers=[];let size=0;
    function put(a) {
        const offset=size;
        const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength);
        buffers.push(b);size+=b.byteLength;
        if(size%4){buffers.push(Buffer.alloc(4-size%4));size+=4-size%4}
        return offset;
    }
    const meshes=g.meshes.map(m=>{
        const {n,k,columns,tiles}=read(m);
        return [n,k,...columns.map(put),tiles?put(tiles):null];
    });
    const header=Buffer.from(JSON.stringify({nodes:g.nodes,meshes,root:g.scenes[g.scene??0].nodes}));
    const off=Math.ceil((4+header.length)/4)*4;
    const label=Buffer.alloc(off,32);label.writeUInt32LE(off);header.copy(label,4);
    const zipped=zlib.gzipSync(Buffer.concat([label,...buffers]),{level:8});
    console.log(file,'buffer',size,'compressed',zipped.length);
    return zipped.toString('base64');
}
const engine=esbuild.buildSync({
    entryPoints:[path.resolve(dir,'viewer.js')],nodePaths:extraPaths,platform:'browser',format:'iife',bundle:true,minify:true,write:false,legalComments:'none',target:['es2022']
}).outputFiles[0].text;
const config=JSON.parse(fs.readFileSync(path.join(out,'ModelStats.json'),'utf8'));
const gallery=JSON.parse(read('gallery.json'));
const pictures=process.argv[2]||path.resolve(dir,'thumbs');
const views=gallery.map(([name,title])=>{
    const f=path.join(pictures,name+'.jpg');
    if (!fs.existsSync(f))throw Error('Missing gallery preview: '+f+' • Run thumbs.ps1 first.');
    const img=fs.readFileSync(f);
    if(img.length<4||img.readUInt16BE(0)!==0xffd8||img.readUInt16BE(img.length-2)!==0xffd9)throw Error('Invalid JPEG: '+f);
    return [name,title,'data:image/jpeg;base64,'+img.toString('base64')];
});
if(!views.length||views.some(([id],i)=>Number.parseInt(id,10)!==i+1))throw Error('Bad gallery numbering');
async function build(){
const {describe}=await import('./parts.js');
const vault=require('./vault.cjs')(require(moduleOf('three')),describe,config);
const page=read('index.html').replace('/* --style-- */',()=>read('viewer.css'))
    .replace('<!-- --license-- -->',()=>'<!-- Three.js\n'+license+'\n-->')
    .replace('@@MANIFEST@@',()=>vault.manifest)
    .replace('@@STATS@@',()=>JSON.stringify(config))
    .replace('@@VIEWS@@',()=>JSON.stringify(views))
    .replace('@@VEHICLE@@',()=>pack('Starship_F5'))
    .replace('@@SAMPLE@@',()=>pack('TPS_detail'))
    .replace('/* --app-- */',()=>engine.replace(/<\/script/gi,'<\\/script'));
let file=process.argv[3]||path.join(out,'Starship_3D.html');
const [front,tail]=page.split('<!-- --vault-- -->');
if(!front||!tail)throw Error('Missing HD catalogue anchor');
fs.writeFileSync(file,front,'utf8');
fs.appendFileSync(file,vault.markup,'ascii');
fs.appendFileSync(file,tail,'utf8');
fs.writeFileSync(path.resolve(path.dirname(file),'Parts_index.csv'),vault.csv,'utf8');
console.log(file, Math.round(fs.statSync(file).size/1024),'KiB',views.length+' pictures');
}
build().catch(e=>{console.error(e);process.exitCode=1;});
