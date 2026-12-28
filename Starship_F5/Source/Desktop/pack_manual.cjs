/* Offline desktop assembly manual. Dependencies are locked in ../Viewer. */
'use strict';
const path=require('node:path'),fs=require('node:fs'),zlib=require('node:zlib'),cp=require('node:child_process');
const base=__dirname,root=path.resolve(base,'../../Desktop_1-200');
const modules=[path.resolve(base,'../Viewer/node_modules'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)];
const esbuild=require(require.resolve('esbuild',{paths:modules}));
const license=fs.readFileSync(path.resolve(path.dirname(require.resolve('three',{paths:modules})),'../LICENSE'),'utf8');
const read=p=>fs.readFileSync(path.resolve(root,p));
const js=esbuild.buildSync({bundle:true,write:false,nodePaths:modules,format:'iife',target:'es2021',minify:true,
     legalComments:'none',entryPoints:[path.join(base,'manual.js')]}).outputFiles[0].text;
const html=fs.readFileSync(path.join(base,'manual.html'),'utf8');
const xml=JSON.parse(read('Layout.json').toString('utf8'));
const rows=read('Parts.csv').toString('utf8').replace(/^\uFEFF/,'').trim().split(/\r?\n/).slice(1).map(row=>row.split(','));
const result=cp.spawnSync(process.env.PYTHON||'python',['-B',path.join(base,'paint.py'),root],{encoding:'buffer',maxBuffer:8388608});
if(result.status!==0)throw result.error||new Error(result.stderr.toString());
const colors=result.stdout;
let offset=0;const parts={};const boards={};
for(const [i,row] of rows.entries()){
    const [name,cn,count,x,y,z,v,n,holes,bed]=row;
    const file=xml.parts[name];
    const raw=read(file),num=raw.readUInt32LE(80);
    if(num!==Number(n)||raw.length!==84+num*50)throw Error(file);
    const stream=Buffer.concat([raw,colors.subarray(offset,offset+num)]);
    offset+=num;
    parts[name]={id:i+1,key:name,title:cn,count:+count,size:[+x,+y,+z],volume:+v,n:+n,bed,
        data:zlib.gzipSync(stream,{level:6}).toString('base64')};
}
if(offset!==colors.length)throw Error('Paint length mismatch');
for(const file of Object.keys(xml.positions)){
    if(file.startsWith('Plates/')||file.startsWith('Test_fit/'))boards[file]=read(file).toString('base64');
}
const photos={};
if(process.env.KIT_THUMBS){
   for(const file of ['Exploded','Fit','Bases','Stand','Nose','Assembled','Reverse','Joint','Hinges']){
       const p=path.join(process.env.KIT_THUMBS,file+'.jpg');
       if(fs.existsSync(p))photos[file]='data:image/jpeg;base64,'+fs.readFileSync(p).toString('base64');
   }
}
const model={parts,boards,positions:xml.positions,photos};
const doc=html.replace('%%LICENSE%%',()=>license.replaceAll('--','- -'))
   .replace('%%MODEL%%',()=>JSON.stringify(model))
   .replace('%%APP%%',()=>js.replace(/<\/script/gi,'<\\/script'));
const output=path.resolve(process.env.KIT_OUT||path.join(root,'Assembly_3D.html'));
fs.writeFileSync(output,doc);
console.log(path.basename(output),Object.keys(parts).length,'STL  / ',Object.keys(boards).length,'3MF  / ',offset,'faces  / ',Object.keys(photos).length,'photos  / ',fs.statSync(output).size,'bytes');
