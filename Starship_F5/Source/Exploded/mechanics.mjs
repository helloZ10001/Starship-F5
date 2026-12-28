// Data shared by the viewer and the independent build audit. XYZ here is the
// right-handed, Z-up frame of the native Blender file. Angles are quaternions.
export const datum={B12:0,S30:71,HSR:69};
export const clamp=(a,x,b)=>Math.max(a,Math.min(b,x));
export const reflected=f=>Math.min(f,301-f);
export function fraction(frame,delay){
    const low=12+14*delay, high=97+12*delay;
    const t=clamp(0,(reflected(frame)-low)/(high-low),1);
    return t*t*(3-2*t);
}
export function offsets(frame){
    return [0,1,2,3].map(d=>fraction(frame,d));
}
export function mountMatrix(T,d,p){
    // Asset coordinates are Y-up and each stage starts at its own datum.
    // Return a local Y-up matrix so the material coordinates are unchanged.
    return new T.Matrix4().makeTranslation(-d.base[0],datum[p.stage]-d.base[2],d.base[1])
        .multiply(new T.Matrix4().fromArray(p.mat));
}
export function schedules(studies,parts){
    const map=new Map(parts.map(p=>[p.num,p]));
    for(const p of parts)p.uses=[];
    for(const d of studies){
        d.items=[];d.slots=[];
        d.groups.forEach((g,i)=>{
            g.index=i;g.items=[];
            for(const c of g.carriers){
                const slot=c.name.split('|')[1]?.trim();
                c.items=[];c.parent=g;
                if(slot){
                    c.label=slot.split('/').pop().trim();
                    const fin=String(map.get(c.ids[0]).name).match(/^G[1-4]/);
                    if(fin)c.label=fin[0];
                    if(d.n!==7||i===0)d.slots.push(c);
                }
                for(const n of c.ids){
                    const p=map.get(n);
                    const m={p,c,g,num:n};
                    c.items.push(m);g.items.push(m);d.items.push(m);p.uses.push(d);
                }
            }
        });
    }
    return map;
}
export function intervals(n,d){
    const full=97+12*Math.max(...(d?.groups||[{delay:3}]).map(g=>g.delay));
    return n<=12?'合拢':n<75?'正在分层':n<full?'正在展开':n<=301-full?'完全展开':n<289?'正在回装':'复位';
}
export function guidesFor(T,d){
    const V=T.Vector3;
    const toWorld=v=>new V(v[0],v[2],-v[1]);
    const span=d.framing[149][3];
    return d.guides.map(([base,a,b])=>{
        const a0=toWorld(a),b0=toWorld(b),origin=toWorld(base);
        const n=Math.max(4,Math.round(a0.distanceTo(b0)/(.0127*span)));
        return {a:a0,b:b0,start:a[3],end:b[3],origin,n};
    });
}
