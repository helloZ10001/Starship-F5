// Web assembly uses indexed display meshes only, and flat face shading.
// It carries no source mesh files, printer archives or downloadable plates.
async function readDisplay(){
  const response=await fetch(__FILE__);
  if(!response.ok||!response.body)throw Error('Model not available');
  const bin=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  let offset=4;
  const size=new DataView(bin).getUint32(0,true);
  if(!size||size>200000)throw Error('Bad header');
  const manifest=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,offset,size)));
  offset+=size;
  for(const p of list){
    const spec=manifest[p.id-1];
    if(p.n!==spec.n||spec.key!==p.key)throw Error('Wrong part');
    const {vertices:v,groups}=spec;
    const xyz=new Float32Array(3*v),bits=new Uint32Array(xyz.buffer);
    for(let axis=0;axis<3;axis++){
      const src=new Uint8Array(bin,offset,4*v);offset+=4*v;
      let q=0;
      for(let k=0;k<v;k++){
        q^=src[k]|(src[k+v]<<8)|(src[k+v*2]<<16)|(src[k+v*3]<<24);
        bits[k*3+axis]=q;
      }
    }
    const count=3*spec.n;
    const indices=v<=65534?new Uint16Array(count):new Uint32Array(count);
    const src=new Uint8Array(bin,offset,count*3);offset+=count*3;
    let prev=0;
    for(let k=0;k<count;k++){
      prev=(prev+src[k]+(src[k+count]<<8)+(src[k+2*count]<<16))&0xffffff;
      if(prev>=v)throw Error('Invalid index');
      indices[k]=prev;
    }
    const geom=new T.BufferGeometry();
    geom.setAttribute('position',new T.BufferAttribute(xyz,3));
    geom.setIndex(new T.BufferAttribute(indices,1));
    for(const [start,number,tint] of groups)geom.addGroup(start,number,tint);
    geom.computeBoundingBox();geom.computeBoundingSphere();
    p.geom=geom;
    $('progress').value=p.id;
    if(p.n>50000)await next();
  }
  if(offset!==bin.byteLength)throw Error('Trailing geometry');
}
function orient(){
  const id=location.hash.slice(1);
  if(id==='fit'){switchTo(1);return}
  if(id==='plates'){bed=0;switchTo(2);return}
  switchTo(0);
  if(id==='stack'||id==='back'){progress(0);pause();recenter()}
  if(id==='back'){camera.position.copy(controls.target).add(angle(161,12));controls.update()}
  const match=/^part=(0[1-9]|1[01])$/.exec(id);
  if(match){select(list[Number(match[1])-1]);inspect()}
}
