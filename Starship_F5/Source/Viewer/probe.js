import * as T from 'three';
import {describe} from './parts.js';
import {getTile} from './ceramics.js';

const $=id=>document.getElementById(id),clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
function format(distance){
    if(distance<.1)return (distance*1000).toFixed(1)+' mm';
    if(distance<1)return (distance*100).toFixed(1)+' cm';
    return distance.toFixed(3)+' m';
}
function point(hit){
    const obj=hit.object;
    const n=hit.face.normal.clone(),p=obj.worldToLocal(hit.point.clone());
    return {obj,p,n,world:new T.Vector3(),screen:new T.Vector3()};
}
export function instruments({stage,partMeta,partInspect,select,zoomTo,isolateTile,invalidate,allowed,picture,pause}){
    let mode=false,pts=[],item=null,ceramic=null,single=false,pinned=null;
    const box=$('tell'),axes=$('trace');
    function drop(){
        if(ceramic){
            if(single)isolateTile(null);
            ceramic.tint(false);
            ceramic=null;single=false;
        }
    }
    function clear(leave=false){
        drop();pinned=null;
        if(leave)mode=false;
        pts=[];item=null;
        refresh();
    }
    function refresh(){
        saved=null;
        $('ruler').setAttribute('aria-pressed',String(mode));
        stage.classList.toggle('measuring',mode);
        box.hidden=!mode&&!pts.length;
        box.classList.toggle('read',mode);
        box.classList.toggle('tile',!!ceramic&&!mode);
        $('single').setAttribute('aria-pressed',String(single));
        $('single').title=single?'放回飞船 (I)':'单片查看 (I)';
        const found=!mode&&!ceramic&&pts.length?partMeta(pts[0].obj):null;
        $('inspectPart').hidden=!found;
        if(found)$('inspectPart').title='高清分件 '+found.id+' (I)';
        if(mode){
            $('reselect').disabled=pts.length===0;
            $('prompt').textContent=pts.length<2?'测量模型距离':'两点直线距离  ·  模型';
            $('length').textContent=pts.length===0?'点选起点':pts.length===1?'点选终点':'';
        }else if(item){
            $('partKey').textContent=found?found.id+'   ·   '+item.key+(item.tag?'   ·   '+item.tag:''):item.key+(item.tag?'   ·   '+item.tag:'');
            $('partTitle').textContent=item.title;
            $('snippet').src=picture(item.photo);
            $('partName').title=item.title+' · 打开相关渲染图';
        }
        if(!pts.length)axes.style.display='none';
        invalidate();
    }
    function toggle(){
        if(!allowed())return;
        mode=!mode;
        if(mode)pause();
        if(single){
            if(mode){pinned={pts,item};pts=[];item=null}
            else if(pinned){pts=pinned.pts;item=pinned.item;pinned=null}
            refresh();
        }else clear();
    }
    $('partName').onclick=()=>{if(item)select(item.photo)};
    $('focusHere').onclick=()=>{if(pts.length)zoomTo(pts[0].world,ceramic)};
    function separate(){
        if(!ceramic){
            if(!mode&&pts.length&&partMeta(pts[0].obj))partInspect(partMeta(pts[0].obj));
            return;
        }
        if(single&&mode)toggle();
        single=!single;
        ceramic.tint(!single);
        isolateTile(single?ceramic:null);
        refresh();
    }
    $('inspectPart').onclick=separate;
    $('single').onclick=separate;
    $('ruler').onclick=toggle;
    function cancel(){if(single&&mode)toggle();else clear(true)}
    $('reselect').onclick=()=>{pts=[];refresh()};
    $('unpick').onclick=cancel;
    function mark(hit,group,cam){
        if(!hit){if(!mode)clear();return}
        if(hit.object.userData.singleTile&&!mode)return;
        if(!single)drop();
        if(!mode||pts.length===2)pts=[];
        const a=point(hit);
        const n=a.n.clone().transformDirection(a.obj.matrixWorld);
        if(n.dot(cam.position.clone().sub(hit.point))<0)a.n.negate();
        pts.push(a);
        item=mode?null:describe(a.obj,group);
        if(!mode&&a.obj.geometry.userData.tileIds){
            const number=a.obj.geometry.userData.tileIds[hit.face.a];
            ceramic=getTile(a.obj,number);
            ceramic.tint(true);
            item.key='TPS / '+String(number).padStart(5,'0');
            item.tag='模型编号';
        }
        refresh();
    }
    // Read a coarse silhouette only when placing a new label. During playback
    // the dots follow their local-space anchors while the card stays put.
    const plane=document.createElement('canvas');
    const ctx=plane.getContext('2d',{willReadFrequently:true});
    let saved=null;
    function place(w,h,bw,bh,a,b,r){
        const margin=10;
        const lo=margin,hi=w-bw-margin,top=margin,bottom=h-bh-margin;
        const deny=[];
        for(const el of [document.querySelector('.caption'),$('instruments'),$('presets'),document.querySelector('.mousehint')]){
            const rect=el.getBoundingClientRect();
            if(rect.width&&rect.height)deny.push([rect.left-r.left-5,rect.top-r.top-5,rect.right-r.left+5,rect.bottom-r.top+5]);
        }
        const tx=a?(b?(a.x+b.x)/2:a.x):w*.5;
        const ty=a?(b?(a.y+b.y)/2:a.y):h*.62;
        const clear=(x,y,p,d)=>!!p&&p.x>x-d&&p.y>y-d&&p.x<x+bw+d&&p.y<y+bh+d;
        if(saved&&saved.w===w&&saved.h===h&&Math.abs(saved.bw-bw)<=9&&!clear(saved.x,saved.y,a,15)&&!clear(saved.x,saved.y,b,15)){
            if(!a||Math.hypot(tx-saved.tx,ty-saved.ty)<Math.max(155,.36*w))return saved;
        }
        const cw=plane.width=124,ch=plane.height=Math.ceil(cw*h/w);
        let data;
        try{
            ctx.drawImage(stage.querySelector('canvas'),0,0,cw,ch);
            data=ctx.getImageData(0,0,cw,ch).data;
        }catch(e){data=null}
        function solid(x,y){
            if(!data)return false;
            const col=Math.floor(x*cw/w),row=Math.floor(y*ch/h);
            if(col<0||col>=cw||row<0||row>=ch)return false;
            return data[(row*cw+col)*4+3]>84;
        }
        let best=Infinity;
        function check(l,t){
            const x=clamp(l,lo,hi),y=clamp(t,top,bottom);
            const dx=x+bw*.5-tx,dy=y+bh*.5-ty;
            const d=Math.hypot(dx,dy);
            const target=b?Math.min(92,h*.14):Math.min(245,Math.max(140,w*.18));
            let score=Math.abs(d-target)*(b?1.6:.72);
            if(!a)score=Math.abs(dx)+Math.abs(y-bottom)*.3;
            if(clear(x,y,a,17)||clear(x,y,b,17))score+=4200;
            for(const [l,t,r,b] of deny){
                const overlap=Math.max(0,Math.min(x+bw,r)-Math.max(x,l))*Math.max(0,Math.min(y+bh,b)-Math.max(y,t));
                if(overlap)score+=1100+overlap*.55;
            }
            if(score>=best)return;
            if(a&&b){
                for(let i=1;i<22;i++){
                    const p={x:a.x+(b.x-a.x)*i/22,y:a.y+(b.y-a.y)*i/22};
                    if(clear(x,y,p,9))score+=550;
                }
            }else if(a){
                for(let i=2;i<10;i++)if(solid(tx+dx*i/10,ty+dy*i/10))score+=9;
            }
            if(score>=best)return;
            for(let i=0;i<15;i++)for(let j=0;j<6;j++){
                if(solid(x-5+(bw+10)*i/14,y-5+(bh+10)*j/5))score+=6;
            }
            if(score<best){
                best=score;
                saved={w,h,bw,x,y,tx,ty};
            }
        }
        if(b){
            const dx=b.x-a.x,dy=b.y-a.y,len=Math.max(.01,Math.hypot(dx,dy));
            const ux=-dy/len,uy=dx/len;
            const d=Math.abs(ux)*bw*.5+Math.abs(uy)*bh*.5+22;
            for(const s of [-1,1])check(tx+s*ux*d-bw*.5,ty+s*uy*d-bh*.5);
        }
        for(const span of [.85,1,1.43,2.14])for(let i=0;i<16;i++){
            const rad=(i+.5)*Math.PI/8,dx=Math.cos(rad),dy=Math.sin(rad);
            const offset=span*(b?30:Math.min(146,Math.max(60,w*.086)));
            check(tx-bw*.5+dx*(offset+bw*.58),ty-bh*.5+dy*(offset+bh*.58));
        }
        for(const x of [lo,hi,(lo+hi)/2])for(const y of [top,bottom,(top+bottom)/2])check(x,y);
        return saved;
    }
    function update(camera,w,h){
        if(box.hidden)return;
        const r=stage.getBoundingClientRect();
        const bw=box.offsetWidth,bh=box.offsetHeight;
        let dim=false;
        const seen=[];
        for(let i=0;i<2;i++){
            const v=pts[i],dot=$('probe'+i);
            if(!v){dot.setAttribute('visibility','hidden');continue}
            v.world.copy(v.p).applyMatrix4(v.obj.matrixWorld);
            const proj=v.screen.copy(v.world).project(camera);
            const show=proj.z>=-1&&proj.z<=1;
            proj.x=(proj.x+1)*w*.5;proj.y=(1-proj.y)*h*.5;
            dot.setAttribute('transform','translate('+proj.x+','+proj.y+')');
            dot.setAttribute('visibility',show?'visible':'hidden');
            if(v.n.clone().transformDirection(v.obj.matrixWorld).dot(camera.position.clone().sub(v.world))<0)dim=true;
            if(show)seen.push(proj);
        }
        const a=seen[0],b=seen[1];
        if(pts.length===2)$('length').textContent=format(pts[0].world.distanceTo(pts[1].world));
        const {x,y}=place(w,h,bw,bh,a,b,r);
        let line='';
        if(a&&b)line=`M${a.x} ${a.y} L${b.x} ${b.y}`;
        else if(a){
            const cx=x+bw/2,cy=y+bh/2;
            const scale=1/Math.max(1,Math.abs((a.x-cx)/(bw*.5)),Math.abs((a.y-cy)/(bh*.5)));
            line=`M${a.x} ${a.y} L${cx+(a.x-cx)*scale} ${cy+(a.y-cy)*scale}`;
        }
        axes.style.display=seen.length?'block':'none';
        axes.style.visibility=seen.length?'visible':'hidden';
        // A dashed leader keeps track of a selected anchor when facing away.
        $('leader').setAttribute('stroke-dasharray',dim?'4 5':'none');
        $('leader').setAttribute('d',line);$('leaderShadow').setAttribute('d',line);
        box.style.transform='translate('+Math.round(x)+'px,'+Math.round(y)+'px)';
    }
    return {mark,update,clear,cancel,toggle,separate,enabled:()=>mode,active:()=>mode||!!pts.length};
}
