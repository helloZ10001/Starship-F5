/* Compiled after the pure geometry module. Keep only nearby meshes decoded. */
let manifest,buffer,cache=new Map(),ids=new Map(),budget=104*1024*1024;
function fromText(b64){
    if(Uint8Array.fromBase64)return Uint8Array.fromBase64(b64);
    const raw=atob(b64),bytes=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
    return bytes;
}
async function expand(bytes){
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).arrayBuffer();
}
async function geometry(id){
    if(cache.has(id)){
        const value=cache.get(id);
        cache.delete(id);cache.set(id,value);return value;
    }
    const v=manifest.blocks[id];
    const bytes=new Uint8Array(await expand(buffer.subarray(v[2],v[3])));
    const mesh=unpack(bytes,v);
    cache.set(id,mesh);
    return mesh;
}
function trim(){
    function size(m){
        let n=m.points.byteLength+m.faces.byteLength;
        for(const a of m.axial.values())n+=a.z.byteLength+(a.idx?.byteLength||0)+(a.cut?.byteLength||0);
        return n;
    }
    let sum=0;
    for(const m of cache.values())sum+=size(m);
    for(const [key,m] of cache){
        if(sum<=budget)break;
        sum-=size(m);cache.delete(key);
    }
}
async function run(height,number){
    const {parts}=manifest;
    let start=performance.now(),valid=[],used=new Set();
    // Work in batches. Reuse source blocks for engine and grid instances.
    for(let i=0;i<parts.length;i++){
        const p=parts[i];
        if(height<p.bounds[2]-.000001||height>p.bounds[5]+.000001)continue;
        valid.push(i);used.add(p.block);
    }
    const loads=Array.from(used);
    for(let i=0;i<loads.length;i+=8)await Promise.all(loads.slice(i,i+8).map(geometry));
    let lines=new Float64Array(24576),k=0,part=0;
    function write(x,y,u,v,tag){
        if(k===lines.length){
            const more=new Float64Array(k*2);more.set(lines);lines=more;
        }
        lines[k++]=x;lines[k++]=y;lines[k++]=u;lines[k++]=v;lines[k++]=part;lines[k++]=tag;
    }
    for(let i of valid){
        const p=parts[i];part=i;
        if(p.tags&&!ids.has(i))ids.set(i,new Uint16Array(await expand(fromText(p.tags))));
        intersect(p,cache.get(p.block),height,ids.get(i),write);
    }
    trim();
    const marks=lines.subarray(0,k);
    self.postMessage({height,number,lines:marks,ms:performance.now()-start},[lines.buffer]);
}
self.onmessage=async({data})=>{
    try{
        if(data.init){
            manifest=data.meta;buffer=data.bytes;
            if(data.lite)budget=64*1024*1024;
            if(buffer.length!==manifest.blocks.at(-1)[3])throw Error('Length mismatch');
        }
        await run(data.height,data.number);
    }catch(error){self.postMessage({error:error.message||String(error)})}
};
