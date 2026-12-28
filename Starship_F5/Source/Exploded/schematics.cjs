// Line-and-tone thumbnails are rendered directly from the same evaluated faces.
// This small Z buffer is used at build time only. All measurements are in metres.
'use strict';
const zlib=require('node:zlib'), assert=require('node:assert/strict');
const table=Array.from({length:256},(_,i)=>{
    for(let b=0;b<8;b++)i=(i>>>1)^((i&1)?0xedb88320:0);
    return i>>>0;
});
function png(w,h,pixels){
    const chunk=(tag,buf)=>{
        const block=Buffer.alloc(buf.length+12);
        block.writeUInt32BE(buf.length,0);block.write(tag,4,'ascii');buf.copy(block,8);
        let c=0xffffffff;
        for(let i=4;i<block.length-4;i++)c=(c>>>8)^table[(c^block[i])&255];
        block.writeUInt32BE((c^0xffffffff)>>>0,block.length-4);
        return block;
    };
    const hdr=Buffer.alloc(13);
    hdr.writeUInt32BE(w,0);hdr.writeUInt32BE(h,4);hdr[8]=8;hdr[9]=6;
    return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),
        chunk('IDAT',zlib.deflateSync(pixels,{level:9})),chunk('IEND',Buffer.alloc(0))]);
}
function decode(zip,n,k){
    // The first twelve streams are the raw bytes of x, y and z. The last
    // streams are indices, with vertex paint, normals and surface in between.
    const raw=zlib.gunzipSync(zip),b=n>65534?4:2;
    assert.equal(raw.length,24*n+b*k);
    function plane(at,N,stride){
        const out=Buffer.allocUnsafe(N*stride);
        for(let i=0;i<stride;i++)for(let j=i;j<out.length;j+=stride)out[j]=raw[at++];
        return out;
    }
    const p=plane(0,n,12),ix=plane(n*24,k,b);
    return {xyz:new Float32Array(p.buffer,p.byteOffset,3*n),
        idx:b===4?new Uint32Array(ix.buffer,ix.byteOffset,k):new Uint16Array(ix.buffer,ix.byteOffset,k)};
}
const initial=()=>[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];
function project(coords,e,box=initial(),keep=false){
    const out=keep?new Float32Array(coords.length):null;
    let [x0,y0,z0,x1,y1,z1]=box;
    for(let j=0;j<coords.length;j+=3){
        const a=coords[j],b=coords[j+1],c=coords[j+2];
        const x=e[0]*a+e[4]*b+e[8]*c+e[12],y=e[1]*a+e[5]*b+e[9]*c+e[13],z=e[2]*a+e[6]*b+e[10]*c+e[14];
        if(out){out[j]=x;out[j+1]=y;out[j+2]=z}
        if(x<x0)x0=x;if(y<y0)y0=y;if(z<z0)z0=z;
        if(x>x1)x1=x;if(y>y1)y1=y;if(z>z1)z1=z;
    }
    box.splice(0,6,x0,y0,z0,x1,y1,z1);
    return out;
}
function miniature(items,box){
    const w=528,h=462,K=3;
    const zbuffer=new Float32Array(w*h).fill(-1e5),luma=new Float32Array(w*h);
    const s=.932*Math.min(w/(box[3]-box[0]),h/(box[4]-box[1]));
    const tx=.5*(w-1-s*(box[3]+box[0])),ty=.5*(h-1+s*(box[4]+box[1]));
    for(const [v,idx] of items){
        for(let j=0;j<v.length;j+=3){
            v[j]=v[j]*s+tx;v[j+1]=ty-v[j+1]*s;v[j+2]*=s;
        }
        for(let i=0;i<idx.length;i+=3){
            const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;
            const px=v[a],py=v[a+1],pz=v[a+2],qx=v[b],qy=v[b+1],rx=v[c],ry=v[c+1];
            const x0=Math.ceil(Math.min(px,qx,rx)),y0=Math.ceil(Math.min(py,qy,ry));
            const x1=Math.floor(Math.max(px,qx,rx)),y1=Math.floor(Math.max(py,qy,ry));
            if(x1<x0||y1<y0)continue;
            const bx=qx-px,by=qy-py,bz=v[b+2]-pz,cx=rx-px,cy=ry-py,cz=v[c+2]-pz;
            const det=bx*cy-cx*by;
            if(Math.abs(det)<1e-6)continue;
            const du=cy/det,dv=-by/det,dx=(bz*cy-cz*by)/det,dy=(cz*bx-bz*cx)/det;
            const value=(.56*dx+.68*dy+.54)/Math.sqrt(1+dx*dx+dy*dy);
            for(let y=y0;y<=y1;y++){
                let u=(x0-px)*du-(y-py)*cx/det, t=(x0-px)*dv+(y-py)*bx/det, at=y*w+x0;
                for(let x=x0;x<=x1;x++,at++,u+=du,t+=dv){
                    if(u<-.00001||t<-.00001||u+t>1.00001)continue;
                    const z=pz+bz*u+cz*t;
                    if(z>zbuffer[at]){zbuffer[at]=z;luma[at]=value}
                }
            }
        }
    }
    const rows=Buffer.alloc((w/K*4+1)*h/K),steps=[-5,5,-w*5,w*5,-3*w-3,3*w+3,-3*w+3,3*w-3];
    let dest=0;
    for(let y=0;y<h;y+=K){
        dest++;
        for(let x=0;x<w;x+=K){
            let weight=0,light=0;
            for(let yy=y;yy<y+K;yy++)for(let xx=x;xx<x+K;xx++){
                const j=w*yy+xx,z=zbuffer[j],n=luma[j];
                if(z<-9e4)continue;
                let front=0,occluded=0,edge=0;
                for(const d of steps){
                    const dz=z-zbuffer[j+d];
                    if(dz>9)front++;if(dz<-9)occluded++;
                    edge=Math.max(edge,Math.abs(n-luma[j+d]));
                }
                const alpha=front?1:.83;
                const shade=front?.985:Math.min(.95,.40+.28*n+.21*edge-.036*occluded);
                weight+=alpha;
                light+=alpha*shade;
            }
            const t=light/(weight||1);
            rows[dest++]=Math.min(255,11+t*210);
            rows[dest++]=Math.min(255,34+t*209);
            rows[dest++]=Math.min(255,58+t*202);
            rows[dest++]=Math.round(255*weight/(K*K));
        }
    }
    return 'data:image/png;base64,'+png(w/K,h/K,rows).toString('base64');
}

function annotate(T,studies,partsById,blocks){
    const mat=()=>new T.Matrix4(),rot=mat().makeRotationX(Math.PI/2);
    const datum={B12:0,HSR:69,S30:71};
    let largest=0;
    for(const d of studies){
        const q=new T.Quaternion(...d.basis.slice(1),d.basis[0]).normalize();
        const basis=mat().makeRotationFromQuaternion(q).transpose();
        const icon=mat().copy(basis);
        // More frontal view for both engine beds. Keep their nozzles distinct.
        if(d.n===3||d.n===4)icon.makeRotationX(-Math.PI+.46);
        const all=[],box=initial(),projected={};
        for(const g of d.groups)for(const c of g.carriers)for(const id of c.ids){
            const p=partsById.get(id),b=blocks.get(p.block);
            const world=mat().makeTranslation(0,0,datum[p.stage]).multiply(rot).multiply(mat().fromArray(p.mat));
            const pb=initial();project(b.xyz,world.elements,pb);
            const err=Math.max(...pb.map((v,i)=>Math.abs(v-p.bounds[i])));
            largest=Math.max(largest,err);
            assert.ok(err<.000002,p.id+' registration error '+err);
            const local=mat().makeTranslation(...d.base.map(v=>-v)).multiply(world);
            const extent=initial();
            project(b.xyz,mat().multiplyMatrices(basis,local).elements,extent);
            projected[id]=extent.map(v=>+v.toFixed(6));
            all.push([project(b.xyz,mat().multiplyMatrices(icon,local).elements,box,true),b.idx]);
        }
        d.extents=projected;d.thumb=miniature(all,box);
        console.log(d.code,d.title,d.objects,d.triangles,'thumbnail',d.thumb.length);
    }
    console.log('Largest rounded source bound difference:',(1e6*largest).toFixed(3),'um');
}
module.exports={decode,annotate};
