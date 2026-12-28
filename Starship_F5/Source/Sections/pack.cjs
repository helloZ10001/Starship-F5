/* Build a fully self-contained transverse section reader.
   Take the world transforms and numbering from the validated 3D viewer.
   Drop normals, shaders and colour data, preserving all positions and faces. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const {unpack,levels,vertical,intersect}=require('./section.js');
const base=path.resolve(__dirname,'../..');
function packed(viewer){
    const page=fs.readFileSync(viewer,'utf8');
    function resource(id){
        const header='id="'+id+'">',i=page.indexOf(header);assert(i>0,id);
        return page.slice(i+header.length,page.indexOf('</script>',i));
    }
    const raw=JSON.parse(resource('manifest')),blocks=[],tiles=new Array(18351).fill(null),chunks=[];
    const parts=raw.parts.map(({id,name,title,stage,bounds,group,tri,block,mat,tags})=>
        ({id,name,title,stage,bounds,group,tri,block,mat,tags}));
    let offset=0,empty=0;
    for(let k=0;k<raw.blocks.length;k++){
        const [n,len]=raw.blocks[k];
        const data=zlib.gunzipSync(Buffer.from(resource('detail-'+k),'base64'));
        const bytes=Buffer.concat([data.subarray(0,n*12),data.subarray(n*24)]);
        const zip=zlib.gzipSync(bytes,{level:7});
        chunks.push(zip);
        blocks.push([n,len,offset,offset+zip.length]);
        offset+=zip.length;
        const mesh=unpack(bytes,[n,len]);
        for(let j=0;j<parts.length;j++){
            const p=parts[j];if(p.block!==k)continue;
            assert.equal(p.tri,len/3);
            const ids=p.tags?new Uint16Array(Uint8Array.from(zlib.gunzipSync(Buffer.from(p.tags,'base64'))).buffer):null;
            if(ids)assert(ids.length===n);
            const {z,low,high}=levels(mesh,p.mat);
            const dz=vertical(p);
            assert(Math.abs(p.bounds[2]-low-dz)<1.1e-6,p.name);
            assert(Math.abs(p.bounds[5]-high-dz)<1.1e-6,p.name);
            const centre=(low+high)*.5;
            // Stable, occupied search stations even for disconnected objects.
            let best=Infinity,choice=null;
            const caps=new Map(),tri=mesh.faces;
            for(let i=0;i<len;i+=3){
                const a=z[tri[i]],b=z[tri[i+1]],c=z[tri[i+2]];
                const l=Math.min(a,b,c),h=Math.max(a,b,c);
                if(h-l<1e-8)continue;
                const d=Math.abs((l+h)*.5-centre)-.063*(h-l);
                if(d<best){best=d;choice=dz+(l+h)*.5}
                if(ids){
                    const tile=ids[tri[i]];
                    assert(tile===ids[tri[i+1]]&&tile===ids[tri[i+2]]);
                    if(!caps.has(tile))caps.set(tile,[l,h]);
                    else{const a=caps.get(tile);a[0]=Math.min(a[0],l);a[1]=Math.max(a[1],h)}
                }
            }
            p.jump=choice===null?null:+choice.toFixed(7);
            let hits=0;
            if(p.jump!==null)intersect(p,mesh,p.jump,ids,()=>hits++);
            if(!hits){console.log('Axially flat',p.name);p.jump=null;empty++}
            for(const [tag,[a,b]] of caps){
                assert(tag>0&&tag<tiles.length&&!tiles[tag]);
                tiles[tag]=[j,+((a+b)*.5+dz).toFixed(7)];
            }
        }
    }
    assert.equal(tiles.filter(x=>x).length,18350);
    assert.equal(parts.length,651);
    assert.equal(parts.reduce((s,p)=>s+p.tri,0),10642549);
    const bytes=Buffer.concat(chunks);assert.equal(bytes.length,offset);
    console.log(blocks.length,'mesh buffers •',parts.length-empty,'part jumps •',tiles.length-1,'tile stations •',bytes.length,'geometry bytes');
    return {manifest:{blocks,parts,groups:raw.groups,tiles},bytes};
}
function build(dest){
    const {manifest,bytes}=packed(path.resolve(base,'Starship_3D.html'));
    const local=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
    if(dest.endsWith('.bin')){
        fs.writeFileSync(dest,bytes);
        fs.writeFileSync(dest+'.json',JSON.stringify(manifest));return;
    }
    let html=local('index.html');
    function inject(key,body){
        const mark='<!--'+key+'-->';
        assert(html.includes(mark),key);
        html=html.replace(mark,()=>body);
    }
    function script(text){return text.replace(/<\/script/gi,'<\\/script')}
    inject('CSS',local('station.css'));inject('WORKER',script(local('section.js')+'\n'+local('worker.js')));
    inject('APP',script(local('station.js')));
    inject('META',JSON.stringify(manifest).replaceAll('<','\\u003c'));
    inject('GEOMETRY',bytes.toString('base64'));
    for(let k of ['lee','wind','section']){
        const image=fs.readFileSync(path.resolve(base,'Ortho',k+'.png'));
        assert(image.readUInt32BE(16)===6144&&image.readUInt32BE(20)===960);
        inject(k.toUpperCase(),image.toString('base64'));
    }
    fs.writeFileSync(dest,html,'utf8');
    console.log(path.basename(dest),fs.statSync(dest).size,'bytes');
}
if(require.main===module)build(path.resolve(process.argv[2]||path.resolve(base,'Starship_Sections.html')));
module.exports={packed};
