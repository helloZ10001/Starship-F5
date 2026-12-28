import * as T from 'three';

// _TPS_ID is emitted by the same connected-component walk as the Blender
// operator. The number identifies a ceramic island, not a real serial number.
export function catalogue(objects,expected){
    const index=Array(expected+1).fill(null);
    for(const ob of objects){
        const tags=ob.geometry?.userData.tileIds;
        if(!tags)continue;
        const unique=new Set(tags);
        if(unique.size!==ob.userData.tile_count)throw Error(ob.name+' - incorrect IDs');
        for(const id of unique){
            if(index[id]||id<1||id>expected)throw Error('Duplicated ceramic ID');
            index[id]=ob;
        }
    }
    if(index.slice(1).some(ob=>!ob))throw Error('Missing ceramic ID');
    return index;
}
export function getTile(ob,id){
    const g=ob.geometry,va=g.attributes,xyz=va.position,ix=g.index.array;
    const tags=g.userData.tileIds;
    const cols=va.aTint.array;
    const ids=[],orig=[],indices=[];
    const box=new T.Box3(),pt=new T.Vector3();
    for(let i=0;i<tags.length;i++)if(tags[i]===id){
        ids.push(i);
        orig.push(...cols.subarray(i*3,i*3+3));
        box.expandByPoint(pt.fromBufferAttribute(xyz,i));
    }
    for(let i=0;i<ix.length;i+=3)if(tags[ix[i]]===id)indices.push(ix[i],ix[i+1],ix[i+2]);
    if(!indices.length)throw Error('Unknown tile');
    const size=box.getSize(new T.Vector3()).length();
    const center=box.getCenter(new T.Vector3());
    function tint(v){
        for(let j=0;j<ids.length;j++){
            if(v)cols.set([255,161,71],ids[j]*3);
            else cols.set(orig.slice(j*3,j*3+3),ids[j]*3);
        }
        va.aTint.needsUpdate=true;
    }
    function target(){
        const origin=ob.localToWorld(center.clone());
        const outward=new T.Vector3(origin.x,0,origin.z).normalize();
        if(ob.userData.zone==='Nose'){
            if(ob.name.includes('cap'))outward.set(0,1,0);
            else outward.y=Math.min(2,Math.max(.1,(origin.y-108)*.056));
        }else if(ob.userData.zone==='Flaps'){
            const side=ob.name.includes('blade')?0:.42;
            outward.set(Math.sign(origin.x)*side,0,1);
        }
        outward.normalize();
        const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
        let best=-Infinity,n,idx,loc;
        for(let i=0;i<indices.length;i+=3){
            const ii=indices[i],code=va.aSurface.array[ii*3+2];
            a.fromBufferAttribute(xyz,ii);b.fromBufferAttribute(xyz,indices[i+1]);c.fromBufferAttribute(xyz,indices[i+2]);
            const face=T.Triangle.getNormal(a,b,c,new T.Vector3());
            const score=face.clone().transformDirection(ob.matrixWorld).dot(outward)
                +([21,23,47].includes(code)?2:0)+new T.Triangle(a,b,c).getArea()*.001;
            if(score>best){
                best=score;n=face;idx=ii;
                loc=new T.Vector3().add(a).add(b).add(c).multiplyScalar(1/3);
            }
        }
        const normal=n.clone().transformDirection(ob.matrixWorld);
        if(normal.dot(outward)<0)normal.negate();
        const axis=normal.clone().lerp(outward,.23).normalize();
        return {axis,position:origin,hit:{object:ob,point:ob.localToWorld(loc),face:{normal:n,a:idx}}};
    }
    function dimensions(){
        // Maximum chord measured from the real mesh vertices. All submitted
        // vehicle transforms are rigid, and the model's native unit is 1 m.
        const vs=ids.map(i=>new T.Vector3().fromBufferAttribute(xyz,i));
        let d2=0;
        for(let i=0;i<vs.length;i++)for(let j=0;j<i;j++){
            d2=Math.max(d2,vs[i].distanceToSquared(vs[j]));
        }
        return {span:(Math.sqrt(d2)*1000).toFixed(1),triangles:indices.length/3};
    }
    function specimen(){
        // De-index only the selected island. Never mutate the source index
        // buffer, as the entire TPS zone is drawn from the same buffer.
        const geometry=new T.BufferGeometry();
        for(const [name,attr] of Object.entries(va)){
            const k=attr.itemSize,C=attr.array.constructor;
            const data=new C(indices.length*k);
            indices.forEach((v,i)=>data.set(attr.array.subarray(v*k,v*k+k),i*k));
            geometry.setAttribute(name,new T.BufferAttribute(data,k,attr.normalized));
        }
        geometry.computeBoundingSphere();
        const mesh=new T.Mesh(geometry,ob.material);
        mesh.matrixAutoUpdate=false;mesh.matrix.copy(ob.matrixWorld);
        mesh.userData.singleTile=true;
        return mesh;
    }
    return {ob,id,tint,size,center,target,specimen,dimensions};
}
