/** Utility for reading the Blender GLBs produced by export_site.py. */
'use strict';
const path=require('node:path'),fs=require('node:fs'),z=require('node:zlib');
const readAsset=require('../Viewer/asset.cjs');
const root=path.resolve(__dirname,'../..');
const sets=['Launch','Recovery'];

function open(file){
    const blob=fs.readFileSync(file),end=20+blob.readUInt32LE(12),json=JSON.parse(blob.subarray(20,end));
    const binary=blob.subarray(end+8);
    function read(i){
        const a=json.accessors[i],v=json.bufferViews[a.bufferView];
        const count={SCALAR:1,VEC3:3,VEC4:4}[a.type];
        if(!count||a.componentType!==5126||a.sparse||v.byteStride)throw Error('Unexpected accessor '+i);
        return new Float32Array(binary.buffer,binary.byteOffset+(a.byteOffset||0)+(v.byteOffset||0),a.count*count);
    }
    const c=json.animations[0];
    const curves=c.channels.map(({target:t,sampler})=>{
        let s=c.samplers[sampler],frames=read(s.input),data=read(s.output);
        if((s.interpolation||'LINEAR')!=='LINEAR')throw Error('Only linear samples are handled.');
        return {node:t.node,prop:t.path,frames,data};
    });
    return {json,blob,curves,read};
}

function pack(file){
    const {curves}=open(file);
    const relative=path.relative(root,file.slice(0,-4));
    const {g,buffers:convert}=readAsset(relative);
    const bins=[];let nbytes=0;
    function add(bytes){
        const p=nbytes;
        const d=Buffer.from(bytes.buffer,bytes.byteOffset,bytes.byteLength);bins.push(d);
        nbytes+=d.length;
        if(nbytes%4){bins.push(Buffer.alloc(4-nbytes%4));nbytes+=4-nbytes%4}
        return p;
    }
    const meshes=g.meshes.map(m=>{
        const {n,k,columns,tiles}=convert(m);
        return [n,k,...columns.map(add),tiles?add(tiles):null];
    });
    const nodes=g.nodes.map(n=>({...n,extras:{...n.extras}}));
    for(const {node,prop,data} of curves){
        const keys=nodes[node].extras.anim??={};
        keys[prop]=Array.from(data);
    }
    const head=Buffer.from(JSON.stringify({nodes,meshes,root:g.scenes[g.scene||0].nodes}),'utf8');
    const h=Buffer.alloc(Math.ceil((head.length+4)/4)*4,32);
    h.writeUInt32LE(h.length);head.copy(h,4);
    return z.gzipSync(Buffer.concat([h,...bins]),{level:9});
}
module.exports={root,sets,open,pack};
