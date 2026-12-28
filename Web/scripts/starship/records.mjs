// Shared by the browser and the build-time round-trip test.
export function records(data){
  const d=new DataView(data.buffer,data.byteOffset,data.byteLength);
  let cursor=4+d.getUint32(0,true);
  const spec=JSON.parse(new TextDecoder().decode(data.subarray(4,cursor)));
  if(spec.v!==1)throw new Error('Format');
  const read=(n,put)=>{
    let val=0;
    for(let i=0;i<n;i++){
      val=(val+data[cursor+i]+(data[cursor+n+i]<<8))&65535;
      put(i,val);
    }
    cursor+=n*2;
  };
  const mesh=([n,k,lo,step])=>{
    const pos=new Float32Array(n*3),nrm=new Float32Array(n*3);
    const tint=new Uint8Array(n*3),surface=new Uint8Array(n*3);
    const indices=new (n>65534?Uint32Array:Uint16Array)(k);
    for(let dim=0;dim<3;dim++) read(n,(i,val)=>pos[3*i+dim]=lo[dim]+val*step[dim]);
    read(n,(i,val)=>nrm[3*i]=val/2047-1);
    read(n,(i,val)=>{
      const j=i*3;
      let x=nrm[j],y=val/2047-1;
      const z=1-Math.abs(x)-Math.abs(y);
      if(z<0){x+=x>=0?z:-z;y+=y>=0?z:-z}
      const s=1/Math.sqrt(x*x+y*y+z*z);
      nrm[j]=x*s;nrm[j+1]=y*s;nrm[j+2]=z*s;
    });
    for(let i=0;i<n;i++){
      const j=i*3,col=spec.palette[data[cursor++]];
      tint[j]=col[0];tint[j+1]=col[1];tint[j+2]=col[2];
      surface[j]=col[3];surface[j+1]=col[4];surface[j+2]=col[5];
    }
    let next=0;
    for(let i=0;i<k;i++){
      let delta=0,shift=0,b;
      do{
        if(shift>28)throw new Error('Bad mesh');
        b=data[cursor++];delta+=(b&127)<<shift;shift+=7;
      }while(b&128);
      indices[i]=next-delta;
      if(!delta)next++;
    }
    if(next!==n)throw new Error('Index count');
    return {pos,nrm,tint,surface,indices};
  };
  for(const part of [spec.vehicle,spec.sample]) part.meshes=part.meshes.map(mesh);
  if(data.length!==cursor)throw new Error('Mesh length');
  return spec;
}
