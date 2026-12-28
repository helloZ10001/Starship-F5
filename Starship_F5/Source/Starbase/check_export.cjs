/** Standards validation + independent matrix evaluation of both exported actions. */
'use strict';
const {sets,root,open}=require('./assets.cjs'),path=require('node:path');
const assert=require('node:assert/strict');
const dirs=[path.resolve(__dirname,'../Viewer/node_modules'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)];
const lib=k=>require(require.resolve(k,{paths:dirs}));
const T=lib('three'),inspect=lib('gltf-validator');
const V=(...items)=>new T.Vector3(...items);
const Y=V(0,1,0),shift=new T.Vector3();
async function verify(file,returning){
    const {blob,json:g,curves,read}=open(file),h=path.basename(file);
    const r=await inspect.validateBytes(new Uint8Array(blob.buffer,blob.byteOffset,blob.byteLength),{uri:h,maxIssues:80});
    const {numErrors,numWarnings,numInfos,messages}=r.issues;
    console.log(h,'Khronos', {numErrors,numWarnings,numInfos});
    if(messages.length)console.log(messages.slice(0,6));
    assert.equal(numErrors,0);assert.equal(numWarnings,0);
    assert.equal(g.scenes.length,1);assert.equal(g.animations.length,1);
    const scene=new T.Group(),objs=g.nodes.map(n=>{
        let q=new T.Group();
        q.name=n.name;q.userData=n.extras||{};
        if(n.matrix)new T.Matrix4().fromArray(n.matrix).decompose(q.position,q.quaternion,q.scale);
        else{
            if(n.translation)q.position.fromArray(n.translation);
            if(n.rotation)q.quaternion.fromArray(n.rotation);
            if(n.scale)q.scale.fromArray(n.scale);
        }
        q.userData.id=n.mesh;
        return q;
    });
    g.nodes.forEach((n,i)=>n.children?.forEach(k=>objs[i].add(objs[k])));
    g.scenes[0].nodes.forEach(k=>scene.add(objs[k]));
    function one(start){
        const q=objs.filter(x=>x.name.startsWith(start));assert.equal(q.length,1,start);return q[0];
    }
    const ofRole=k=>objs.filter(v=>v.userData.component===k);
    assert.equal(ofRole('engine').length,returning?33:39);
    assert.equal(ofRole('flap').length,returning?0:4);
    assert.equal(ofRole('grid').length,4);
    assert.equal(ofRole('ring').length,returning?0:1);
    const B=ofRole('booster')[0];
    assert(B);
    const car=one('C   /   Traveling'),hoist=one('C05   Hoist'),bridge=one('S30 QD   /   Sweep');
    const head=one('S30 QD   /   Slide'),plug=one('B12 QD   /   Slide');
    const arms=['L','R'].map(t=>[one('Arm '+t+'   /   Yaw'),one('Ram   /   Rod axis '+t),one('Ram   /   Barrel axis '+t)]);
    let tri=0;
    for(const n of g.nodes)if(n.mesh!=null)for(const a of g.meshes[n.mesh].primitives)tri+=g.accessors[a.indices].count/3;
    function vertices(ob,f){
        const p=g.meshes[ob.userData.id].primitives;
        const unique=new Set(p.map(a=>a.attributes.POSITION));
        for(const id of unique){
            const v=read(id);
            for(let i=0;i<v.length;i+=3)f(shift.fromArray(v,i).applyMatrix4(ob.matrixWorld));
        }
    }
    const world=o=>o.getWorldPosition(V());
    scene.updateMatrixWorld(true);
    function near(a,b,why,tol=.000053){
        assert(Number.isFinite(a)&&Math.abs(a-b)<tol,why+'  '+a+' vs '+b);
    }
    const pins=[],deck=[];
    if(returning){
        near(world(B).y+67.039,world(car).y,'Default recovery height');
        for(const [s,k] of [[-1,'L'],[1,'R']]){
            let pin=Infinity,pad=-Infinity;
            vertices(one('R • B21'),q=>{
                if(s*q.x>4.729&&s*q.x<5.039&&Math.abs(q.z)<.29&&q.y>world(car).y-.21)pin=Math.min(q.y,pin)
            });
            vertices(one('A06   Contact plates   '+k),q=>{pad=Math.max(pad,q.y)});
            near(pin,pad,'Actual lug / rail at rest');
            pins.push(pin-world(B).y);deck.push(pad-world(car).y);
        }
    }else{
        const shoes=objs.filter(v=>v.name.startsWith('M12'));
        assert.equal(shoes.length,20);
        let bottom=Infinity;
        vertices(one('B42'),q=>bottom=Math.min(bottom,q.y));
        for(let o of shoes){
            let high=-Infinity;
            vertices(o,q=>high=Math.max(q.y,high));
            near(high,bottom,'Shoe contact');
        }
    }
    assert.equal(curves.length,returning?9:11);
    for(let q of curves){
        assert.equal(q.frames.length,240);
        q.frames.forEach((x,i)=>near(x,i/30,'Sample time'));
        assert(q.data.every(Number.isFinite));
    }
    let lastGap=1e4,maxAngle=0;
    for(let frame=1;frame<=240;frame++){
        for(let q of curves){
            const o=objs[q.node];
            const p={translation:'position',rotation:'quaternion',scale:'scale'}[q.prop];
            const size=p==='quaternion'?4:3;
            o[p].fromArray(q.data,(frame-1)*size);
        }
        scene.updateMatrixWorld(true);
        near(world(hoist).y-hoist.scale.y,world(car).y-.303,'Cable free end');
        near(arms[0][0].quaternion.y,-arms[1][0].quaternion.y,'Mirrored yaw');
        for(let [o,a,b] of arms){
            let align=world(b).sub(world(a));
            let len=align.length();
            assert(len<15.31&&len>8.621,'Cylinder limits');
            align.normalize();
            for(let [v,s] of [[a,1],[b,-1]]){
                let q=v.getWorldQuaternion(new T.Quaternion());
                let angle=Y.clone().applyQuaternion(q).angleTo(align.clone().multiplyScalar(s));
                maxAngle=Math.max(maxAngle,angle);
                assert(angle<.000013,'Rod axis '+v.name+' '+angle);
            }
        }
        if(returning){
            let d=world(B).y+pins[0]-world(car).y-deck[0];
            if(frame<132)assert(d>0&&d<=lastGap+.000046);
            else near(d,0,'Rail contact at '+frame);
            if(frame>=105)near(arms[0][0].quaternion.y,0,'Closing');
            lastGap=d;
        }else{
            near(world(B).y,18.729,'Static engine datum');
            if(frame===1||frame===240){
                near(world(plug).z,-5.361,'Booster plate');near(Math.hypot(world(head).x,world(head).z),4.949,'Ship plate')
            }
            if(Math.abs(bridge.quaternion.y)>.0001)near(head.position.x,-11.032277,'Ship pre-travel');
        }
    }
    console.log(h,{triangles:tri,meshData:g.meshes.length,nodes:g.nodes.length,channels:curves.length,
                frames:240,maxRodErrorRadians:maxAngle});
}
(async()=>{
    for(const n of sets)await verify(path.resolve(process.argv[2]||path.resolve(root,'Starbase'),n+'.glb'),n==='Recovery');
    console.log('PASS');
})().catch(e=>{console.error(e);process.exitCode=1});
