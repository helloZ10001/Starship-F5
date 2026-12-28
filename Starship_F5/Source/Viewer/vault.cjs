// One addressable block per distinct evaluated mesh. The viewer unpacks only
// the current assembly, preserving the exact float32 positions and every face.
'use strict';
const {createHash}=require('node:crypto'), zlib=require('node:zlib');
const readAsset=require('./asset.cjs'),linkTiles=require('./tile_links.cjs');
const stages=[['S30','S30_Ship',71],['HSR','HSR_Interstage',69],['B12','B12_SuperHeavy',0]];
function family(stage,n){
    const eng=n.match(/^(B12|S30)\s+\/\s+(RV?-\d+)/);
    if(eng){
        const [_,kind,num]=eng;
        const j=+num.split('-')[1];
        const name=kind==='S30'?(j<4?'海平面猛禽':'真空猛禽'):(j<4?'中心猛禽':j<14?'中圈猛禽':'外圈猛禽');
        return ['R'+String(j).padStart(2,'0'),name+'  '+num];
    }
    const wing=n.match(/(Fore|Aft)\.(L|R)/);
    if(wing)return ['F'+(wing[1]==='Fore'?1:2)+wing[2],(wing[2]==='L'?'左':'右')+(wing[1]==='Fore'?'前襟翼':'后襟翼')];
    const no=Number(n.slice(1,3)),lead=n.slice(0,3);
    if(stage==='HSR')return ['00','热分离环'];
    if(n.startsWith('I')){
        if(no<5)return ['I1','头部贮箱与支撑'];
        if(no<10)return ['I2','载荷舱骨架与设备'];
        return ['I3','贮箱内构件'];
    }
    if(n.startsWith('TPS')||n.startsWith('Insulation')){
        const nose=n.includes('Nose'),ceramic=n.startsWith('TPS');
        return ['T'+(ceramic?'1':'2')+(nose?'1':'2'),(nose?'鼻锥':'筒段')+(ceramic?'隔热瓦':'隔热层')];
    }
    if(n.startsWith('G'))return [n.slice(0,2),'栅格舵  '+n.slice(0,2)];
    if(n.startsWith('C'))return [n.slice(0,2),'侧整流罩  '+n.slice(0,2)];
    if(no<=4)return ['A0',stage==='B12'?'助推器筒段':'飞船筒段'];
    if(no<=8)return ['A2','贮箱主体'];
    if(no>=61)return ['D2','动力舱与防热罩'];
    if(stage==='S30'){
        if(no===10||no===11||n.startsWith('S12   Nose'))return ['A1','不锈钢鼻锥'];
        if(no<20)return ['A3','防热面附件与密封'];
        if(no<23||no===30)return ['B1','舱门与头部设备'];
        return ['B2','外部管束与接口'];
    }
    if(no===12||no<24||lead==='B25')return ['B1','回收结构与舵轴座'];
    if(no<30||n.startsWith('B30   Dome'))return ['B2','穹顶平台与驱动机构'];
    if(no<40)return ['B3','外部管束与快断接口'];
    if(no<50)return ['D1','助推器尾裙'];
    throw Error('Unknown group: '+n);
}
function asCSV(rows){
    const escape=v=>typeof v==='number'?String(v):'"'+String(v).replace(/"/g,'""')+'"';
    return '\uFEFF'+rows.map(r=>r.map(escape).join(',')).join('\r\n')+'\r\n';
}
// Group like bytes (the eight exponent bits of nearby float32 values often
// agree). This is a reversible byte shuffle, with no coordinate quantization.
function transpose(columns){
    const result=Buffer.allocUnsafe(columns.reduce((n,c)=>n+c.byteLength,0));
    let dest=0;
    columns.forEach((column,i)=>{
        const src=new Uint8Array(column.buffer,column.byteOffset,column.byteLength);
        const stride=column.BYTES_PER_ELEMENT*(i===4?1:3);
        for(let b=0;b<stride;b++)for(let j=b;j<src.length;j+=stride)result[dest++]=src[j];
    });
    if(dest!==result.length)throw Error('Invalid attribute encoding');
    return result;
}
function make(THREE,describe,stats){
    const {Matrix4,Vector3,Quaternion}=THREE;
    const blocks=[],unique=new Map(),parts=[],groupMap=new Map(),scripts=[];
    const light=readAsset('Starship_F5');
    const webNodes=new Map(light.g.nodes.filter(o=>o.mesh!==undefined).map(o=>[o.name,o]));
    let tileCount=0;
    let compressed=0;
    for(const [stage,file,datum] of stages){
        const {g,buffers}=readAsset('Components/'+file);
        const matrix=[],locals=[],parents=[],blocksByMesh=[];
        const identity=new Matrix4();
        function traverse(i,parent,from){
            const n=g.nodes[i];
            const local=n.matrix?new Matrix4().fromArray(n.matrix):new Matrix4().compose(
                new Vector3(...(n.translation||[0,0,0])),new Quaternion(...(n.rotation||[0,0,0,1])),new Vector3(...(n.scale||[1,1,1])));
            if(!local.equals(identity))locals[i]=local.toArray();
            matrix[i]=new Matrix4().multiplyMatrices(from,local);
            parents[i]=parent?.name||'';
            for(const j of n.children||[])traverse(j,n,matrix[i]);
        }
        for(const i of g.scenes[g.scene||0].nodes)traverse(i,null,identity);
        const v=new Vector3();
        g.nodes.forEach((node,i)=>{
            if(node.mesh===undefined)return;
            const n=node.name,stageMatrix=matrix[i];
            let info=blocksByMesh[node.mesh];
            if(!info){
                const {n:count,k,columns}=buffers(g.meshes[node.mesh]);
                const data=transpose(columns);
                const key=createHash('sha256').update(count+'/'+k+'/').update(data).digest('hex');
                let id=unique.get(key);
                if(id===undefined){
                    const zip=zlib.gzipSync(data,{level:6});
                    id=blocks.length;
                    blocks.push([count,k]);
                    unique.set(key,id);
                    scripts.push('<script type="application/octet-stream" id="detail-'+id+'">'+zip.toString('base64')+'</script>');
                    compressed+=zip.length;
                }
                info=blocksByMesh[node.mesh]={id,xyz:columns[0],tri:k/3};
            }
            const min=new Vector3(Infinity,Infinity,Infinity),max=new Vector3(-Infinity,-Infinity,-Infinity);
            for(let k=0;k<info.xyz.length;k+=3){
                v.fromArray(info.xyz,k).applyMatrix4(stageMatrix);
                min.min(v);max.max(v);
            }
            const bounds=[min.x,-max.z,min.y+datum,max.x,-min.z,max.y+datum].map(x=>+x.toFixed(6));
            const [section,label]=family(stage,n);
            let tags;
            if(node.extras?.tile_count){
                const lightMesh=webNodes.get(n)?.mesh;
                if(lightMesh==null)throw Error('No ceramic counterpart '+n);
                tags=linkTiles(buffers(g.meshes[node.mesh]),light.buffers(light.g.meshes[lightMesh]),node.extras.tile_count);
                tileCount+=node.extras.tile_count;
            }
            const group=stage+'-'+section;
            const entry=describe({name:n,userData:node.extras||{}},stage==='S30'?1:stage==='B12'?2:3);
            if(entry.key==='FLIGHT 05')throw Error('Missing translation: '+n);
            if(!groupMap.has(group))groupMap.set(group,{group,stage,label});
            parts.push({name:n,stage,group,title:entry.title,photo:entry.photo,tag:entry.tag,
                tri:info.tri,block:info.id,mat:stageMatrix.toArray(),bounds,parent:parents[i],light:webNodes.has(n),local:locals[i],tags,extras:node.extras});
        });
    }
    const order={S30:0,HSR:1,B12:2},text=(a,b)=>a===b?0:a<b?-1:1;
    parts.sort((a,b)=>order[a.stage]-order[b.stage]||text(a.group,b.group)||text(a.name,b.name));
    const groups=[...new Set(parts.map(p=>p.group))].map(id=>groupMap.get(id));
    if(tileCount!==stats.tps)throw Error('Number of HD tiles differs from base model');
    if(new Set(parts.map(p=>p.name)).size!==stats.mesh_objects||parts.length!==stats.mesh_objects)throw Error('Unexpected object names');
    if(parts.reduce((x,p)=>x+p.tri,0)!==stats.render_triangles)throw Error('HD triangle total');
    if(parts.filter(p=>p.light).length!==webNodes.size)throw Error('Part index mismatch');
    const rows=[['模型编号','级段','总成分组','部件','Blender 对象名称','上级对象','三角面数（含修改器）','最小 X (m)','最小 Y (m)','最小 Z (m)','最大 X (m)','最大 Y (m)','最大 Z (m)','整箭轻量版也有此对象']];
    for(const [i,p] of parts.entries()){
        p.id='P'+String(i+1).padStart(3,'0');
        rows.push([p.id,p.stage,groupMap.get(p.group).label,p.title,p.name,p.parent,p.tri,...p.bounds,p.light?'是':'否']);
    }
    console.log('Full detail:',groups.length,'groups,',parts.length,'objects,',blocks.length,'packed meshes,',compressed,'bytes');
    return {markup:scripts.join('\n'),manifest:JSON.stringify({blocks,groups,parts}).replace(/</g,'\\u003c'),csv:asCSV(rows)};
}
module.exports=make;

