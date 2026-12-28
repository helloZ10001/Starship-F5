/* Standalone verification of the released HTML against the native pose table
 * and all original mesh blocks. Run with node audit.cjs [Exploded folder].
 */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {dependency}=require('./pack.cjs'),T=require(dependency('three'));
const {decode}=require('./schematics.cjs');
const out=path.resolve(__dirname,'../..');
const dest=path.resolve(process.argv[2]||path.join(out,'Exploded'));
function field(html,id){
    const tag=' id="'+id+'"';
    const open=html.indexOf(tag);assert.ok(open>=0,'Missing '+id);
    const a=html.indexOf('>',open)+1,b=html.indexOf('</script>',a);
    assert.ok(a>open&&b>a);
    return html.toString('utf8',a,b);
}
function digestMesh(t){
    return require('node:crypto').createHash('sha256').update(t,'ascii').digest('hex');
}
async function run(){
    const {mountMatrix,offsets,schedules,guidesFor}=await import('./mechanics.mjs');
    const html=fs.readFileSync(path.join(dest,'Parts_3D.html'));
    const src=fs.readFileSync(path.join(out,'Starship_3D.html'));
    const actual=JSON.parse(field(html,'studies'));
    const ref=JSON.parse(fs.readFileSync(path.join(dest,'Studies.json'),'utf8'));
    const manifest=JSON.parse(field(html,'manifest'));
    const original=JSON.parse(field(src,'manifest'));
    assert.equal(actual.studies.length,8);assert.equal(actual.frames,300);
    assert.equal(actual.fps,30);assert.equal(manifest.parts.length,502);
    const packed=new Map();
    for(const [key,block] of Object.entries(manifest.blocks)){
        const id='detail-'+key;
        assert.deepEqual(block,original.blocks[key]);
        const body=field(html,id);
        assert.equal(digestMesh(body),digestMesh(field(src,id)));
        const data=decode(Buffer.from(body,'base64'),...block);
        assert.equal(data.idx.length%3,0);
        for(let j=0;j<data.idx.length;j++)if(data.idx[j]>=block[0])throw Error(id+' index '+j);
        packed.set(+key,data);
    }
    for(const d of actual.studies){
        const {thumb,extents,...source}=d;
        assert.ok(thumb.startsWith('data:image/png;base64,'));
        assert.equal(Object.keys(extents).length,d.objects);
        // JSON serialization canonicalizes -0 to 0.
        assert.deepEqual(source,JSON.parse(JSON.stringify(ref.studies[d.n-1])));
    }
    const points=manifest.parts;
    for(const p of points){
        const q=original.parts[p.num-1];
        assert.equal(p.id,q.id);
        for(const prop of Object.keys(p))if(prop!=='num')assert.deepEqual(p[prop],q[prop]);
    }
    const table=schedules(actual.studies,points);
    assert.equal(table.size,502);
    assert.equal(points.filter(p=>p.uses.length===2).length,22);
    assert.ok(points.every(p=>p.uses.length>=1&&p.uses.length<=2));
    const toNative=new T.Matrix4().makeRotationX(Math.PI/2);
    const a=new T.Vector3(),b=new T.Vector3(),v=new T.Vector3(),center=new T.Vector3(),delta=new T.Vector3();
    const makeBox=()=>new T.Box3();
    let worst=0,views=0,instances=0,triangles=0;
    for(const d of actual.studies){
        const q=new T.Quaternion(...d.basis.slice(1),d.basis[0]).normalize().invert();
        const records=[];
        const groups=d.groups.flatMap(g=>g.carriers);
        const slotCount=d.n===3?6:d.n===4?33:d.n===7?4:0;
        assert.equal(d.slots.length,slotCount);
        if(d.slots.length)assert.equal(new Set(d.slots.map(c=>c.label)).size,d.slots.length);
        if(d.n===4||d.n===3)for(const c of d.slots)assert.equal(c.ids.length,11);
        for(const m of d.items){
            const p=m.p,{xyz,idx}=packed.get(p.block);
            const mat=toNative.clone().multiply(mountMatrix(T,d,p));
            const global=makeBox(),local=makeBox(),origin=new T.Vector3(...d.base);
            const shift=new T.Vector3(...m.c.delta).applyQuaternion(q);
            assert.equal(idx.length/3,p.tri);
            for(let j=0;j<xyz.length;j+=3){
                v.fromArray(xyz,j).applyMatrix4(mat);
                global.expandByPoint(a.copy(v).add(origin));
                local.expandByPoint(v.applyQuaternion(q));
            }
            for(const [box,ref] of [[global,p.bounds],[local,d.extents[p.num]]]){
                const error=Math.max(...[...box.min.toArray(),...box.max.toArray()].map((x,i)=>Math.abs(x-ref[i])));
                assert.ok(error<.000002,d.code+' / '+p.id+' error '+error);
                worst=Math.max(error,worst);
            }
            records.push([m.g.delay,local,shift]);
            instances++;
        }
        const guides=guidesFor(T,d);
        assert.ok(guides.length>0);
        for(const g of guides)assert.ok(g.n>=4&&g.origin.length()<100);
        assert.equal(records.length,d.objects);
        assert.equal(d.items.reduce((n,i)=>n+i.p.tri,0),d.triangles);
        triangles+=d.triangles;
        const envelope=makeBox();let largest=0;
        for(let f=1;f<=300;f++){
            const fraction=offsets(f),reversed=offsets(301-f);
            assert.deepEqual(fraction,reversed);
            assert.ok(fraction.every(n=>n>=0&&n<=1));
            if(f===1||f===300)assert.ok(fraction.every(n=>n===0));
            if(f===150)assert.ok(fraction.every(n=>n===1));
            envelope.makeEmpty();
            for(const [lag,box,move] of records){
                delta.copy(move).multiplyScalar(fraction[lag]);
                envelope.expandByPoint(a.copy(box.min).add(delta));
                envelope.expandByPoint(b.copy(box.max).add(delta));
            }
            const aim=d.framing[Math.min(f,301-f)-1];
            center.fromArray(aim).applyQuaternion(q);
            const extent=Math.max(
                center.x-envelope.min.x,envelope.max.x-center.x,
                (center.y-envelope.min.y)*4/3,(envelope.max.y-center.y)*4/3);
            largest=Math.max(largest,extent*2/aim[3]);
            views++;
        }
        assert.ok(largest<.90&&largest>.85,d.code+' native view fit '+largest);
        console.log(d.code,'parts',d.objects,'carriers',groups.length,'guides',guides.length,'fill',(100*largest).toFixed(2)+'%');
    }
    assert.equal(views,2400);assert.equal(instances,524);
    console.log('PASS',views,'poses,',table.size,'unique parts,',packed.size,'exact geometry blocks,',
        triangles,'displayed triangles, largest rounded bound difference',(worst*1e6).toFixed(3),'um');
}
run().catch(e=>{console.error(e);process.exitCode=1});
