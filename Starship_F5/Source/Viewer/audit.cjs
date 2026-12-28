// Offline package integrity test. Run after pack.cjs. Reconstruct every column
// from the HTML independently of Three.js, compare to the source geometry,
// and include all linked instances when counting triangle totals.
'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const check=require('node:assert/strict'),readAsset=require('./asset.cjs');
const file=process.argv[2]||path.resolve(__dirname,'../../Starship_3D.html');
const page=fs.readFileSync(file,'utf8');
function resource(id){
    const tag='id="'+id+'">';
    const i=page.indexOf(tag);
    check.ok(i>=0,id+' not embedded');
    const j=page.indexOf('</script>',i);
    check.ok(j>i);
    return page.substring(i+tag.length,j);
}
const read=id=>zlib.gunzipSync(Buffer.from(resource(id),'base64'));
const data=JSON.parse(resource('manifest')),stats=JSON.parse(resource('metadata'));
const byName=new Map(data.parts.map(row=>[row.name,row]));
const slides=JSON.parse(resource('slides'));
const direct=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength);
check.equal(slides.length,48);
for(const [i,v] of slides.entries()){
    check.equal(parseInt(v[0],10),i+1);
    check.ok(v[2].startsWith('data:image/jpeg;base64,'));
    const b=Buffer.from(v[2].split(',')[1],'base64');
    check.ok(b.length>2000&&b.readUInt16BE(0)===65496&&b.readUInt16BE(b.length-2)===65497);
}
for(const [id,name] of [['vehicle','Starship_F5'],['detail','TPS_detail']]){
    const b=read(id),start=b.readUInt32LE(0),meta=JSON.parse(b.subarray(4,start));
    const {g,buffers}=readAsset(name);
    check.deepEqual(meta.nodes,g.nodes);
    check.equal(g.meshes.length,meta.meshes.length);
    for(let i=0;i<g.meshes.length;i++){
        const {n,k,columns,tiles}=buffers(g.meshes[i]);
        const [count,ix,...offsets]=meta.meshes[i];
        check.equal(count,n);check.equal(ix,k);
        if(tiles)columns.push(tiles);
        columns.forEach((a,j)=>{
            const offset=offsets[j]+start;
            check.ok(b.subarray(offset,offset+a.byteLength).equals(direct(a)),name+' / mesh '+i+' / column '+j);
        });
    }
    console.log(name,'- all geometry attributes and node transforms match');
}
const {Matrix4,Quaternion,Vector3}=require('three');
const flight=readAsset('Starship_F5');
const rig=new Map(),nativeLocations=new Map();
const local=n=>n.matrix?new Matrix4().fromArray(n.matrix):new Matrix4().compose(
    new Vector3(...(n.translation||[0,0,0])),new Quaternion(...(n.rotation||[0,0,0,1])),new Vector3(...(n.scale||[1,1,1])));
function walk(i,parent){
    const o=flight.g.nodes[i];
    const stage=['B12','S30','HSR'].includes(o.name);
    const world=stage?new Matrix4():parent.clone().multiply(local(o));
    rig.set(o.name,world);
    if(o.extras?.tile_count)nativeLocations.set(o.name,flight.buffers(flight.g.meshes[o.mesh]).tiles);
    for(const j of o.children||[])walk(j,world);
}
for(const i of flight.g.scenes[flight.g.scene||0].nodes)walk(i,new Matrix4());
const tiles=new Set();
let maxDelta=0;
const seen=new Set(),checked=new Set(),found=new Set();
let total=0;
for(const [stage,name] of [['S30','S30_Ship'],['HSR','HSR_Interstage'],['B12','B12_SuperHeavy']]){
    const {g,buffers}=readAsset('Components/'+name);
    for(const obj of g.nodes){
        if(obj.mesh===undefined)continue;
        const part=byName.get(obj.name);
        check.ok(part&&!seen.has(part.id));
        check.equal(part.stage,stage);seen.add(part.id);
        check.ok(rig.has(part.parent),part.name+' parent');
        const objectTransform=part.local?new Matrix4().fromArray(part.local):new Matrix4();
        const combined=rig.get(part.parent).clone().multiply(objectTransform);
        for(let i=0;i<16;i++)maxDelta=Math.max(maxDelta,Math.abs(combined.elements[i]-part.mat[i]));
        if(part.tags){
            const b=zlib.gunzipSync(Buffer.from(part.tags,'base64'));
            const ids=new Uint16Array(b.buffer,b.byteOffset,b.byteLength/2);
            const unique=new Set(ids);
            check.deepEqual(unique,new Set(nativeLocations.get(part.name)));
            check.equal(ids.length,data.blocks[part.block][0]);
            const ix=buffers(g.meshes[obj.mesh]).columns[4];
            for(let i=0;i<ix.length;i+=3){
                check.equal(ids[ix[i]],ids[ix[i+1]]);check.equal(ids[ix[i]],ids[ix[i+2]]);
            }
            for(const i of unique){check.ok(i>0&&i<=stats.tps&&!tiles.has(i));tiles.add(i)}
        }
        const key=stage+'-'+obj.mesh+'-'+part.block;
        found.add(part.block);
        const {primitives}=g.meshes[obj.mesh];
        const counts=primitives.reduce((n,p)=>n+g.accessors[p.indices].count,0)/3;
        check.equal(counts,part.tri);total+=counts;
        if(checked.has(key))continue;
        checked.add(key);
        const {n,k,columns}=buffers(g.meshes[obj.mesh]);
        check.deepEqual([n,k],data.blocks[part.block]);
        const bytes=read('detail-'+part.block);
        let start=0;
        for(const [i,a] of columns.entries()){
            const width=a.BYTES_PER_ELEMENT*(i===4?1:3);
            const rows=a.byteLength/width;
            const original=direct(a);
            const actual=Buffer.allocUnsafe(a.byteLength);
            for(let col=0;col<width;col++){
                const src=start+col*rows;
                for(let row=0;row<rows;row++)actual[row*width+col]=bytes[src+row];
            }
            check.ok(original.equals(actual),part.id+' / column '+i);
            start+=a.byteLength;
        }
        check.equal(start,bytes.length);
    }
}
check.equal(tiles.size,stats.tps);
console.log(tiles.size,'HD tile IDs verified. Largest absolute matrix element difference:',maxDelta);
check.ok(maxDelta<.00003);
check.equal(data.parts.length,seen.size);check.equal(seen.size,stats.mesh_objects);
check.equal(total,stats.render_triangles);
check.equal(found.size,data.blocks.length);
check.deepEqual(new Set(data.parts.map(p=>p.group)),new Set(data.groups.map(g=>g.group)));
console.log('PASS',seen.size,'objects,',total,'triangles,',found.size,'verified HD buffers,',slides.length,'previews.');

