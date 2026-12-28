// Install the evaluated meshes on the same articulated rig, on demand.
// The moving hinge and engine parents remain intact. No network requests.
import * as T from 'three';
import {blocks,parts,geometryFor} from './library.js';

async function tileTags(text){
    const raw=atob(text),bytes=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
    return new Uint16Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
function stagePlan(asset,models,ids){
    const objects=new Map(asset.objects.map(o=>[o.name,o]));
    const chunks=new Set();
    const plan=parts.map(p=>{
        const ob=objects.get(p.name),parent=objects.get(p.parent),geometry=models[p.block];
        if(!parent||!geometry||(p.light?(!ob||ob.parent!==parent):!!ob))throw Error('Unknown station '+p.id);
        if(p.tags){
            const tags=ids.get(p.id);
            if(!tags||tags.length!==geometry.attributes.position.count)throw Error('Invalid TPS mapping');
            geometry.userData.tileIds=tags;
            const local=new Set(tags);
            if(local.size!==p.extras.tile_count)throw Error('Missing tiles '+p.id);
            for(const t of local){if(chunks.has(t))throw Error('Nonunique ceramic');chunks.add(t)}
        }
        return {p,ob,parent,geometry};
    });
    if(chunks.size!==18350)throw Error('Incomplete ceramic data');
    return plan;
}
function switchOn(asset,material,plan){
    const keep=[],added=[],base=asset.objects.length;
    for(const {p,ob,parent,geometry} of plan){
        const m=ob||new T.Mesh(geometry,material);
        if(ob){
            m.updateMatrix();
            keep.push([ob,ob.geometry,ob.matrix.clone()]);
            ob.geometry=geometry;
        }else{
            m.name=p.name;m.userData={...p.extras};
            added.push(m);parent.add(m);asset.objects.push(m);
        }
        if(p.local)m.matrix.fromArray(p.local);else m.matrix.identity();
        m.matrix.decompose(m.position,m.quaternion,m.scale);
        m.updateMatrixWorld(true);
    }
    return ()=>{
        for(const m of added)m.removeFromParent();
        asset.objects.length=base;
        for(const [m,g,matrix] of keep){
            m.geometry=g;
            matrix.decompose(m.position,m.quaternion,m.scale);
            m.updateMatrixWorld(true);
        }
    };
}
export function precision({ready,asset,material,before,after,toast}){
    const button=document.getElementById('quality');
    let generation=0,loading=false,release=null;
    function state(text='HD'){
        button.textContent=text;
        button.classList.toggle('busy',loading);
        button.setAttribute('aria-busy',String(loading));
        button.setAttribute('aria-pressed',String(!!release));
        button.title=loading?'正在解压高清网格，点击取消':release?'切回普通精度 (D)':'载入完整网格，约 1,064 万三角面 (D)';
        button.setAttribute('aria-label',button.title);
    }
    function cancel(){
        generation++;loading=false;state();
    }
    function sync(){
        button.hidden=!ready();
        if(button.hidden&&loading)cancel();
    }
    async function toggle(){
        if(!ready())return;
        if(loading){cancel();return}
        if(release){
            before();release();release=null;after();state();toast('已切回普通精度');return;
        }
        loading=true;state('0%');
        const seq=++generation;
        const models=Array(blocks.length),ids=new Map();
        const dispose=()=>models.forEach(m=>m?.dispose());
        try{
            const tagged=parts.filter(p=>p.tags);
            await Promise.all(tagged.map(async p=>ids.set(p.id,await tileTags(p.tags))));
            for(let i=0;i<blocks.length;i+=8){
                if(seq!==generation||!ready()){dispose();return}
                const batch=blocks.slice(i,i+8);
                await Promise.all(batch.map(async (_,j)=>{models[i+j]=await geometryFor(i+j)}));
                if(seq!==generation){dispose();return}
                state(Math.floor((i+batch.length)/blocks.length*99)+'%');
                if(i%32===0)await new Promise(r=>requestAnimationFrame(r));
            }
            if(seq!==generation||!ready()){dispose();return}
            const plan=stagePlan(asset(),models,ids);
            before();
            const undo=switchOn(asset(),material(),plan);
            release=()=>{undo();dispose()};
            after();toast('已启用高清网格  ·  1,064 万三角面');
        }catch(error){
            if(release){release();release=null;after()}else dispose();
            console.error(error);toast('高清网格加载失败，已保留普通视图');
        }finally{if(seq===generation){loading=false;state()}}
    }
    button.onclick=toggle;state();return {sync,toggle};
}

