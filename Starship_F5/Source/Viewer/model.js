import * as T from 'three';

const $=id=>document.getElementById(id), tau=2*Math.PI;
export function randomSource(seed){
    return ()=>{ seed=(1664525*seed+1013904223)>>>0; return seed/4294967296 }
}
export async function unzip(id){
    const node=$(id),str=node.textContent.trim(),chunks=[];
    for(let i=0;i<str.length;i+=524288){
        const data=atob(str.slice(i,i+524288));
        const piece=new Uint8Array(data.length);
        for(let j=0;j<data.length;j++)piece[j]=data.charCodeAt(j);
        chunks.push(piece);
    }
    const stream=new Blob(chunks).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).arrayBuffer();
}
export async function model(id,material){
    const bytes=await unzip(id);
    const base=new DataView(bytes).getUint32(0,true);
    const spec=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,4,base-4)));
    const meshes=spec.meshes.map(([n,k,p,r,c,v,x,tiles])=>{
        const geo=new T.BufferGeometry();
        geo.setAttribute('position',new T.BufferAttribute(new Float32Array(bytes,base+p,n*3),3));
        geo.setAttribute('normal',new T.BufferAttribute(new Int16Array(bytes,base+r,n*3),3,true));
        geo.setAttribute('aTint',new T.BufferAttribute(new Uint8Array(bytes,base+c,n*3),3,true));
        geo.setAttribute('aSurface',new T.BufferAttribute(new Uint8Array(bytes,base+v,n*3),3,true));
        const Ix=n>65534?Uint32Array:Uint16Array;
        geo.setIndex(new T.BufferAttribute(new Ix(bytes,base+x,k),1));
        if(tiles!=null)geo.userData.tileIds=new Uint16Array(bytes,base+tiles,n);
        geo.computeBoundingSphere();
        return geo;
    });
    const objects=spec.nodes.map(node=>{
        const ob=node.mesh!==undefined ? new T.Mesh(meshes[node.mesh],material) : new T.Group();
        ob.name=node.name||'';
        ob.userData={...node.extras};
        if(node.translation)ob.position.fromArray(node.translation);
        if(node.rotation)ob.quaternion.fromArray(node.rotation);
        if(node.scale)ob.scale.fromArray(node.scale);
        if(node.matrix)new T.Matrix4().fromArray(node.matrix).decompose(ob.position,ob.quaternion,ob.scale);
        return ob;
    });
    spec.nodes.forEach((n,i)=>n.children?.forEach(j=>objects[i].add(objects[j])));
    const root=new T.Group();spec.root.forEach(i=>root.add(objects[i]));
    const by=(key)=>objects.filter(o=>o.userData.component===key);
    root.updateMatrixWorld(true);
    return {root,objects,by};
}
function grainTexture(){
    const n=512,bytes=new Uint8Array(n*n*4),rand=randomSource(194);
    for(let i=0;i<bytes.length;i++)bytes[i]=rand()*256;
    const t=new T.DataTexture(bytes,n,n,T.RGBAFormat,T.UnsignedByteType);
    t.minFilter=T.LinearMipMapLinearFilter;t.magFilter=T.LinearFilter;
    t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.needsUpdate=true;
    return t;
}
let sharedGrain;
export function paint(slice=new T.Vector4(0,0,0,100),study=0){
    const m=new T.MeshStandardMaterial({color:0xffffff,roughness:1,metalness:1,side:T.DoubleSide});
    const grain=sharedGrain??=grainTexture();
    const cross={value:slice};
    m.userData.slice=slice;
    m.onBeforeCompile=s=>{
        s.uniforms.inspection={value:study};s.uniforms.grainMap={value:grain};s.uniforms.cut=cross;
        const vary=`varying vec3 vPaint, vFinish, vPart, vWorld, vAxis;varying float vInside;`;
        s.vertexShader=`attribute vec3 aTint, aSurface;
        ${vary}
        `+s.vertexShader.replace('#include <begin_vertex>',`
          #include <begin_vertex>
          vPaint=pow(aTint,vec3(2.2));
          vFinish=aSurface;
          vPart=position;
          vInside=step(dot(position.xz,normal.xz),-.001);
          vWorld=(modelMatrix*vec4(position,1.0)).xyz;
          vAxis=(modelViewMatrix*vec4(0,1,0,0)).xyz;
        `);
        s.fragmentShader=`uniform sampler2D grainMap;
        uniform vec4 cut;
        uniform float inspection;
        ${vary}
        `+s.fragmentShader.replace('#include <color_fragment>',`
            if(dot(cut.xyz,vWorld)>cut.w) discard;
            float code=floor(vFinish.z*255.+0.5);
            float mRough=max(.115,vFinish.x);
            float mMetal=vFinish.y;
            vec3 dye=vPaint;
            float ripple=0.;
            // The tank courses, rolled cone and small folded panels each have their own finish.
            if(code<8.5){
                float theta=atan(vPart.x,vPart.z);
                vec2 pos=vec2(theta*4.5,vPart.y);
                vec4 rolling=texture2D(grainMap,pos*vec2(.0074,.010))-.5;
                vec4 brushing=texture2D(grainMap,pos*vec2(.008,.289))-.5;
                vec4 stains=texture2D(grainMap,pos*vec2(.035,.0036))-.5;
                dye*=1.+.095*stains.g+.055*rolling.x;
                mRough=clamp(mRough-.033+.074*stains.r+.074*brushing.r+.052*rolling.a,.16,.54);
                ripple=.019*rolling.y+.021*stains.z+.012*brushing.g;
                if(code<4.5){
                    vec2 st=vec2(theta*(96./6.28318531),vPart.y*9.84);
                    vec2 cell=abs(fract(st)-vec2(.5));
                    float dw=length(vec2((cell.x-.117)*17.,cell.y*5.9));
                    float intensity=(1.-smoothstep(.5,1.15,dw))*(1.-smoothstep(.34,1.38,fwidth(st.y)));
                    dye=mix(dye,vec3(.235,.142,.094),intensity*.62);
                    mRough+=.142*intensity;
                    ripple+=.012*intensity;
                }
            } else if (code==21. || code==23. || code==22. || code==20.){
                vec2 uv=vPart.xy+vPart.z*vec2(-.493,.751);
                float pits=texture2D(grainMap,uv*.052).r-.5;
                mRough=mRough+.095+pits*.06;
                dye*=.85+.24*pits;
            } else if(code>=28. && code<=33. || code==55.){
                float phi=atan(vPart.z,vPart.x);
                float stripes=texture2D(grainMap,vec2(phi*.033,vPart.y*.444)).g-.5;
                dye*=1.+.24*stripes;
                mRough+=stripes*.082;
                if(vInside>.5&&(code==29.||code==30.||code==31.||code==36.))mRough=max(.58,mRough);
            } else if(code==56.){
                vec2 p=vPart.xz*209.;
                vec2 f=abs(fract(p)-.5);
                dye*=1.-.29*(1.-smoothstep(.02,.087,min(f.x,f.y)))*(1.-smoothstep(.14,.73,length(fwidth(p))));
            }
            // A narrow ochre edge marks the actual moving cut.
            float dCut=cut.w-dot(cut.xyz,vWorld);
            float band=inspection>0.?clamp(fwidth(dCut)*1.3,.00015,.035):clamp(fwidth(dCut)*1.15,.012,.105);
            float cutInk=1.-smoothstep(band*.20,band,dCut);
            dye=mix(dye,vec3(.984,.451,.106),cutInk);
            mMetal*=1.-.74*cutInk;
            mRough=mix(mRough,.44,cutInk);
            diffuseColor.rgb=dye;
        `).replace('#include <metalnessmap_fragment>',`
            #include <metalnessmap_fragment>
            metalnessFactor=mMetal;
        `).replace('#include <roughnessmap_fragment>',`
            #include <roughnessmap_fragment>
            roughnessFactor=mRough;
        `).replace('#include <normal_fragment_maps>',`
            #include <normal_fragment_maps>
            if(abs(ripple)>.0001)normal=normalize(normal+ripple*vAxis+.529*ripple*cross(vAxis,normal));
        `).replace('#include <opaque_fragment>',`
            // Deep recesses and the inside of both kinds of open bell receive less sky.
            if(vInside>.5&&(code==29.||code==30.||code==31.||code==36.||code==33.)&&vPart.y<2.67) {
                float rBell=length(vPart.xz);
                float heat=1.-smoothstep(.035,1.24,vPart.y/(rBell>.63?1.63:1.));
                outgoingLight=outgoingLight*mix(vec3(.045,.041,.04),vec3(.226,.169,.125),heat)
                              +vec3(.027,.012,.006)*heat;
            }
            if(code==52.||code==16.)outgoingLight*=.061;
            if(code==46.||code==45.||code==15.)outgoingLight*=.60;
            if(code==43.)outgoingLight=.74*outgoingLight+vec3(.006,.009,.013);
            if(code==50.)outgoingLight*=.55;
            if(code==21.||code==23.||code==22.)outgoingLight*=.73;
            if(!gl_FrontFacing)outgoingLight*=.58;
            if(inspection>.5){
                // Soft raking fill reveals the thin edge webs and dark ceramic glaze.
                float rim=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),2.);
                float fill=.5+.5*dot(normal,normalize(vec3(.28,.64,.88)));
                outgoingLight=outgoingLight*1.08+vec3(.35,.48,.65)*(.016+.029*rim+.041*fill);
                if(inspection==2.){
                    outgoingLight=vec3(1.,.315,.034)*(.77+.92*fill)+vec3(.39,.28,.12)*rim+min(outgoingLight*.22,vec3(.23));
                }else if(inspection==3.){
                    outgoingLight=vec3(.23,.39,.61)*(.32+.48*fill+.45*rim)+vec3(.17*cutInk);
                }
            }
            #include <opaque_fragment>
        `);
    };
    return m;
}
function lightbox(){
    // Procedural reflection stage, in linear radiance. No network HDR map.
    const w=768,h=384,p=new Float32Array(w*h*4);
    const a=[.025,.042,.073],b=[.17,.211,.285],c=[.72,.865,1.13],warm=[3.85,3.32,2.94],white=[5.8,6.13,6.43];
    const keys=[[0,b],[.035,c],[.060,[2.0,2.21,2.83]],[.086,a],[.137,a],[.156,warm],[.212,[1.36,1.31,1.28]],[.232,b],[.274,a],[.312,[.52,.66,.94]],[.341,a],[.38,b],[.403,white],[.461,c],[.484,a],[.54,b],[.592,[.47,.57,.70]],[.635,a],[.661,[2.,2.72,3.67]],[.705,a],[.773,b],[.791,[1.23,1.31,1.49]],[.842,a],[.892,b],[.918,[3.5,3.21,2.94]],[.946,a],[1,b]];
    for(let x=0;x<w;x++){
        const t=(x+.5)/w,phi=(t-.5)*tau;
        let u=(.5+Math.atan2(Math.cos(phi),-Math.sin(phi))/tau+1)%1;
        let idx=1;while(keys[idx][0]<u)idx++;
        const [u1,c1]=keys[idx-1],[u2,c2]=keys[idx];
        let f=(u-u1)/(u2-u1);f=f*f*(3-2*f);
        for(let y=0;y<h;y++){
            const v=Math.sin(Math.PI*((y+.5)/h-.5));
            let off=(y*w+x)*4;
            const attenuation=1-(v>0?.43:.69)*Math.abs(v)**1.46;
            for(let k=0;k<3;k++)p[off+k]=((1-f)*c1[k]+f*c2[k])*attenuation;
            p[off+3]=1;
        }
    }
    const map=new T.DataTexture(p,w,h,T.RGBAFormat,T.FloatType);
    map.mapping=T.EquirectangularReflectionMapping;map.colorSpace=T.LinearSRGBColorSpace;
    map.needsUpdate=true;
    return map;
}
export function lights(renderer,scene){
    const gen=new T.PMREMGenerator(renderer),tex=lightbox();
    const env=gen.fromEquirectangular(tex);scene.environment=env.texture;scene.environmentIntensity=.735;
    tex.dispose();gen.dispose();
    const key=(loc,col,power)=>{const l=new T.DirectionalLight(col,power);l.position.fromArray(loc);scene.add(l)};
    key([-5,6,8],0xffefdd,2.05);
    key([4,5,-3],0xd5e8ff,1.46);
    key([-3,-4,-1],0xffe3cd,.71);
    scene.add(new T.HemisphereLight(0xe0f1ff,0xb9c8db,.5));
    return env;
}
