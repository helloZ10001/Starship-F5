/* Triangle / horizontal plane intersection. All source coordinates are
   the original float32 positions. Matrix math and intersections use doubles.
   The scene is static, so local orientation and axial bins can be reused. */
'use strict';
function unpack(buf,counts){
    const [n,k]=counts,I=n>65534?Uint32Array:Uint16Array;
    const points=new Float32Array(3*n),faces=new I(k);
    let offset=0;
    for(const a of [points,faces]){
        const stride=a.BYTES_PER_ELEMENT*(a===points?3:1),out=new Uint8Array(a.buffer);
        for(let j=0;j<stride;j++)for(let i=j;i<out.length;i+=stride)out[i]=buf[offset++];
    }
    if(offset!==buf.length||faces.length%3)throw Error('Invalid geometry data');
    return {points,faces,axial:new Map()};
}
function levels(mesh,M){
    const key=M[1]+'/'+M[5]+'/'+M[9],ready=mesh.axial.get(key);
    if(ready)return ready;
    const {points,faces}=mesh;
    const n=points.length/3,k=faces.length;
    const z=new Float64Array(n);
    let low=Infinity,high=-Infinity;
    for(let i=0,t=0;i<n;i++,t+=3){
        const h=points[t]*M[1]+points[t+1]*M[5]+points[t+2]*M[9];
        z[i]=h;if(h>high)high=h;if(h<low)low=h;
    }
    const count=Math.min(128,Math.max(1,Math.ceil(k/2200)));
    const rate=high>low?count/(high-low):0;
    let cut,idx;
    if(count>1){
        const lo=new Uint8Array(k/3),hi=new Uint8Array(k/3);
        const totals=new Uint32Array(count+1);
        // A face spanning many bins is kept once in a separate long-face list.
        for(let j=0,i=0;i<k;i+=3,j++){
            const a=z[faces[i]],b=z[faces[i+1]],c=z[faces[i+2]];
            let u=Math.min(count-1,Math.floor((Math.min(a,b,c)-low)*rate));
            let v=Math.min(count-1,Math.floor((Math.max(a,b,c)-low)*rate));
            if(v-u>=4)u=v=count;
            lo[j]=u;hi[j]=v;
            for(let l=u;l<=v;l++)totals[l]++;
        }
        cut=new Uint32Array(count+2);
        for(let j=0;j<=count;j++)cut[j+1]=cut[j]+totals[j];
        idx=new Uint32Array(cut[count+1]);
        const heads=cut.slice();
        for(let j=0;j<lo.length;j++)for(let l=lo[j];l<=hi[j];l++)idx[heads[l]++]=j*3;
    }
    const item={z,low,high,count,rate,cut,idx};
    mesh.axial.set(key,item);
    return item;
}
function vertical(p){return p.mat[13]+(p.stage==='S30'?71:p.stage==='HSR'?69:0)}
function intersect(part,mesh,height,tile,emit){
    const M=part.mat,h=height-vertical(part),{points,faces}=mesh;
    const {z,low,high,count,rate,cut,idx}=levels(mesh,M);
    if(h<low||h>=high)return;
    // The lower edge is inclusive and the upper edge exclusive. Ignore
    // coplanar facets and tangencies that collapse to a single point.
    let n=0;
    function segment(i){
        let ia=faces[i],ib=faces[i+1],ic=faces[i+2];
        let a=z[ia],b=z[ib],c=z[ic];
        const q=a>h,r=b>h,s=c>h;
        if(q===r&&q===s)return;
        if(q===r){const tmp=ia;ia=ic;ic=tmp;const w=a;a=c;c=w}
        else if(q===s){const tmp=ia;ia=ib;ib=tmp;const w=a;a=b;b=w}
        const u=(h-a)/(b-a),v=(h-a)/(c-a);
        const ta=ia*3,tb=ib*3,tc=ic*3;
        const x=points[ta],y=points[ta+1],z0=points[ta+2];
        const x1=x+(points[tb]-x)*u,y1=y+(points[tb+1]-y)*u,z1=z0+(points[tb+2]-z0)*u;
        const x2=x+(points[tc]-x)*v,y2=y+(points[tc+1]-y)*v,z2=z0+(points[tc+2]-z0)*v;
        // Blender +X is glTF +X, +Y is glTF -Z. Look along -Z from the nose.
        const ax=M[0]*x1+M[4]*y1+M[8]*z1+M[12],ay=-(M[2]*x1+M[6]*y1+M[10]*z1+M[14]);
        const bx=M[0]*x2+M[4]*y2+M[8]*z2+M[12],by=-(M[2]*x2+M[6]*y2+M[10]*z2+M[14]);
        if(Math.abs(ax-bx)+Math.abs(ay-by)<1e-10)return;
        emit(ax,ay,bx,by,tile?tile[ia]:0);n++;
    }
    if(!idx)for(let i=0;i<faces.length;i+=3)segment(i);
    else{
        const bin=Math.min(count-1,Math.max(0,Math.floor((h-low)*rate)));
        for(let j=cut[bin];j<cut[bin+1];j++)segment(idx[j]);
        for(let j=cut[count];j<cut[count+1];j++)segment(idx[j]);
    }
    return n;
}
if(typeof module!=='undefined')module.exports={unpack,levels,vertical,intersect};
