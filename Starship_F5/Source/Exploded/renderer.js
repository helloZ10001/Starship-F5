import * as T from 'three';
import {paint,lights} from '../Viewer/model.js';
import {geometryFor} from '../Viewer/library.js';
import {flatLens} from './lens.js';
import {mountMatrix,guidesFor,reflected,offsets,clamp} from './mechanics.mjs';

const V=T.Vector3,Q=T.Quaternion;
const X=new V(1,0,0),Y=new V(0,1,0),Z=new V(0,0,1);
const UP=new Q().setFromAxisAngle(X,-Math.PI/2);
const up=v=>new V(v[0],v[2],-v[1]);
const tick=()=>new Promise(resolve=>requestAnimationFrame(resolve));
function nativeRotation(d){
    return new Q(...d.basis.slice(1),d.basis[0]).normalize().premultiply(UP);
}
function guideMesh(d){
    const lines=guidesFor(T,d);
    const span=lines.reduce((n,l)=>n+l.n,0);
    const pos=new T.BufferAttribute(new Float32Array(span*6),3).setUsage(T.DynamicDrawUsage);
    const geom=new T.BufferGeometry().setAttribute('position',pos);
    const pen=new T.LineBasicMaterial({color:0xffbb72,transparent:true,opacity:.94,depthWrite:false});
    const model=new T.LineSegments(geom,pen);
    model.renderOrder=4;model.frustumCulled=false;
    const a=new V(),b=new V(),p=new V();
    function update(t){
        let j=0;
        for(const line of lines){
            a.copy(line.origin).addScaledVector(line.a,t[line.start]);
            b.copy(line.origin).addScaledVector(line.b,t[line.end]);
            for(let i=0;i<line.n;i++){
                p.lerpVectors(a,b,(i+.22)/line.n);pos.setXYZ(j++,p.x,p.y,p.z);
                p.lerpVectors(a,b,(i+.78)/line.n);pos.setXYZ(j++,p.x,p.y,p.z);
            }
        }
        pos.needsUpdate=true;
    }
    return {model,update,dispose(){geom.dispose();pen.dispose()}};
}
function limits(d,m){
    // Local Y-up box in the zero pose. Use the catalogue's exact, evaluated bounds.
    const b=m.p.bounds,origin=up(d.base);
    return new T.Box3(new V(b[0],b[2],-b[4]).sub(origin),new V(b[3],b[5],-b[1]).sub(origin));
}
function corners(b){
    const out=[];
    for(let i=0;i<8;i++)out.push(new V(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z));
    return out;
}
// Match the fifteen-frame smoothing window of the original orthographic camera,
// using the actual width and height available in the browser instead of a 4:3 frame.
function defaultHeights(rig,ratio){
    const rows=[];
    for(let f=1;f<=150;f++){
        const t=offsets(f);
        let left=1e3,bottom=1e3,right=-1e3,top=-1e3;
        for(const r of rig.records){
            const e=r.extent;
            const x=r.projected.x*t[r.delay],y=r.projected.y*t[r.delay];
            left=Math.min(left,e[0]+x);bottom=Math.min(bottom,e[1]+y);
            right=Math.max(right,e[3]+x);top=Math.max(top,e[4]+y);
        }
        rows.push(Math.max((right-left)/ratio,top-bottom));
    }
    return rows.map((v,i)=>{
        let h=0;
        for(let j=-7;j<=7;j++)h+=rows[clamp(0,i+j,149)]*(8-Math.abs(j))/64;
        return Math.max(h,v*.995)*1.126;
    });
}
function setupAxis(axis){
    const s="http://www.w3.org/2000/svg";
    const node=(type,attrib,text)=>{
        const e=document.createElementNS(s,type);
        for(const [k,v] of Object.entries(attrib))e.setAttribute(k,v);
        if(text)e.textContent=text;
        return e;
    };
    const axes=[['X',X,'#f7ae83'],['Y',Z.clone().negate(),'#8dd6bd'],['Z',Y,'#85c5fc']].map(([id,dir,tint])=>{
        const g=node('g',{color:tint});
        const arm=node('line',{x1:0,y1:0}),tip=node('circle',{r:2.5,fill:tint}),caption=node('text',{},id);
        arm.setAttribute('stroke',tint);g.append(arm,tip,caption);axis.append(g);
        return {dir,g,arm,tip,caption};
    });
    const prev=new Q(0,0,0,0);
    return q=>{
        if(prev.equals(q))return;
        prev.copy(q);
        const inv=q.clone().invert();
        for(const a of axes){
            const p=a.dir.clone().applyQuaternion(inv);
            a.arm.setAttribute('x2',p.x*23);a.arm.setAttribute('y2',-p.y*23);
            a.tip.setAttribute('cx',p.x*23);a.tip.setAttribute('cy',-p.y*23);
            a.caption.setAttribute('x',p.x*32);a.caption.setAttribute('y',-p.y*32);
            a.g.style.opacity=Math.abs(p.z)>.984?.16:1;
        }
    };
}
function niceScale(width,height,maxPx){
    const v=height*maxPx/width,k=10**Math.floor(Math.log10(v));
    const s=k*(v/k>=5?5:v/k>=2?2:1);
    return {width:s*width/height,label:s>=1?+(s.toPrecision(2))+' m':+(1000*s).toPrecision(2)+' mm'};
}

export function inspection({view,axis,bar,units,lost}){
    const renderer=new T.WebGLRenderer({alpha:true,antialias:true,stencil:false,
        premultipliedAlpha:true,powerPreference:'high-performance'});
    renderer.setClearColor(0,0);
    renderer.toneMapping=T.AgXToneMapping;
    renderer.toneMappingExposure=1.04;
    const canvas=renderer.domElement;
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost()});
    view.prepend(canvas);
    const scene=new T.Scene();
    const camera=new T.OrthographicCamera(-1,1,1,-1,.01,310);
    lights(renderer,scene);
    const slice=new T.Vector4(0,0,0,1000);
    const normal=paint(slice,1),selected=paint(slice,2),other=paint(slice,3);
    // Keep black liners and warm nozzle interiors legible against graphite.
    // The native highlight shader is shared with the full-vehicle viewer.
    for(const mat of [normal,selected,other]){
        const setup=mat.onBeforeCompile;
        mat.onBeforeCompile=s=>{
            setup(s);
            s.fragmentShader=s.fragmentShader
                .replace('vec3(.35,.48,.65)*(.016+.029*rim+.041*fill)',
                    'vec3(.32,.45,.61)*(.008+.014*rim+.016*fill)')
                .replace('outgoingLight=outgoingLight*1.08','outgoingLight=outgoingLight*.95')
                .replace('vec3(.23,.39,.61)*(.32+.48*fill+.45*rim)',
                    'vec3(.109,.192,.297)*(.21+.50*fill+.63*rim)+outgoingLight*.089')
                .replace('vec3(1.,.315,.034)*(.77+.92*fill)','vec3(.90,.235,.024)*(.42+1.32*fill)')
                .replace('vec3(.027,.012,.006)*heat','vec3(.013,.004,.002)*heat')
                .replace('vec3(.226,.169,.125)','vec3(.15,.107,.084)')
                .replace('vec3(.045,.041,.04)','vec3(.018,.015,.013)')
                .replace('mRough=max(.58,mRough);','mRough=max(.55,mRough);');
        };
    }
    scene.environmentIntensity=.61;
    // The key light follows the visible assembly. The shadow projection
    // depends on the pose and visibility, never on the camera's orbit.
    const key=scene.children.find(o=>o.isDirectionalLight);
    const source=key.position.clone().normalize();
    let shadowFrame=-1;
    const box=new T.Box3(),edge=new T.Box3(),middle=new V();
    renderer.shadowMap.enabled=true;
    renderer.shadowMap.type=T.PCFSoftShadowMap;
    renderer.shadowMap.autoUpdate=false;
    key.castShadow=true;key.intensity=2.92;
    key.shadow.mapSize.setScalar(Math.min(2048,renderer.capabilities.maxTextureSize));
    key.shadow.bias=-.000078;
    scene.add(key.target);
    function relight(){
        const f=reflected(frame);
        if(section&&shadowFrame>=0){key.shadow.intensity=0;return}
        key.shadow.intensity=section?0:.84;
        if(f===shadowFrame)return;
        box.makeEmpty();
        for(const r of rig.records)if(r.mesh.visible){
            edge.copy(r.bounds).translate(r.mount.position);box.union(edge);
        }
        box.getCenter(middle);
        const radius=Math.max(.005,box.getSize(edge.min).length()*.53);
        key.target.position.copy(middle);key.position.copy(middle).addScaledVector(source,radius*2);
        const cam=key.shadow.camera;
        cam.left=cam.bottom=-radius;cam.right=cam.top=radius;
        cam.near=.1*radius;cam.far=3.1*radius;cam.updateProjectionMatrix();
        key.shadow.normalBias=radius*.00049;
        renderer.shadowMap.needsUpdate=true;
        shadowFrame=f;
    }

    let lens=null;
    try{lens=flatLens(renderer)}catch{lens=null}
    const lineUp=setupAxis(axis);
    const orient=new Q(),pan=new T.Vector2(),targets=new T.Box3(),V0=new V(),pos=new V();
    let ratio=1,zoom=1,width=10,height=10,usable=10,shift=0,quality=-1;
    const cutControls=view.querySelector("#cutBar"),selection=view.querySelector("#choose");
    let focus=null,rig=null,currentJob=0,frame=150,iso=null,clipMode=0;
    let resetAngle=true,scale=1,fullHeight=1,held=null;
    let showLines=true,section=false,depth=.42;
    let highlights=new Set();
    const off=new Set();
    const ray=new T.Raycaster();
    function metrics(){
        const w=view.clientWidth,h=view.clientHeight;
        if(w*h<1)return;
        const top=cutControls.hidden?0:Math.min(h*.23,cutControls.offsetTop+cutControls.offsetHeight);
        const bottom=selection.hidden?0:Math.min(h*.21,h-selection.offsetTop);
        const interior=h-top-bottom;
        shift=(top-bottom)*.5/h;
        if(w!==width||h!==height||interior!==usable){
            width=w;height=h;usable=interior;ratio=width/usable;held=null;
            if(rig)rig.heights=defaultHeights(rig,ratio);
            quality=-1;
        }
    }
    function release(){
        if(!rig)return;
        scene.remove(rig.root,rig.pen.model);rig.pen.dispose();
        for(const geom of rig.shapes.values())geom.dispose();
        rig=null;
    }
    async function load(d,progress){
        const job=++currentJob;
        release();
        const ids=[...new Set(d.items.map(x=>x.p.block))],shapes=new Map();
        for(let i=0;i<ids.length;i+=6){
            if(job!==currentJob)return false;
            await Promise.all(ids.slice(i,i+6).map(async id=>shapes.set(id,await geometryFor(id))));
            progress(Math.min(i+6,ids.length),ids.length);
            if(i+6<ids.length)await tick();
        }
        if(job!==currentJob)return false;
        const root=new T.Group(),pen=guideMesh(d),records=[];
        const q=nativeRotation(d),inverse=q.clone().invert();
        for(const group of d.groups){
            const parent=new T.Group();root.add(parent);
            for(const c of group.carriers){
                const mount=new T.Group(),delta=up(c.delta);parent.add(mount);
                const projected=delta.clone().applyQuaternion(inverse);
                for(const m of c.items){
                    const p=m.p,mesh=new T.Mesh(shapes.get(p.block),normal);
                    mesh.castShadow=mesh.receiveShadow=true;
                    mesh.name=p.id;mesh.userData.item=m;mesh.matrixAutoUpdate=false;
                    mesh.matrix.copy(mountMatrix(T,d,p));mount.add(mesh);
                    const bounds=limits(d,m);
                    records.push({mount,mesh,m,delta,delay:group.delay,projected,
                        extent:d.extents[m.num],bounds,corners:corners(bounds)});
                }
            }
        }
        scene.add(root,pen.model);
        rig={d,shapes,records,root,pen,q,heights:defaultHeights({d,records},ratio)};
        showLines=true;section=false;depth=.42;clipMode=0;highlights.clear();off.clear();iso=null;
        home();mark(null,null,off);
        return true;
    }
    function home(){
        if(!rig)return;
        orient.copy(rig.q);pan.set(0,0);zoom=1;resetAngle=true;
        focus=iso;held=null;
    }
    function aim(ids){
        focus=ids&&ids.length?new Set(ids):iso;
        pan.set(0,0);zoom=1;held=null;
    }
    function mark(ids,solo,hidden){
        if(!rig)return;
        shadowFrame=-1;
        highlights=new Set(ids||[]);
        const before=iso;
        iso=solo?new Set(solo):null;
        if(off!==hidden){off.clear();for(const g of hidden)off.add(g)}
        for(const r of rig.records){
            r.mesh.visible=iso?iso.has(r.m.num):!off.has(r.m.g.index);
            r.mesh.material=highlights.size&&!iso?(highlights.has(r.m.num)?selected:other):normal;
            if(iso&&highlights.size&&highlights.size<iso.size)r.mesh.material=highlights.has(r.m.num)?selected:other;
        }
        if(iso&&(!before||iso.size!==before.size||[...iso].some(n=>!before.has(n))))aim([...iso]);
        if(before&&!iso)aim(null);
        if(focus&&![...focus].some(i=>rig.records.some(r=>r.m.num===i&&r.mesh.visible)))aim(null);
    }
    function setFrame(f){
        if(!rig)return;
        frame=f;
        const t=offsets(f);
        for(const r of rig.records)r.mount.position.copy(r.delta).multiplyScalar(t[r.delay]);
        rig.pen.model.visible=showLines&&!iso&&!off.size&&!section&&reflected(f)>12;
        if(rig.pen.model.visible)rig.pen.update(t);
    }
    function compose(){
        const k=reflected(frame)-1;
        const rec=rig.d.framing[k];
        let center=up(rec);
        let factor=rig.heights[k];
        if(focus||!resetAngle){
            const inv=orient.clone().invert();
            targets.makeEmpty();
            for(const item of rig.records){
                if(focus&&!focus.has(item.m.num))continue;
                if(resetAngle){
                    const bv=item.extent;
                    const m=pos.copy(item.mount.position).applyQuaternion(inv);
                    targets.expandByPoint(V0.fromArray(bv,0).add(m));targets.expandByPoint(V0.fromArray(bv,3).add(m));
                }else{
                    for(const pt of item.corners)targets.expandByPoint(V0.copy(pt).add(item.mount.position).applyQuaternion(inv));
                }
            }
            const dim=targets.getSize(V0);
            factor=Math.max(.001,dim.x/ratio,dim.y)*(focus?1.21:1.102);
            center=targets.getCenter(pos).applyQuaternion(orient);
        }
        if(held){
            center=held.center.clone();
            factor=held.factor;
        }
        fullHeight=factor;
        scale=factor*height/(zoom*usable);
        camera.left=-scale*width/height*.5;camera.right=-camera.left;
        camera.top=scale*.5;camera.bottom=-camera.top;
        camera.quaternion.copy(orient);
        camera.position.set(-pan.x*scale,(pan.y+shift)*scale,135).applyQuaternion(orient).add(center);
        camera.updateProjectionMatrix();camera.updateMatrixWorld();
        lineUp(orient);
        const s=niceScale(height,scale,Math.min(103,width*.19));
        if(units.textContent!==s.label)units.textContent=s.label;
        bar.style.width=(Math.round(s.width*10)*.1)+'px';
        if(!section)slice.set(0,0,0,1000);
        else{
            const dir=clipMode===0?Z.clone().applyQuaternion(orient):clipMode===1?Y:X;
            let lo=Infinity,hi=-Infinity;
            for(const r of rig.records)if(r.mesh.visible){
                const off=r.mount.position.dot(dir);
                for(const pt of r.corners){
                    const v=pt.dot(dir)+off;
                    lo=Math.min(lo,v);hi=Math.max(hi,v);
                }
            }
            if(hi<lo)slice.set(0,0,0,1000);
            else slice.set(dir.x,dir.y,dir.z,hi-depth*(hi-lo));
        }
    }
    function resolution(mode){
        if(quality===mode)return;
        const pixels=width*height;
        const limit=mode===2?6500000:mode===1?3200000:980000;
        const magnitude=mode===2?3:mode===1?Math.max(1.35,devicePixelRatio||1):1;
        const k=Math.min(magnitude,Math.sqrt(limit/pixels),4096/Math.max(width,height));
        renderer.setSize(Math.max(1,Math.round(k*width)),Math.max(1,Math.round(k*height)),false);
        quality=mode;
    }
    function draw(f,active=false,snapshot=false){
        if(!rig)return;
        metrics();
        if(frame!==f)held=null;
        setFrame(f);relight();compose();resolution(snapshot?2:active?0:1);
        if(lens)lens(scene,camera);
        else renderer.render(scene,camera);
    }
    function pick(x,y){
        if(!rig)return;
        const bounds=canvas.getBoundingClientRect();
        ray.setFromCamera({x:(x-bounds.left)*2/bounds.width-1,y:1-(y-bounds.top)*2/bounds.height},camera);
        const hits=ray.intersectObjects(rig.records.filter(r=>r.mesh.visible).map(r=>r.mesh),false);
        return hits.find(({point:p})=>p.x*slice.x+p.y*slice.y+p.z*slice.z<=slice.w)?.object.userData.item;
    }
    function rotate(dx,dy,spin=false){
        if(!spin&&!held){
            const center=new V(pan.x*scale,-(pan.y+shift)*scale,-135).applyQuaternion(orient).add(camera.position);
            held={center,factor:fullHeight};
        }
        if(spin){
            held=null;
            orient.premultiply(new Q().setFromAxisAngle(Y,-dx));
        }else{
            const k=3.3/Math.max(210,Math.min(width,height));
            orient.multiply(new Q().setFromAxisAngle(Y,-dx*k));
            orient.multiply(new Q().setFromAxisAngle(X,-dy*k));
        }
        orient.normalize();resetAngle=false;
    }
    function magnify(by,x,y){
        const next=clamp(.14,zoom*by,95);
        const delta=next/zoom;
        const origin=canvas.getBoundingClientRect();
        const px=x===undefined?0:(x-origin.left-width/2)/height;
        const py=y===undefined?0:(y-origin.top-height/2)/height-shift;
        pan.x=px+(pan.x-px)*delta;pan.y=py+(pan.y-py)*delta;
        zoom=next;
    }
    function slide(dx,dy){pan.x+=dx/height;pan.y+=dy/height}
    function capture(filename){
        draw(frame,false,true);
        const w=canvas.width,h=canvas.height,shot=document.createElement('canvas');
        shot.width=w;shot.height=h;
        const ctx=shot.getContext('2d');
        const bg=ctx.createRadialGradient(.5*w,.48*h,0,.5*w,.48*h,.61*Math.max(w,h));
        bg.addColorStop(0,'#19374e');bg.addColorStop(.59,'#0e2234');bg.addColorStop(1,'#07121e');
        ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);ctx.drawImage(canvas,0,0);
        return new Promise((resolve,reject)=>shot.toBlob(blob=>{
            if(!blob){reject(new Error('PNG'));return}
            const a=document.createElement('a');
            a.href=URL.createObjectURL(blob);a.download=filename;
            document.body.append(a);a.click();a.remove();
            setTimeout(()=>URL.revokeObjectURL(a.href),20000);resolve();
        },'image/png'));
    }
    return {canvas,load,mark,home,aim,draw,pick,rotate,slide,magnify,capture,
        cut(enabled,mode,value){section=enabled;clipMode=mode;depth=value},
        line(v){showLines=v},
        get hasLens(){return Boolean(lens)},
        get triangles(){return rig?.d.triangles||0},
        get visible(){return rig?.records.reduce((v,r)=>v+(r.mesh.visible?1:0),0)??0}};
}
