/* Independent cross-check of decoded sections against world-space faces.
   Usage: node check.cjs path/to/Starship_Sections.html */
'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const assert=require('node:assert/strict'),{unpack,intersect}=require('./section.js');
const file=process.argv[2]||path.resolve(__dirname,'../../Starship_Sections.html');
function fromHTML(file){
    const page=fs.readFileSync(file,'utf8');
    function read(tag){
        const token='id="'+tag+'">',i=page.indexOf(token);
        assert(i>0,tag);
        return page.slice(i+token.length,page.indexOf('</script>',i+token.length));
    }
    const bytes=Buffer.from(read('section-data'),'base64');
    const manifest=JSON.parse(read('section-meta'));
    for(const k of ['lee','wind','section']){
        const a=Buffer.from(read('image-'+k),'base64'),b=fs.readFileSync(path.resolve(__dirname,'../../Ortho',k+'.png'));
        assert(a.equals(b),k);
    }
    return [manifest,bytes];
}
const [data,bytes]=file.endsWith('.bin')?[JSON.parse(fs.readFileSync(file+'.json','utf8')),fs.readFileSync(file)]:fromHTML(file);
const levels=[0,.141,.356,.817,1.049,1.62,1.942,2.217,2.53,3.241,4.577,6.122,14.651,28.231,46.344,61.691,66.64,67.17,67.81,68.397,69.57,70.163,70.8,71.739,72.677,73.692,74.381,76.217,79.61,83.17,90.6,98.522,101.56,105.292,108.421,109.2,111.45,113.256,114.561,116.41,119.576,120.157,121];
let maxError=0,checked=0,engines=new Map(),ids=new Set(),count=0,triangles=0,samples=0;
const stageZ={S30:71,B12:0,HSR:69};
function compare(p,mesh,labels){
    const m=p.mat,world=new Float64Array(mesh.points.length),xyz=mesh.points;
    for(let k=0;k<xyz.length;k+=3){
        const x=xyz[k],y=xyz[k+1],z=xyz[k+2];
        world[k]=m[12]+x*m[0]+y*m[4]+z*m[8];
        world[k+1]=-m[14]-x*m[2]-y*m[6]-z*m[10];
        world[k+2]=m[13]+stageZ[p.stage]+x*m[1]+y*m[5]+z*m[9];
    }
    for(let height of levels){
        if(height<p.bounds[2]-1e-6||height>p.bounds[5]+1e-6)continue;
        const expected=[],actual=[],ix=mesh.faces;
        for(let t=0;t<ix.length;t+=3){
            const a=ix[t]*3,b=ix[t+1]*3,c=ix[t+2]*3;
            let v1=world[a+2]>height,v2=world[b+2]>height,v3=world[c+2]>height;
            if(v1===v2&&v1===v3)continue;
            // Independent edge-walk, using coordinates transformed first.
            let out=[];
            for(let [u,v] of [[a,b],[b,c],[c,a]]){
                if((world[u+2]>height)===(world[v+2]>height))continue;
                const f=(height-world[u+2])/(world[v+2]-world[u+2]);
                out.push(world[u]*(1-f)+world[v]*f,world[u+1]*(1-f)+world[v+1]*f);
            }
            assert(out.length===4);
            if(Math.abs(out[0]-out[2])+Math.abs(out[1]-out[3])>=1e-10)
                expected.push(out.concat(labels?labels[ix[t]]:0));
        }
        intersect(p,mesh,height,labels,(x,y,u,v,n)=>actual.push([x,y,u,v,n]));
        assert.equal(actual.length,expected.length,p.id+' Z='+height);
        function canon(s){
            const sign=Math.round((s[0]-s[2])*1e8)||Math.round((s[1]-s[3])*1e8);
            return sign>0?[s[2],s[3],s[0],s[1],s[4]]:s;
        }
        const key=a=>a[0]*.47531+a[1]*.676541+a[2]*.33841+a[3]*.857121;
        function order(a,b){return key(a)-key(b)}
        const left=actual.map(canon).sort(order),right=expected.map(canon).sort(order);
        for(let j=0;j<left.length;j++){
            assert.equal(left[j][4],right[j][4],p.id);
            let d=0;
            for(let k=0;k<4;k++)d=Math.max(d,Math.abs(left[j][k]-right[j][k]));
            assert(d<1e-7,p.id+' / '+height+' / '+d);
            if(d>maxError)maxError=d;
            checked++;
        }
        if(actual.length&&/-R[0-9]/.test(p.group)){
            if(!engines.has(height))engines.set(height,new Set());
            engines.get(height).add(p.group);
        }
        samples++;
    }
}
for(const [j,block] of data.blocks.entries()){
    const raw=zlib.gunzipSync(bytes.subarray(block[2],block[3]));
    assert(block[2]===(j===0?0:data.blocks[j-1][3]));
    const mesh=unpack(raw,block);
    for(const [pi,p] of data.parts.entries()){
        if(p.block!==j)continue;
        let labels=null;
        if(p.tags)labels=new Uint16Array(Uint8Array.from(zlib.gunzipSync(Buffer.from(p.tags,'base64'))).buffer);
        assert.equal(p.id,'P'+String(pi+1).padStart(3,'0'));
        assert(p.jump!==null);
        assert(intersect(p,mesh,p.jump,labels,()=>{})>0,p.id);
        if(labels){
            const previous=new Map();
            for(let number of new Set(labels)){
                assert(!ids.has(number));ids.add(number);
                const [part,h]=data.tiles[number];assert.equal(part,pi);
                if(!previous.has(h)){
                    const all=new Set();
                    intersect(p,mesh,h,labels,(x,y,u,v,n)=>all.add(n));
                    previous.set(h,all);
                }
                assert(previous.get(h).has(number),'T'+number);
            }
        }
        compare(p,mesh,labels);
        count++;
        assert.equal(mesh.faces.length,3*p.tri);triangles+=p.tri;
    }
}
assert.equal(bytes.length,data.blocks.at(-1)[3]);
assert.equal(ids.size,18350);assert.equal(count,651);assert.equal(triangles,10642549);
assert.equal(engines.get(.356).size,33);assert.equal(engines.get(71.739).size,6);
console.log('PASS',{parts:count,triangles,tiles:ids.size,sections:levels.length,partChecks:samples,segments:checked,maxError});
