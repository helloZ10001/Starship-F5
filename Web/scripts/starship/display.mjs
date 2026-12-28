// Display geometry for the 1:200 model. Re-index vertices and remove the
// entire printing-file representation. Preserve every float32 bit.
import {source,file,raw,cached,inputKey} from './env.mjs';
import {join} from 'node:path';
import {gzipSync,gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';

function pack(model){
  const items=[],sections=[];
  let total=0;
  for(const part of Object.values(model.parts)){
    const buf=gunzipSync(Buffer.from(part.data,'base64')),n=buf.readUInt32LE(80);
    assert(n===part.n&&buf.length===84+n*51);
    const paint=buf.subarray(84+n*50);
    const ranges=Array(13).fill(0);
    for(let i=0;i<n;i++){
      assert(paint[i]<ranges.length);
      ranges[paint[i]]+=3;
    }
    let count=0;const groups=[],at=[];
    for(const [j,q] of ranges.entries()){
      at.push(count);
      if(q)groups.push([count,q,j]);count+=q;
    }
    assert.equal(count,n*3);
    const map=new Map(),corners=new Uint32Array(n*3);
    const axes=[new Uint32Array(3*n),new Uint32Array(3*n),new Uint32Array(3*n)];
    let degenerate=0;
    for(let i=0;i<n;i++){
      const offset=at[paint[i]];
      for(let j=0;j<3;j++){
        const src=96+50*i+12*j;
        const x=buf.readUInt32LE(src),y=buf.readUInt32LE(src+4),z=buf.readUInt32LE(src+8);
        const key=x+'/'+y+'/'+z;
        let k=map.get(key);
        if(k===undefined){
          k=map.size;map.set(key,k);
          axes[0][k]=x;axes[1][k]=y;axes[2][k]=z;
        }
        corners[offset+j]=k;
        assert(axes[0][k]===x&&axes[1][k]===y&&axes[2][k]===z);
      }
      const a=corners[offset],b=corners[offset+1],c=corners[offset+2];
      if(a===b||a===c||b===c)degenerate++;
      at[paint[i]]+=3;
    }
    assert.equal(degenerate,0,part.key);
    const v=map.size;
    assert(v>2&&v<16777215);
    for(const axis of axes){
      const data=Buffer.allocUnsafe(v*4);
      let prev=0;
      for(let i=0;i<v;i++){
        const delta=axis[i]^prev;prev=axis[i];
        data[i]=delta;data[i+v]=delta>>8;data[i+v*2]=delta>>16;data[i+v*3]=delta>>>24;
      }
      sections.push(data);
    }
    const indices=Buffer.allocUnsafe(count*3);let previous=0;
    for(let i=0;i<count;i++){
      const d=corners[i]-previous;previous=corners[i];
      indices[i]=d;indices[i+count]=d>>8;indices[i+count*2]=d>>16;
    }
    sections.push(indices);
    items.push({key:part.key,groups,n,vertices:v});
    total+=n;
  }
  const header=Buffer.from(JSON.stringify(items)),prefix=Buffer.alloc(4);
  prefix.writeUInt32LE(header.length);
  const bytes=gzipSync(Buffer.concat([prefix,header,...sections]),{level:8});
  console.log('Desk display',total,'triangles, original float32 positions,',bytes.length,'bytes');
  return bytes;
}
export async function deskData(){
  const input=join(source,'Desktop_1-200/Assembly_3D.html'),s=raw(input);
  const mark='id="manifest">',a=s.indexOf(mark),b=s.indexOf('</script>',a);
  assert(a>0&&b>a);
  const model=JSON.parse(s.slice(a+mark.length,b));
  const keys=[await inputKey(input),await inputKey(file('display.mjs'))];
  const bytes=await cached(['desk-display',keys],async()=>pack(model));
  const parts={};
  for(const {key,id,title,count,size,volume,n} of Object.values(model.parts)){
    parts[key]={key,id,title,count,size,volume,n};
  }
  const boards=Object.keys(model.boards),positions={stack:model.positions['Assembly_1-200.3mf'],Fit:model.positions.Fit};
  assert.equal(boards.length,4);
  boards.forEach((key,i)=>positions['bed'+i]=model.positions[key]);
  for(const [i,layout] of Object.values(positions).entries()){
    assert(layout.length>0);
    for(const [key,pose] of layout)assert(parts[key]&&pose.length===4);
  }
  assert.equal(positions.stack.length,14);
  return {parts,positions,bytes};
}
// Independently decode the indexed display data and compare every point and
// surface group with the source. This also guards against truncated planes.
export function verifyDisplay(bytes){
  const html=raw(join(source,'Desktop_1-200/Assembly_3D.html'));
  const mark='id="manifest">',at=html.indexOf(mark);
  assert(at>0);
  const local=JSON.parse(html.slice(at+mark.length,html.indexOf('</script>',at)));
  const data=gunzipSync(bytes),end=data.readUInt32LE()+4;
  const index=JSON.parse(data.toString('utf8',4,end));
  assert.equal(index.length,14);
  let pos=end,sum=0;
  for(const {key,vertices:v,n,groups} of index){
    const ref=local.parts[key],tri=gunzipSync(Buffer.from(ref.data,'base64'));
    assert.equal(ref.n,n);
    const xyz=new Uint32Array(3*v);
    for(let j=0;j<3;j++){
      let last=0;
      for(let i=0;i<v;i++){
        last^=data[pos+i]|(data[pos+i+v]<<8)|(data[pos+i+v*2]<<16)|(data[pos+i+v*3]<<24);
        xyz[i*3+j]=last;
      }
      pos+=4*v;
    }
    const len=3*n,indices=new Uint32Array(len);
    let prev=0;
    for(let i=0;i<len;i++){
      prev=(prev+data[pos+i]+(data[pos+i+len]<<8)+(data[pos+i+len*2]<<16))&0xffffff;
      assert(prev<v);
      indices[i]=prev;
    }
    pos+=len*3;
    const offsets=new Map(groups.map(([a,,p])=>[p,a]));
    for(let i=0;i<n;i++){
      const color=tri[84+n*50+i],row=offsets.get(color);
      assert(Number.isInteger(row));
      for(let c=0;c<3;c++){
        const j=indices[row+c];
        for(let a=0;a<3;a++)assert.equal(xyz[j*3+a],tri.readUInt32LE(96+i*50+c*12+a*4));
      }
      offsets.set(color,row+3);
    }
    for(const [from,num,tint] of groups)assert.equal(offsets.get(tint),from+num);
    sum+=n;
  }
  assert.equal(sum,1064170);
  assert.equal(pos,data.length);
  console.log('Desk: all',sum,'face positions and colors match');
}
