// Display meshes only. For the tower, include component labels and sampled animation.
import {createRequire} from 'node:module';
import {gzipSync,gunzipSync} from 'node:zlib';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {records} from './records.mjs';

export function pack(source,scene='') {
  assert(['','Launch','Recovery'].includes(scene));
  const read=createRequire(import.meta.url)(join(source,'Source/Viewer/asset.cjs'));
  const palette=[],byColor=new Map(),blocks=[];
  let sum=0,maxError=0,worstDot=1,triangles=0;
  const write=bytes=>{sum+=bytes.byteLength;blocks.push(bytes)};
  const surfaces=(col,pbr,i)=>{
    const val=[col[i],col[i+1],col[i+2],pbr[i],pbr[i+1],pbr[i+2]],key=val.join('/');
    if(!byColor.has(key)){
      byColor.set(key,palette.length);
      palette.push(val);
    }
    return byColor.get(key);
  };
  function encode(axis,n) {
    const b=Buffer.allocUnsafe(n*2);
    let prev=0;
    for(let i=0;i<n;i++){
      const val=axis(i),d=val-prev;
      b[i]=d;
      b[n+i]=d>>8;
      prev=val;
    }
    write(b);
  }
  function body(name){
    const {g,buffers}=read(name);
    const meshes=g.meshes.map(m=>{
      const {n,k,columns:[pos,norm,col,pbr,ix]}=buffers(m);
      const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x);
      for(let j=0;j<n*3;j++) {
        const d=j%3;
        lo[d]=Math.min(lo[d],pos[j]);
        hi[d]=Math.max(hi[d],pos[j]);
      }
      const step=hi.map((v,j)=>(v-lo[j])/65535||1e-8);
      for(let d=0;d<3;d++)encode(i=>Math.round((pos[i*3+d]-lo[d])/step[d]),n);
      // Octahedral encoding of the normals keeps hard edges per face.
      const octX=new Uint16Array(n),octY=new Uint16Array(n),tint=Buffer.allocUnsafe(n);
      for(let i=0;i<n;i++){
        const j=i*3,x=norm[j],y=norm[j+1],z=norm[j+2];
        const s=1/(Math.abs(x)+Math.abs(y)+Math.abs(z)||1);
        const a=z>=0?x*s:(x<0?-1:1)*(1-Math.abs(y*s));
        const b=z>=0?y*s:(y<0?-1:1)*(1-Math.abs(x*s));
        octX[i]=Math.round((1+a)*2047);
        octY[i]=Math.round((1+b)*2047);
        tint[i]=surfaces(col,pbr,j);
      }
      encode(i=>octX[i],n);encode(i=>octY[i],n);
      write(tint);
      let next=0,off=0;
      const b=Buffer.allocUnsafe(k*4);
      for(let i=0;i<k;i++){
        let diff=next-ix[i];
        if(diff<0)throw new Error('Unexpected index order');
        if(!diff)next++;
        while(diff>=128){b[off++]=128|(diff&127);diff>>>=7}
        b[off++]=diff;
      }
      assert.equal(next,n);
      write(b.subarray(0,off));
      return [n,k,lo,step];
    });
    const nodes=g.nodes.map(({name,mesh,children,translation,rotation,scale,matrix,extras={}})=>{
      const {component,side,engine_index,fore,rest_m,lift_m}=extras;
      return {cover:/apron|shroud/i.test(name)?true:undefined,mesh,children,translation,rotation,scale,matrix,component,side,engine_index,fore,rest_m,lift_m};
    });
    const scene=g.scenes[g.scene??0].nodes;
    return {scene,nodes,meshes};
  }
  const name=scene?'Starbase/'+scene:'Starship_F5';
  const vehicle=body(name),sample=scene?{scene:[],nodes:[],meshes:[]}:body('TPS_detail');
  if(scene){
    const {open}=createRequire(import.meta.url)(join(source,'Source/Starbase/assets.cjs'));
    const {curves,json}=open(join(source,name+'.glb'));
    assert.equal(vehicle.nodes.length,json.nodes.length);
    assert.equal(curves.length,scene==='Launch'?11:9);
    for(const [i,obj] of vehicle.nodes.entries())obj.name=json.nodes[i].name;
    for(const {node,prop,data,frames} of curves){
      assert.equal(frames.length,240);
      assert(['translation','rotation','scale'].includes(prop));
      assert.equal(data.length,frames.length*(prop==='rotation'?4:3));
      assert(data.every(Number.isFinite));
      (vehicle.nodes[node].anim??={})[prop]=Array.from(data);
    }
  }
  assert(palette.length<256);
  const header=Buffer.from(JSON.stringify({v:1,palette,vehicle,sample}));
  assert(!/file:\/\/|[a-z]:[\\/]Users[\\/]|\.cache\/|archive-proof/i.test(header.toString('utf8')));
  const tag=Buffer.alloc(4);tag.writeUInt32LE(header.length);
  const packed=gzipSync(Buffer.concat([tag,header,...blocks]),{level:9});
  const verified=gunzipSync(packed);
  assert.equal(verified.length,4+header.length+sum);
  const unpacked=records(verified);
  const models=[[name,unpacked.vehicle]];
  if(!scene)models.push(['TPS_detail',unpacked.sample]);
  for(const [file,body] of models){
    const {g,buffers}=read(file);
    assert.equal(g.meshes.length,body.meshes.length);
    for(let i=0;i<body.meshes.length;i++){
      const [p,r,c,a,idx]=buffers(g.meshes[i]).columns;
      const {pos,nrm,tint,surface,indices}=body.meshes[i];
      assert.deepEqual(c,tint);
      assert.deepEqual(a,surface);
      assert.deepEqual(indices,idx);
      for(let j=0;j<p.length;j+=3){
        const error=Math.hypot(p[j]-pos[j],p[j+1]-pos[j+1],p[j+2]-pos[j+2]);
        maxError=Math.max(error,maxError);
        const scale=Math.hypot(r[j],r[j+1],r[j+2])||1;
        if(scale>1)worstDot=Math.min(worstDot,(nrm[j]*r[j]+nrm[j+1]*r[j+1]+nrm[j+2]*r[j+2])/scale);
      }
    }
    const count=body.nodes.reduce((s,n)=>s+(n.mesh!=null?body.meshes[n.mesh].indices.length/3:0),0);
    if(file==='Starship_F5')assert.equal(count,2098809);
    console.log(file,g.meshes.length,'meshes',count,'triangles');triangles+=count;
  }
  console.log('Mesh payload',sum,packed.length,palette.length,'surfaces','max position error (mm)',maxError*1000,'min cosine',worstDot);
  assert(maxError<(scene ? .002 : .001) && worstDot>.99998);
  return packed;
}
