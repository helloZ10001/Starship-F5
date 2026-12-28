// The labels address mesh groups in the model, not real serial numbers.
const codes={
    S03:['船体内环框',37],S04:['船体内纵向加强筋',37],S13:['环焊缝填缝毡',35],S16:['搭接缝与边缘固定销',6],
    S28:['焊接检查标记',33],S64:['飞船热盾紧固件',21],S65:['飞船尾舱内框架',21],
    B03:['筒体内环框',39],B04:['筒体内纵向加强筋',39],B26:['顶端连接件',23],
    B64:['助推器热盾紧固件',45],B65:['助推器动力舱内框架',40],
    H03:['环体焊接座与紧固件',36],H07:['挡板紧固件',9],I13:['内部加强件固定座',39],
    B01:['不锈钢筒段',11], B02:['环向与纵向焊缝',15],
    B05:['下部贮箱封头',40],B06:['贮箱共底',39],B07:['上部贮箱封头',22],B08:['贮箱中心结构',39],
    B12:['筒段识别标记',11],B20:['舵轴支座与驱动器',23],B21:['回收销与稳定支座',43],
    B22:['顶部加强筋',7],B23:['导向斜面',18],B24:['排气口与顶部撑架',22],B25:['前裙加强筋',17],
    B27:['上封头服务面板',22],B28:['驱动机构与支撑架',23],B29:['顶部线束与接头',23],
    B30:['贮箱环带与通风口',15],B31:['外部双管与固定座',11],B32:['线槽与设备罩',15],
    B33:['地面服务快断接口',44],B34:['尾部仪表组件',44],B40:['尾部加强筋',14],
    B41:['尾部通风口与紧固件',14],B42:['机舱热盾边框',45],B43:['发射台接口罩',14],
    B44:['防护罩边缘与把手',45],B45:['下部环带附件',14],B61:['发动机舱热盾',13],
    B62:['发动机舱套环',12],B63:['径向加强件与整流罩',45],
    S01:['不锈钢筒段',3],S02:['环向与纵向焊缝',16],S05:['下部贮箱封头',37],
    S06:['贮箱共底',37],S07:['上部贮箱封头',38],S08:['贮箱中心结构',37],
    S10:['鼻锥钢壳',5],S11:['鼻锥分片与焊缝',5],S12:['检验与定位标记',33],
    S14:['翼根整流罩基座',24],S15:['伸缩密封条',42],S20:['头部遥测设备与相机',5],
    S21:['载荷舱门与锁扣',16],S22:['检修盖与天线面板',16],S23:['线槽与外露管束',41],
    S24:['电子设备罩与通风口',41],S25:['飞船地面服务接口',41],S26:['检修口与排气口',16],
    S27:['固定座与仪表',41],S30:['飞船编号',5],S61:['飞船发动机舱热盾',10],S62:['发动机舱套环',21],
    S63:['径向加强件与整流罩',21],S66:['级间接口与推力裙段',7],S67:['裙段桁架与锁座',21],
    H01:['热分离环排气窗',48],H02:['法兰、纵筋与立柱',48],H04:['分离锁座',36],
    H05:['锥形挡板',48],H06:['挡板径向桁架',9],
    T01:['不锈钢基板',31],T02:['焊接底座',31],T03:['弹性固定销',31],
    T04:['开孔烧蚀层',29],T05:['隔热毡',29],
    I01:['头部贮箱与球形容器',38],I02:['吊架与气瓶',38],I03:['销轴与卡环',38],
    I04:['头部双管',38],I05:['货舱环形导轨',38],I06:['吊装架与斜撑',38],
    I07:['设备线束',38],I08:['检修紧固件',38],I09:['设备外壳',38],
    I10:['内部拉杆与加强筋',39],I11:['贮箱内壁管路',39],I12:['贯穿管套筒',39]
};
const engine=[
    ['Clamps','管夹与紧固件',46],
    ['Accessory','附件线束',47],['Bell &','喷管与内衬',26],['Bell manifolds','喷管集管',26],
    ['Controllers','控制盒与固定架',47],['Flexible','柔性隔热裙',45],['Flight looms','外接线束',47],
    ['Housing','机匣附件',46],['Loom clamps','线束夹箍',47],['Pipework','金属管路',28],
    ['Upper','动力头机匣',46],['Individual','发动机护罩',45]
];
const surfaces=[
    ['Fairing','整流罩隔热瓦标记',42],
    ['Actuator','驱动器与安装座',24],['Cuff','翼根隔热毡',42],['Hinge','铰链套环',34],
    ['Horn','整流罩骨架',24],['Overlapping','搭接密封条',42],['Leeward','背风面钢板',5],
    ['Moving','可动铰耳',34],['Radiused','圆角包边',6],['Spot','焊点与面板接缝',24],['Tapered','翼面骨架',5]
];
export function describe(ob,group){
    let n=ob.name.trim().replace(/\.\d{3}$/,'');
    const info=(key,title,photo,tag='')=>({key,title,photo,tag});
    const head=n.slice(0,3),code=n.split(/\s+\/\s+/),m=n.match(/^(B12|S30)\s+\/\s+(RV?-\d+)/);
    const detail=code.at(-1).trim();
    if(m){
        const vac=m[2].startsWith('RV');
        const [,part,photo]=engine.find(r=>detail.startsWith(r[0]))||['','猛禽发动机',25];
        const key=group===5?(vac?'RAPTOR VACUUM':'RAPTOR 2'):(m[1]+'  /  '+m[2]);
        return info(key,part,vac&&photo===26?27:photo,vac?'真空型':'海平面型');
    }
    if(n.startsWith('TPS.')){
        let which=n.slice(4,6);
        return info('TPS  /  '+which,n.includes('Retention')?'固定卡槽':n.includes('Porous')?'多孔内衬':'陶瓷隔热瓦',
            n.includes('Glazed')?32:30,which==='00'?'中心瓦':'周边瓦');
    }
    if(n.startsWith('Insulation'))return info('S30  /  TPS',(n.includes('Body')?'筒段':'鼻锥')+'瓦下隔热层',35);
    if(head==='TPS'){
        if(n.includes('Nose cap'))return info('S30  /  TPS','鼻帽隔热瓦',6);
        let wing=n.includes('Fore.')?'前翼':n.includes('Aft.')?'后翼':'';
        let region=wing?(n.includes('hinge')?'铰链':n.includes('horn')?'整流罩':''):(n.includes('Nose')?'鼻锥':'筒段');
        const count=ob.userData.tile_count??n.match(/(\d+)\s+(tiles|pieces)/)?.[1];
        return info('S30  /  TPS',wing+region+'隔热瓦',region==='筒段'?33:wing&&region?42:6,count?'本组 '+count+' 片':'');
    }
    if(/^(Fore|Aft)\./.test(n)){
        const [,tag,photo]=surfaces.find(r=>detail.startsWith(r[0]))||['','翼面',5];
        const fore=n.startsWith('Fore');
        return info('S30  /  '+code[0].toUpperCase(),tag,!fore&&photo===5?3:photo,fore?'前翼':'后翼');
    }
    if(/^G\d/.test(n)&&detail.startsWith('Joint'))return info('B12  /  '+code[0],'栅格舵焊缝',17);
    if(/^G\d/.test(n))return info('B12  /  '+code[0],detail.includes('axle')?'栅格舵根部转轴':'栅格舵与菱形格栅',detail.includes('axle')?23:17);
    if(/^C\d/.test(n)){
        const inside=/(vessels|rack)/i.test(n);
        if(detail.startsWith('Retainers'))return info('B12  /  '+code[0],'整流罩固定件',15);
        return info('B12  /  '+code[0],inside?'气瓶与固定架':detail.startsWith('Vents')?'整流罩通风口':detail.startsWith('Service')?'整流罩检修面板':'整流罩与方形天线',inside?40:15);
    }
    if(n.startsWith('S12   Nose'))return info('S30  /  S12','鼻锥内框架',38);
    if(n.startsWith('B30   Dome'))return info('B12  /  B30','穹顶盖板紧固件',22);
    if(n.startsWith('I05a'))return info('CUT  /  I05a','货舱连续支撑环',38,'结构示意');
    if(n.startsWith('I09'))return info('CUT  /  I09','设备外壳 '+n.slice(-2),38,'结构示意');
    if(codes[head]){
        const [name,photo]=codes[head];
        const pre=['S30','B12','HSR','TPS','CUT']['SBHTI'.indexOf(n[0])];
        const k=pre===head?pre:pre+'  /  '+head;
        return info(k,name,head.startsWith('I')&&group===1?38:photo,ob.userData.interior?'结构示意':'');
    }
    return info('FLIGHT 05',n.slice(0,30),1);
}
