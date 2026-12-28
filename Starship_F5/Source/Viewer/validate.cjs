/* Check both the portable dynamic assembly and, if present, detailed loose parts. */
'use strict';
const inspect=require('gltf-validator'),fs=require('node:fs'),path=require('node:path');
const T=require('three');
const assert=require('node:assert/strict');
const base=process.argv[2]||path.resolve(__dirname,'../..');
function bounds(buf){
    const size=buf.readUInt32LE(12),g=JSON.parse(buf.subarray(20,20+size)),bin=28+size;
    let box=new T.Box3(),v=new T.Vector3();
    let triangles=0;
    function visit(id,m){
        let n=g.nodes[id],mm=new T.Matrix4();
        if(n.matrix)mm.fromArray(n.matrix);
        else mm.compose(new T.Vector3(...(n.translation||[0,0,0])),new T.Quaternion(...(n.rotation||[0,0,0,1])),new T.Vector3(...(n.scale||[1,1,1])));
        mm.premultiply(m);
        if(n.mesh!==undefined){
            const posViews=new Set();
            for(let p of g.meshes[n.mesh].primitives){
                triangles+=g.accessors[p.indices].count/3;
                posViews.add(p.attributes.POSITION);
            }
            for(let i of posViews){
                let a=g.accessors[i],b=g.bufferViews[a.bufferView],off=bin+(a.byteOffset||0)+(b.byteOffset||0);
                assert.equal(a.componentType,5126);
                assert.equal(a.type,'VEC3');
                const stride=(b.byteStride||12)/4;
                let data=new Float32Array(buf.buffer,buf.byteOffset+off,(a.count-1)*stride+3);
                for(let k=0;k<a.count;k++)box.expandByPoint(v.fromArray(data,k*stride).applyMatrix4(mm));
            }
        }
        for(const child of n.children||[])visit(child,mm);
    }
    for(const id of g.scenes[g.scene||0].nodes)visit(id,new T.Matrix4());
    const vals=[box.min,box.max,box.getSize(v)].map(p=>p.toArray().map(x=>+x.toFixed(5)));
    assert.ok(vals.flat().every(Number.isFinite)&&vals[2].every(x=>x>0));
    console.log('metres • Y up',JSON.stringify(vals),triangles,'triangles');
    return {g,lo:vals[0],hi:vals[1],size:vals[2]};
}
(async()=>{
const files=['Starship_F5','TPS_detail'];
if(fs.existsSync(path.join(base,'Starship_F5_HD.glb')))files.push('Starship_F5_HD');
if(fs.existsSync(path.join(base,'Components')))for(let n of ['S30_Ship','B12_SuperHeavy','HSR_Interstage','Raptor_pair','Longitudinal_section'])files.push('Components/'+n);
for(let name of files){
    const f=path.join(base,name+'.glb'),buf=fs.readFileSync(f);
    const result=await inspect.validateBytes(new Uint8Array(buf.buffer,buf.byteOffset,buf.length),{uri:name+'.glb',maxIssues:5000});
    const {numErrors,numWarnings,numInfos,messages}=result.issues;
    let kinds={};for(const p of messages)if(!kinds[p.code])kinds[p.code]=p;
    console.log(name,{numErrors,numWarnings,numInfos,examples:Object.values(kinds).slice(0,8)});
    if(numErrors||numWarnings)process.exitCode=1;
    const {g,lo,hi,size}=bounds(buf);
    if(name.startsWith('Components/'))assert.ok(!g.animations?.length);
    else assert.equal(g.animations?.length,1);
    if(name==='Starship_F5'||name==='Starship_F5_HD')assert.ok(Math.abs(lo[1])<.002&&Math.abs(hi[1]-121)<.002);
    if(name==='Starship_F5_HD'){
        assert.equal(g.nodes.filter(n=>n.extras?.part_id).length,651);
        assert.equal(g.images.length,18);
        assert.equal(g.animations[0].channels.length,10);
    }
    // The section ends at the open steel profile below the ceramic nose cap.
    if(name.endsWith('Longitudinal_section'))assert.ok(Math.abs(lo[1])<.002&&Math.abs(hi[1]-120.9653)<.002);
    if(name.endsWith('S30_Ship'))assert.ok(Math.abs(hi[1]-50)<.005);
    if(name.endsWith('B12_SuperHeavy'))assert.ok(Math.abs(lo[1])<.002&&hi[1]>68&&hi[1]<71);
    if(name.endsWith('HSR_Interstage'))assert.ok(size[1]>1.9&&size[1]<4);
    if(name.endsWith('Raptor_pair'))assert.ok(size[1]>3.2&&size[1]<4.5);
}
})().catch(error=>{console.error(error);process.exitCode=1});
