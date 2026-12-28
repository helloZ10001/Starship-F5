// Re-attach tile IDs after Blender evaluates the small bevels on four fairings.
// The other 23 zones have identical vertex/index order in the two detail levels.
'use strict';
const zlib=require('node:zlib'),assert=require('node:assert/strict');
function islands({n,columns}){
    const xyz=columns[0],ix=columns[4];
    const parent=new Int32Array(n),point=new Map(),all=new Map();
    const root=i=>{
        while(parent[i]!==i){i=parent[i]=parent[parent[i]]}
        return i;
    };
    // Merge only exact copies produced at UV-less flat-shaded face boundaries.
    for(let i=0;i<n;i++){
        const key=xyz.subarray(i*3,i*3+3).join(',');
        if(!point.has(key))point.set(key,i);
        parent[i]=point.get(key);
    }
    for(let i=0;i<ix.length;i+=3){
        const k=root(ix[i]);
        parent[root(ix[i+1])]=k;parent[root(ix[i+2])]=k;
    }
    for(let i=0;i<n;i++){
        const k=root(i);
        if(!all.has(k))all.set(k,[]);
        all.get(k).push(i);
    }
    return [...all.values()];
}
function center(xyz,indices){
    const low=[Infinity,Infinity,Infinity],high=low.map(x=>-x);
    for(const i of indices)for(let j=0;j<3;j++){
        const v=xyz[i*3+j];low[j]=Math.min(low[j],v);high[j]=Math.max(high[j],v);
    }
    return low.map((x,j)=>(x+high[j])/2);
}
function bind(full,light,expected){
    assert.ok(light.tiles&&expected);
    let tags;
    if(full.n===light.n&&full.k===light.k&&[0,4].every(j=>full.columns[j].every((x,k)=>x===light.columns[j][k]))){
        tags=light.tiles;
    }else{
        const labels=new Map();
        for(const [i,tag] of light.tiles.entries()){
            if(!labels.has(tag))labels.set(tag,[]);
            labels.get(tag).push(i);
        }
        const points=[...labels].map(([id,ids])=>[id,center(light.columns[0],ids)]);
        const cells=islands(full);
        assert.equal(cells.length,expected);
        const seen=new Set();tags=new Uint16Array(full.n);
        for(const cell of cells){
            const c=center(full.columns[0],cell);
            const matches=points.map(([id,p])=>[id,Math.hypot(...c.map((v,j)=>v-p[j]))]).sort((a,b)=>a[1]-b[1]);
            const [id,d]=matches[0];
            assert.ok(!seen.has(id)&&d<.0015&&d<.05*matches[1][1],'Tile matching is ambiguous.');
            seen.add(id);
            for(const v of cell)tags[v]=id;
        }
    }
    assert.deepEqual(new Set(tags),new Set(light.tiles));assert.equal(new Set(tags).size,expected);
    return zlib.gzipSync(Buffer.from(tags.buffer,tags.byteOffset,tags.byteLength),{level:8}).toString('base64');
}
module.exports=bind;
