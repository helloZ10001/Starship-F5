// Full detail is intentionally paged. Only the selected assembly's evaluated
// geometry is decoded. The lightweight flight rig stays available while browsing.
import * as T from 'three';
import {unzip,paint} from './model.js';
const $=id=>document.getElementById(id);
const node=(tag,name,text='')=>{const el=document.createElement(tag);if(name)el.className=name;el.textContent=text;return el};
export const {parts,groups,blocks}=JSON.parse($('manifest').textContent);
const objectNames=new Map(parts.map(item=>[item.name,item]));
const info=new Map(groups.map(group=>[group.group,group]));
const stages={S30:'飞船',B12:'助推器',HSR:'热分离环'};
const key=str=>str.toLowerCase().normalize('NFKC').replace(/[^\p{L}\p{N}]/gu,'');
for(const g of groups){
    g.items=parts.filter(m=>m.group===g.group);
    g.engine=/\-R\d+$/.test(g.group);
    for(const p of g.items){
        p.search=key([p.id,p.stage,stages[p.stage],g.label,p.name,p.title,p.tag].join(' '));
        p.extra=p.name.startsWith('TPS')||p.name.startsWith('Insulation')?(p.name.match(/\d+\.\d+ m/)?.[0]||''):'';
    }
}
export const metadataFor=ob=>objectNames.get(ob?.name);
export async function geometryFor(block){
    const [n,k]=blocks[block],src=new Uint8Array(await unzip('detail-'+block));
    const f=n>65534?4:2;
    if(src.length!==n*24+k*f)throw Error('HD block size '+block);
    const buf=new ArrayBuffer(src.length),dest=new Uint8Array(buf);
    let write=0,offset=0;
    for(const stride of [12,6,3,3,f]){
        const end=offset+stride*(offset===n*24?k:n);
        for(let i=0;i<stride;i++)for(let j=offset+i;j<end;j+=stride)dest[j]=src[write++];
        offset=end;
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(new Float32Array(buf,0,3*n),3));
    geo.setAttribute('normal',new T.BufferAttribute(new Int16Array(buf,12*n,3*n),3,true));
    geo.setAttribute('aTint',new T.BufferAttribute(new Uint8Array(buf,18*n,3*n),3,true));
    geo.setAttribute('aSurface',new T.BufferAttribute(new Uint8Array(buf,21*n,3*n),3,true));
    geo.setIndex(new T.BufferAttribute(f===4?new Uint32Array(buf,24*n,k):new Uint16Array(buf,24*n,k),1));
    geo.computeBoundingSphere();return geo;
}
// Bounds in the CSV refer to the assembled stack in Blender's Z-up system.
// Native stage meshes, like the flight rig, are rendered in Y-up world space.
function boxFor(p){
    const [x,y,z,u,v,w]=p.bounds;
    const datum={S30:71,B12:0,HSR:69}[p.stage];
    return new T.Box3(new T.Vector3(x,z-datum,-v),new T.Vector3(u,w-datum,-y));
}
async function loadAssembly(g,material){
    const ids=[...new Set(g.items.map(x=>x.block))];
    const geometry=new Map(await Promise.all(ids.map(async k=>[k,await geometryFor(k)])));
    const root=new T.Group(),bounds=new T.Box3();
    const meshes=g.items.map(item=>{
        const obj=new T.Mesh(geometry.get(item.block),material);
        obj.name=item.name;
        obj.matrixAutoUpdate=false;obj.matrix.fromArray(item.mat);
        obj.userData.part=item;root.add(obj);bounds.union(boxFor(item));
        return obj;
    });
    root.name=g.label;
    return {root,bounds,g,meshes,dispose:()=>geometry.forEach(geo=>geo.dispose())};
}
const count=n=>n.toLocaleString('en-US');
function setupBrowser(open,resume,available){
    const modal=$('partsBrowser'),list=$('libresults'),query=$('componentSearch');
    let area='all',first=null;
    const filter=[...$('where').children];
    const results=new Map();
    function build(){
        for(const g of groups){
            const row=node('section','libsection'),head=node('div','libgroup');
            const legend=node('button','libname'),arrow=node('button','libexpand');
            const qty=node('small','mono'),body=node('div','libitems');
            const label=node('b','',g.label),id=node('span','mono',g.stage);
            legend.append(id,label,qty);
            legend.title='查看整组 · '+g.label;
            legend.onclick=()=>open(g.items[0],'all');
            arrow.innerHTML='<svg><use href="#i-next"/></svg>';
            arrow.setAttribute('aria-label','展开 '+g.label);
            head.append(legend,arrow);row.append(head,body);
            body.id='members-'+g.group;arrow.setAttribute('aria-controls',body.id);
            const toggle=v=>{body.hidden=!v;arrow.setAttribute('aria-expanded',String(v))};
            arrow.onclick=()=>toggle(body.hidden);
            const items=new Map();
            for(const p of g.items){
                const button=node('button','libitem');
                button.append(node('span','mono',p.id),node('b','',p.title),node('small','',p.name));
                button.onclick=()=>open(p,'solo');
                button.title=p.name+' · '+count(p.tri)+' 三角面';
                body.append(button);items.set(p,button);
            }
            list.append(row);results.set(g,{row,qty,legend,items,toggle});
        }
    }
    const empty=node('div','libempty','没有匹配的部件。试试 P273、快断接口或 R-17。');
    function draw(){
        const text=query.value.trim().replace(/^[pP]\s*[- ]?(\d{1,2})$/,(_,v)=>'P'+v.padStart(3,'0'));
        const terms=text.toLowerCase().split(/\s+/).map(key).filter(Boolean);
        let groupsShown=0,itemsShown=0;
        first=null;
        for(const b of filter)b.setAttribute('aria-pressed',String(area===b.dataset.area));
        for(const [g,{row,qty,items,legend,toggle}] of results){
            const allowed=area==='all'||area==='fine'||(area==='R'?g.engine:g.stage===area);
            if(!allowed){row.hidden=true;continue}
            let number=0;
            for(const [p,button] of items){
                const ok=(area!=='fine'||!p.light)&&terms.every(term=>p.search.includes(term));
                button.hidden=!ok;
                if(ok){if(!first)first=button;number++}
            }
            row.hidden=!number;
            if(!number)continue;
            groupsShown++;itemsShown+=number;
            toggle(!!terms.length||area==='fine'||area==='HSR');
            if(!terms.length&&area!=='fine'&&groupsShown===1)first=legend;
            qty.textContent=(number===g.items.length?number:number+' / '+g.items.length)+' 件';
        }
        list.scrollTop=0;
        $('groupResult').textContent=groupsShown+' 组   /   '+itemsShown+' 件';
        empty.hidden=!!groupsShown;
    }
    const show=()=>{
        if(!available()||modal.open)return;
        if(!results.size){build();list.append(empty)}
        query.value='';area='all';draw();modal.showModal();query.focus();
    };
    $('catalog').onclick=show;
    filter.forEach(b=>b.onclick=()=>{area=b.dataset.area;draw()});
    query.addEventListener('input',draw);
    query.addEventListener('keydown',e=>{
        if(e.isComposing)return;
        if(e.key==='Enter'){e.preventDefault();first?.click()}
        if(e.key==='ArrowDown'){e.preventDefault();first?.focus()}
    });
    for(const b of $('libfoot').querySelectorAll('[data-ref]')){
        const p=parts.find(x=>x.id===b.dataset.ref);
        b.onclick=()=>open(p,'all');
    }
    modal.addEventListener('close',resume);
    return show;
}
function cameraHint(g,p,box,complete){
    const size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
    let a=Math.atan2(center.x,center.z);
    let e=.27,r=0;
    const across=Math.max(size.x,size.z),long=size.y/Math.max(.001,across);
    if(Math.hypot(center.x,center.z)<.45)a=.51;
    if(g.engine){
        const facing=new T.Vector3(0,0,1).transformDirection(new T.Matrix4().fromArray(p.mat));
        a=Math.atan2(facing.x,facing.z)+.39;e=.11;
    }else if(g.stage==='HSR'){a=.73;e=.47}
    else if(/-G[1-4]$/.test(g.group)){a+=.53;e=.97;r=.13}
    else if(g.group.includes('-F')){a=3.46;e=.23;r=.35}
    else if(g.group.includes('-D2')){e=-.91;a=-.33}
    else if(g.group.includes('-C')){a+=.38;e=.28;r=.58}
    else if(long<.22){e=.95;a+=.37}
    else if(long>1.75){r=1.08;e=.195}
    else if(g.group.endsWith('-B1')&&g.stage==='S30'){a=Math.PI+.23;r=.32}
    if(!complete&&long>2&&g.engine)r=.3;
    return {a,e,r,size,long,span:Math.max(.005,size.length())};
}

export function workshop({begin,restore,reframe,scene,material,available,invalidate,toast}){
    let ghost,normal,location;
    function surfaces(){
        if(normal)return;
        const slice=material().userData.slice;
        normal=paint(slice,1);
        location=paint(slice,2);
        ghost=paint(slice,3);ghost.transparent=true;ghost.opacity=.099;
        ghost.depthWrite=false;ghost.side=T.FrontSide;
    }
    let unit=null,mode='all',selected=null,token=0,hint=null,loading=false;
    function leave(returning=true){
        token++;loading=false;
        if(!unit)return;
        scene().remove(unit.root);unit.dispose();unit=null;
        selected=null;
        $('shell').classList.remove('hd');
        $('catalog').setAttribute('aria-pressed','false');
        $('rack').hidden=true;$('chooser').hidden=false;
        restore(returning);
    }
    function row(){
        const container=$('rowParts');
        container.replaceChildren();
        for(const p of unit.g.items){
            const b=node('button','rackitem');
            b.title=p.name;
            b.dataset.part=p.id;
            b.setAttribute('aria-pressed',String(mode!=='all'&&p===selected));
            b.append(node('span','mono',p.id+(p.extra?'   /   '+p.extra:'')),node('b','',p.title));
            b.onclick=()=>apply(p,mode==='locate'?'locate':'solo');
            container.append(b);
        }
        const current=container.querySelector('[aria-pressed=true]');
        container.scrollLeft=current?current.offsetLeft-(container.clientWidth-current.offsetWidth)/2:0;
    }
    function apply(p,action){
        if(!unit||p.group!==unit.g.group)return;
        begin(unit.root);surfaces();
        mode=action;selected=p;
        $('chooser').hidden=true;$('rack').hidden=false;$('shell').classList.add('hd');
        $('catalog').setAttribute('aria-pressed','true');
        const all=mode==='all',full=mode!=='solo',g=unit.g;
        const bounds=full?unit.bounds:boxFor(p);
        const center=bounds.getCenter(new T.Vector3());
        unit.root.position.copy(center).negate();
        for(const m of unit.meshes){
            const on=m.userData.part===p;
            m.visible=on||full;
            m.userData.reference=mode==='locate'&&!on;
            m.material=m.userData.reference?ghost:mode==='locate'?location:normal;
        }
        unit.root.updateMatrixWorld(true);
        const tri=all?g.items.reduce((a,b)=>a+b.tri,0):p.tri;
        $('eyebrow').textContent=p.stage+'    /    '+(all?'FULL DETAIL':p.id+'    /    '+g.label);
        $('viewname').textContent=all?g.label:p.title;
        const metrics=$('numbers');metrics.replaceChildren();
        const size=boxFor(p).getSize(new T.Vector3());
        const extent=Math.max(...size.toArray());
        for(const [l,v] of [[all?'组内对象':'包围盒最长边',all?String(g.items.length):extent>=1?extent.toFixed(3)+' m':(extent*1000).toFixed(1)+' mm'],['三角面',count(tri)]]){
            const m=node('span','metric',l);m.append(node('b','',v));metrics.append(m);
        }
        $('presets').replaceChildren();
        for(const [id,title] of [['all','整组'],['solo','单件'],['locate','装配位置'],['menu','查找分件']]){
            const btn=node('button','',title);
            btn.dataset.sight=id;
            if(id!=='menu')btn.setAttribute('aria-pressed',String(mode===id));
            btn.onclick=id==='menu'?show:()=>apply(p,id);
            $('presets').append(btn);
        }
        row();
        hint=cameraHint(g,p,bounds,full);
        reframe(hint);invalidate();
    }
    async function open(p,action='solo'){
        if(!available()||!p)return;
        const dialog=$('partsBrowser');
        if(dialog.open)dialog.close();
        const mine=++token;
        loading=true;
        try{
            const group=info.get(p.group);
            if(unit?.g!==group){
                const loaded=await loadAssembly(group,material());
                if(mine!==token){loaded.dispose();return}
                if(unit){scene().remove(unit.root);unit.dispose()}
                unit=loaded;
            }
            if(mine!==token)return;
            apply(p,action);
        }catch(e){
            console.error(e);leave();toast('无法显示这个分件，请重新打开完整的 HTML 文件');
        }finally{if(mine===token)loading=false}
    }
    const show=setupBrowser(open,invalidate,available);
    function advance(delta){
        if(!unit)return;
        const items=unit.g.items;
        const index=mode==='all'?(delta>0?0:items.length-1):(items.indexOf(selected)+delta+items.length)%items.length;
        apply(items[index],mode==='locate'?'locate':'solo');
    }
    $('prevPart').onclick=()=>advance(-1);$('nextPart').onclick=()=>advance(1);
    $('leaveParts').onclick=()=>leave();
    $('rowParts').onwheel=e=>{
        if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){
            $('rowParts').scrollLeft+=e.deltaY;e.preventDefault();
        }
    };
    return {open,show,leave,advance,active:()=>!!unit,loading:()=>loading,hint:()=>hint,
        photo:()=>selected?.photo||1,mode:()=>mode,
        toggle:()=>{if(unit)apply(selected,mode==='all'?'solo':'all')}};
}

