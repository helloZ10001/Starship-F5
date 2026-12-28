// Read the compact, non-interleaved output of the supplied Blender exporter.
// One render buffer per mesh. Material boundaries retain independent vertices.
'use strict';
const path=require('node:path'),fs=require('node:fs');
const out=path.resolve(__dirname,'../..');
const clamp = n=>Math.min(1,Math.max(0,n)), srgb = x=>Math.round(255*(x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055));
function readAsset(file){
    const source=path.join(out,file+'.glb');
    const data = fs.readFileSync(source);
    if(data.readUInt32LE(0)!==0x46546c67)throw Error(file);
    const jsonEnd=20+data.readUInt32LE(12);
    const g=JSON.parse(data.subarray(20,jsonEnd));
    const bin=data.subarray(jsonEnd+8);
    const fields={VEC3:3,SCALAR:1},types={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array};
    function values(i){
        const a=g.accessors[i],v=g.bufferViews[a.bufferView],f=fields[a.type],T=types[a.componentType];
        if (!T || !f || a.sparse || (v.byteStride && v.byteStride!==f*T.BYTES_PER_ELEMENT)) throw Error('Unexpected GLB accessor '+i);
        return new T(bin.buffer,bin.byteOffset+(v.byteOffset||0)+(a.byteOffset||0),a.count*f);
    }
    const surfaces=g.materials.map(m=>{
        const p=m.pbrMetallicRoughness, col=p.baseColorFactor||[1,1,1,1];
        const slot=parseInt(m.name,10);
        return [col.slice(0,3).map(srgb),[Math.round(255*clamp(p.roughnessFactor??1)),Math.round(255*clamp(p.metallicFactor??1)),slot]];
    });
    function buffers(m){
        const len=m.primitives.reduce((n,p)=>n+g.accessors[p.indices].count,0);
        const xyz=new Float32Array(len*3), nrm=new Int16Array(len*3), rgb=new Uint8Array(len*3), pbr=new Uint8Array(len*3), idx=new Uint32Array(len);
        const tileIds=m.primitives.some(p=>p.attributes._TPS_ID!=null)?new Uint16Array(len):null;
        let n=0,k=0;
        for(const p of m.primitives){
            if((p.mode??4)!==4)throw Error(m.name);
            const pos=values(p.attributes.POSITION),norm=values(p.attributes.NORMAL),ix=values(p.indices);
            const ids=new Int32Array(pos.length/3).fill(-1);
            const tags=tileIds?values(p.attributes._TPS_ID):null;
            const [col,params]=surfaces[p.material];
            for (let j=0;j<ix.length;j++){
                const id=ix[j];
                let remap=ids[id];
                if(remap<0){
                    remap=ids[id]=n++;
                    if(tags){
                        if(!(tags[id]>0&&tags[id]<65536&&Number.isInteger(tags[id])))throw Error('Bad tile ID');
                        tileIds[remap]=tags[id];
                    }
                    for(let d=0;d<3;d++){
                        xyz[remap*3+d]=pos[id*3+d];
                        nrm[remap*3+d]=Math.round(norm[id*3+d]*32767);
                        rgb[remap*3+d]=col[d];
                        pbr[remap*3+d]=params[d];
                    }
                }
                idx[k++]=remap;
            }
        }
        return {n,k,columns:[xyz.subarray(0,3*n),nrm.subarray(0,3*n),rgb.subarray(0,3*n),pbr.subarray(0,3*n),n>65534?idx:new Uint16Array(idx)],tiles:tileIds?tileIds.subarray(0,n):null};
    }
    return {g,buffers};
}
module.exports=readAsset;

