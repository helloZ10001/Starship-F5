/** Bundle the embedded portable models, animation samples and gallery. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {pack,root,sets}=require('./assets.cjs');
const choices=[path.resolve(__dirname,'../Viewer/node_modules'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)];
const where=n=>require.resolve(n,{paths:choices});
const es=require(where('esbuild'));
const license=fs.readFileSync(path.resolve(path.dirname(where('three')),'../LICENSE'),'utf8');
const local=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8');
const titles=JSON.parse(local('gallery.json'));
const thumbs=path.resolve(process.argv[2]||path.join(__dirname,'thumbs'));
const file=path.resolve(process.argv[3]||path.join(root,'Starbase/Starbase_3D.html'));
const pics=Object.entries(titles).map(([key,t])=>[t,fs.readFileSync(path.join(thumbs,key+'.jpg'),'base64')]);
const code=es.buildSync({bundle:true,write:false,nodePaths:choices,format:'iife',target:'es2022',minify:true,
     legalComments:'none',entryPoints:[path.join(__dirname,'site.js')]}).outputFiles[0].text;
const page=local('site.html').replace('/*CSS*/',()=>local('site.css')).replace('/*APP*/',()=>code.replace(/<\/script/gi,'<\\/script'))
    .replace('@@LICENSE@@',()=>license).replace('@@GALLERY@@',()=>JSON.stringify(pics))
    .replace('@@LAUNCH@@',()=>pack(path.resolve(root,'Starbase',sets[0]+'.glb')).toString('base64'))
    .replace('@@RETURN@@',()=>pack(path.resolve(root,'Starbase',sets[1]+'.glb')).toString('base64'));
fs.mkdirSync(path.dirname(file),{recursive:true});
fs.writeFileSync(file,page);
console.log('Static offline file',file,fs.statSync(file).size,'bytes,',pics.length,'views');
