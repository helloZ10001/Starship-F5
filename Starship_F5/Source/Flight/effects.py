"""Editable 3D optical effects for the illustrative Flight 5 scenes.

All features are drawn in local space. Multiple emissive, transparent shells
give long sight lines, independently scrolling detail and real parallax.
The surfaces and keyframes do not describe engine or aerodynamic performance.
"""
import bpy,math,numpy as np
from math import sin,cos,pi,sqrt,exp
from geometry import mark,object_at,anchor,clamp,lerp,TAU,D,Z
from nodes import Graph
from shots import END,body

S30_RISE=[(1,0),(77,0),(87,.085),(94,.511),(105,1.),(115,1.26),(128,1.11),(159,.94),(248,1.04),(300,1.)]
VENT=[(1,0),(83,0),(92,.14),(107,.74),(113,.95),(126,1.04),(141,.53),(158,.19),(196,.027),(225,0),(300,0)]
ENTRY=[(1,.1),(39,.36),(95,.59),(133,.78),(182,.95),(233,1.03),(276,.824),(300,.559)]
def material(name,col):
    ma=bpy.data.materials.new('Lumen    /    '+name)
    ma.diffuse_color=(*col,.18)
    ma.cycles.emission_sampling='NONE'
    g=Graph(ma)
    att=g.n('Attribute','Shell coordinates')
    att.attribute_name='plume'
    return ma,g,att.outputs['Vector']

def glow(g,color,strength):
    g.tag('合成   /   Additive emission')
    emission=g.n('Emission','Radiance')
    g.feed(emission,0,color);g.feed(emission,1,strength)
    through=g.n('BsdfTransparent','Clear')
    through.inputs['Color'].default_value=(1.,1.,1.,1.)
    add=g.n('AddShader')
    g.feed(add,0,through.outputs[0]);g.feed(add,1,emission.outputs[0])
    out=g.n('OutputMaterial','Surface')
    g.feed(out,0,add.outputs[0])
    g.layout()

def surface(tag,c,par,ma,radial,rows,evalpoint,loop=True):
    n=radial if loop else radial+1
    v=[];f=[];attr=[]
    for y in range(rows+1):
        for x in range(n):
            pos,field=evalpoint(x/radial,y/rows)
            v.append(pos);attr.append(field)
            if x<radial and y<rows:
                a=y*n+x;b=y*n+(x+1)%n
                f.append((a,b,b+n,a+n))
    mesh=bpy.data.meshes.new(tag)
    mesh.from_pydata(v,[],f)
    mesh.update()
    assert not mesh.validate(verbose=False),tag
    mesh.materials.append(ma)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    mesh.attributes.new(name='plume',type='FLOAT_VECTOR',domain='POINT').data.foreach_set('vector',np.asarray(attr,'f').ravel())
    return assign(tag,c,par,mesh)

def assign(tag,c,par,mesh):
    obj=object_at(tag,mesh,c,par)
    obj['flight_fx']='OPTICAL'
    obj.visible_shadow=False;obj.visible_diffuse=False;obj.visible_volume_scatter=False
    obj.display_type='WIRE'
    return obj

def light(tag,c,par,pos,radius,color,watts,profile=None):
    lamp=bpy.data.lights.new(tag,'POINT')
    lamp.color=color
    lamp.shadow_soft_size=radius
    lamp.energy=watts
    if profile:
        for frame,k in profile:
            lamp.energy=watts*k
            lamp.keyframe_insert(data_path='energy',frame=frame,group='Intensity')
    ob=object_at(tag,lamp,c,par,pos)
    ob['flight_fx']='BOUNCE'
    return ob

def cells(g,p):
    normal=g.n('NewGeometry','Shell')
    g.tag('纹理   /   Flow')
    t=g.components(p)[2]
    travel=g.value('Travel   /   流动',0,[(1,0),(99,-3.6),(202,-7.1),(300,-10.6)])
    adv=g.off(g.prod(p,(1.1,1.1,4.2)),g.xyz(0,0,travel))
    detail=g.noise(adv,4.1,3.,.571,.145)
    incidence=g.m('ABSOLUTE',g.dot(normal.outputs['Normal'],normal.outputs['Incoming']))
    edge=g.ramp(incidence,.83,.016)
    return t,adv,detail,edge

def exhaust_material(ship,layer):
    label=('S30' if ship else 'B12')+('   /   Violet core','   /   Blue mantle','   /   Gold fringe')[layer]
    ma,g,p=material(label,(.575,.255,1.))
    t,adv,fine,edge=cells(g,p)
    g.tag('色温   /   Flame')
    pulse=g.noise(adv,1.085,2.8,.562,.185)
    if layer==0:
        col=g.blend((.588,.575,1.),(.413,.206,1.),g.ramp(t,.027,.375))
        col=g.blend(col,(1.,.342,.117),g.ramp(t,.339,.847))
        core=g.add(g.mul(g.pow(g.ramp(t,.28,.0),2.7),6.52),g.mul(g.pow(g.inv(t),3.94),1.02))
        gain=g.mul(core,g.mad(pulse,1.385,.435))
    elif layer==1:
        col=g.blend((.074,.211,.998),(.368,.139,.78),g.ramp(t,.03,.624))
        col=g.blend(col,(1.,.28,.108),g.ramp(pulse,.483,.776))
        field=g.add(g.mul(g.ramp(fine,.262,.786),.66),g.mul(pulse,.6))
        gain=g.mul(g.pow(g.inv(t),2.14),g.mul(field,.582))
    else:
        col=g.blend((.397,.233,1.),(1.,.284,.051),g.ramp(t,.032,.612))
        field=g.add(g.mul(g.ramp(fine,.184,.763),.81),g.mul(pulse,.533))
        gain=g.mul(g.pow(g.inv(t),2.66),g.mul(g.pow(field,1.6),.25))
    cutoff=g.ramp(t,.0,.035)
    falloff=g.pow(g.inv(edge),1.13 if layer==0 else 1.788)
    flecks=g.ramp(g.add(pulse,fine),.519,1.45)
    gain=g.mul(g.mul(gain,cutoff),g.mul(falloff,g.mad(flecks,1.72,.188)))
    if ship:
        gain=g.mul(gain,g.value('Ignition   /   点火',1.,S30_RISE))
        # Distance is keyed from the two roots, in metres from the bell exit.
        # Fade out before the trailing assembly intersects the expanding shell.
        clear=[]
        for f in [*range(1,END,3),END]:
            p,q,r,b=body(0,f)
            gap=(p-r).dot(q@Z)
            clear.append((f,max(.626,.626+.973*gap)))
        gap=g.value('Free length   /   级间间距',0,clear)
        z=g.components(g.n('TexCoord','Local distance').outputs['Object'])[2]
        k=g.m('DIVIDE',g.mul(z,-1.),gap)
        gain=g.mul(gain,g.ramp(k,1.,.758))
    glow(g,col,gain)
    return ma

def jets(c,engines):
    cache={};shaders={}
    for root in engines:
        n=root['engine_index']
        ship=root.parent.get('component')=='ship'
        if not ship and n>3:continue
        kind=root['bell']
        vac=kind=='Vacuum'
        code=('S30' if ship else 'B12')+'   /   %02d'%n
        rad=1.116 if vac else .518
        for j in range(3):
            name=code+('   Core','   Mantle','   Fringe')[j]
            label=ship,vac,j
            if label in cache:
                assign(name,c,root,cache[label])
                continue
            if (ship,j) not in shaders:shaders[ship,j]=exhaust_material(ship,j)
            def model(x,t):
                # The first few rings close toward the glowing centre of the
                # throat. All three layers start inside the steel bell.
                a=x*TAU
                d=max(0.,(t-.063)/.937)
                reach=(1.22 if vac else 1.)*(1.35 if not ship else 1.)
                z=lerp(.312*rad,0.,clamp(t/.063))-d*(14.,21.,23.)[j]*reach
                r0=rad*(.8,.917,.963)[j]
                base=lerp(r0*(.011 if not j else .65),r0,clamp(t/.063))
                wave=sin(5*a+12*d)*.101+sin(13*a-10*d)*.059+sin(29*a+11*d)*.023
                r=base+d*reach*(1.7,4.05,5.86)[j]*(1.+wave)
                return (r*cos(a),r*sin(a),z),(cos(a),sin(a),t)
            obj=surface(name,c,root,shaders[ship,j],68,46,model)
            cache[label]=obj.data
        light(code+'   Light',c,root,(0,0,-.414*rad),rad*.69,(.712,.609,1.),76*rad*rad,S30_RISE if ship else None)

def vent_material(j):
    ma,g,p=material('Hot stage   /   Sheet %d'%(j+1),(1.,.374,.151))
    t,adv,noise,edge=cells(g,p)
    x,y,_=g.components(p)
    g.tag('火光   /   Vent')
    rip=g.noise(adv,2.67,3.5,.616,.21)
    angle=g.m('ARCTAN2',y,x)
    fan=g.m('COSINE',g.mul(angle,96))
    lane=g.mad(g.mul(fan,g.ramp(t,.374,.056)),.334,.776)
    fringe=g.noise(g.prod(adv,(5.6,5.6,1.24)),1.64,2.6,.59,.384)
    pix=g.mul(g.ramp(fringe,.27,.745),g.ramp(rip,.252,.701))
    patch=g.add(g.mul(pix,.783),g.mul(noise,.551))
    col=g.blend((1.,.65,.346),(1.,.221,.067),g.ramp(t,.092,.831))
    col=g.blend(col,(.566,.381,.94),g.mul(g.ramp(rip,.454,.673),.71))
    cover=g.pow(g.ramp(t,.997,.135),3.53)
    gain=g.mul(g.mul(cover,g.mad(patch,1.328,.049)),lane)
    gain=g.mul(gain,g.mad(edge,-.87,1.))
    glow(g,col,g.mul(gain,g.value('In the ring   /   级间',1.,[(i,v*(1.67 if j<2 else .823)) for i,v in VENT])))
    return ma

def ring(c,par):
    for j in range(4):
        z0=(.553,1.45,.651,1.38)[j]
        def arc(x,t):
            a=x*TAU
            rough=sin(a*7+5*t+j*2)*.224+cos(a*21-j*4-6*t)*.182+cos(a*44+6*t)*.061
            r=2.62+t*(9.6+1.16*j)+t*t*rough
            slope=(-1.49,.734,2.31,-2.11)[j]
            z=z0+(t-.142)*(.041+t*slope+rough*2.67)
            return (r*cos(a),r*sin(a),z),(cos(a)*2.03,sin(a)*2.03,t)
        surface('HSR    /    Plume %d'%(j+1),c,par,vent_material(j),256,31,arc)
    for n in range(8):
        a=TAU*n/8
        light('HSR    /    Firelight %02d'%(n+1),c,par,(3.796*cos(a),3.796*sin(a),1),.65,
              (1.,.49,.26),298.,VENT)
        light('HSR    /    Spill %02d'%(n+1),c,par,(5.836*cos(a),5.836*sin(a),.987),1.44,
              (1.,.37,.146),189.,VENT)

def corona(c,par):
    """A continuous emissive medium over the model's actual tangent ogive.

    Distances are used only as coordinates for a colour ramp. This volume is
    an optical effect, with a loose, closed boundary behind the skirt.
    """
    from tiles import START,OGIVE,JOIN,R0,TIP,TIP_R
    ma=bpy.data.materials.new('Lumen    /    Entry   •   airglow')
    ma.cycles.emission_sampling='NONE'
    ma.cycles.volume_sampling='DISTANCE'
    ma.cycles.volume_step_rate=.45
    g=Graph(ma)
    g.tag('01    Local frame    /    局部坐标')
    xyz=g.n('TexCoord','Ship coordinates').outputs['Object']
    x,y,z=g.components(xyz)
    tail=g.pos(g.mul(z,-1.))
    trail=g.mul(tail,g.ramp(tail,.0,10.))
    behind=g.mad(trail,-.528,y)
    radial=g.v('LENGTH',g.xyz(x,behind,0))
    rise=g.pos(g.sub(z,START))
    g.tag('02    Ogive    /    鼻锥外形')
    g0=g.add(radial,OGIVE-R0)
    arc=g.sub(g.v('LENGTH',g.xyz(g0,rise,0)),OGIVE)
    cap=g.sub(g.v('LENGTH',g.xyz(radial,g.sub(z,TIP-TIP_R),0)),TIP_R)
    join=g.m('GREATER_THAN',rise,g.mul(g0,math.tan(JOIN)))
    dist=g.mix(arc,cap,join)
    axis=g.pos(g.sub(z,46.))
    wind=g.m('DIVIDE',g.sub(g.mul(axis,.895),behind),g.add(g.add(axis,radial),.052))
    mask=g.pow(g.ramp(wind,-.308,.892),1.489)
    wave=g.ramp(z,25.,51.5)
    g.tag('03    Wake    /    纹理漂移')
    # Local, deforming noise follows the ship throughout the shot.
    time=g.value('Travel   /   热流',0,[(1,0),(60,4.92),(160,14.41),(241,22.65),(300,30.1)])
    mapped=g.xyz(g.mul(x,.534),g.mul(behind,.42),g.mad(z,.128,time))
    broad=g.noise(mapped,.669,3.15,.586,.44)
    fine=g.noise(g.off(mapped,g.scale((.56,.986,.326),broad)),2.68,3.6,.574,.245)
    billow=g.ramp(g.add(broad,fine),.626,1.395)
    grain=g.sub(billow,.466)
    width=g.mad(trail,.045,1.)
    bulge=g.mad(trail,.137,.173)
    gap=g.m('DIVIDE',g.sub(dist,bulge),width)
    r=g.m('ABSOLUTE',g.sub(gap,g.mul(grain,g.mad(wave,-.262,.526))))
    g.tag('04    Heat rim    /    辉光分布')
    hot=g.m('EXPONENT',g.mul(r,-3.88))
    outer=g.m('EXPONENT',g.mul(r,-1.042))
    hot=g.mul(hot,g.mad(billow,1.368,.404))
    veil=g.mul(outer,g.mul(g.pow(g.add(billow,.023),3.06),.936))
    intensity=g.add(hot,veil)
    scale=g.mul(g.mad(wave,1.466,.97),g.ramp(tail,42.,.0))
    # Face, shock front and the colder free stream share a single gradient.
    g.tag('05    Radiance    /    辐亮度')
    pale=g.m('MINIMUM',g.add(g.mul(wave,.287),g.mul(hot,.73)),1.)
    purple=g.ramp(g.add(gap,g.mul(grain,1.488)),.051,2.116)
    inner=g.blend((1.,.013,.074),(1.,.236,.061),pale)
    color=g.blend(inner,(.151,.057,.994),purple)
    pink=g.mul(g.ramp(gap,-.224,.516),g.ramp(gap,1.881,.567))
    color=g.blend(color,(1.,.027,.491),g.mul(pink,.621))
    temp=g.value('Entry light    /    再入',1.,ENTRY)
    strength=g.mul(g.mul(g.mul(intensity,scale),mask),g.mul(temp,.329))
    # Angular falloff keeps ceramic features visible through the cooler face.
    g.tag('06    Limb    /    掠射边缘')
    direction=g.n('VectorTransform','Sight line    /    视线')
    direction.vector_type='VECTOR';direction.convert_from='WORLD';direction.convert_to='OBJECT'
    g.feed(direction,'Vector',g.n('NewGeometry','Incoming').outputs['Incoming'])
    sight=direction.outputs[0]
    dz=g.mix(g.m('DIVIDE',rise,g0),g.m('DIVIDE',g.sub(z,TIP-TIP_R),g.add(radial,.025)),join)
    normal=g.v('NORMALIZE',g.xyz(x,behind,g.mul(radial,dz)))
    facing=g.m('ABSOLUTE',g.dot(normal,sight))
    correction=g.mul(g.ramp(facing,.094,.739),g.ramp(z,-6.,1.))
    fall=g.mul(correction,g.ramp(gap,2.717,.388))
    strength=g.mul(strength,g.mad(fall,-.929,1.086))
    volume=g.n('VolumePrincipled','Luminous air    /    辉光')
    g.feed(volume,'Emission Color',color);g.feed(volume,'Emission Strength',strength)
    volume.inputs['Density'].default_value=0.
    volume.inputs['Density Attribute'].default_value=''
    volume.inputs['Temperature Attribute'].default_value=''
    g.feed(g.n('OutputMaterial','Volume'),'Volume',volume.outputs[0])
    g.layout()
    vs=[];faces=[]
    rows=[(4.,0.,57.),(8.,0.,53.),(10.9,0.,44.),(11.,0.,0.)]
    for z0 in range(2,49,2):
        rows.append((11.+z0*.225,.528*z0*clamp(z0/10.),-z0))
    n=60
    for j,(radius,slide,z0) in enumerate(rows):
        for col in range(n):
            theta=TAU*col/n
            vs.append((radius*cos(theta),radius*sin(theta)+slide,z0))
            if j+1==len(rows):continue
            a=j*n+col;b=j*n+(col+1)%n
            faces.append((a,a+n,b+n,b))
    faces.extend([tuple(range(n)),tuple(range(len(vs)-1,len(vs)-n-1,-1))])
    mesh=bpy.data.meshes.new('Shock   /   envelope')
    mesh.from_pydata(vs,[],faces);mesh.update()
    assert not mesh.validate(verbose=False)
    mesh.materials.append(ma)
    ob=assign('Entry   /   Continuous envelope',c,par,mesh)
    ob.visible_glossy=False

def wake(tag,c,par,fore,sg,tip,height,shoulder):
    """Wing-attached luminous volumes. Local span changes sign port to starboard."""
    ma=bpy.data.materials.new('Lumen    /    '+tag)
    ma.cycles.emission_sampling='NONE'
    ma.cycles.volume_sampling='DISTANCE'
    ma.cycles.volume_step_rate=.365
    g=Graph(ma)
    g.tag('01    Chord    /    翼弦')
    p=g.n('TexCoord','Panel coordinates').outputs['Object']
    x,y,z=g.components(p)
    span=g.mul(x,sg)
    aft=g.pos(g.mul(z,-1))
    release=g.mul(aft,g.ramp(aft,.0,2.7))
    local=g.mad(release,-.528,y)
    reach=g.mad(release,-.097,span)
    if fore:reach=g.mad(g.ramp(z,shoulder,.05),.699,reach)
    slope=(height-shoulder)/(tip-.311)
    lead=g.mul(g.add(z,g.mad(reach,slope,-height-.311*slope)),1./sqrt(1+slope*slope))
    out=g.sub(reach,tip)
    dist=g.m('MAXIMUM',lead,out)
    r=g.v('LENGTH',g.xyz(g.pos(dist),local,0))
    face=g.ramp(dist,-.77,.069)
    side=g.ramp(local,.306,-.476)
    underneath=g.mad(side,.315,.017)
    edge=g.mix(underneath,1.,face)
    g.tag('02    Wake    /    翼缘尾流')
    tick=g.value('Travel    /    流动',0,[(1,0),(80,9.6),(190,25.5),(300,39.1)])
    flow=g.xyz(g.mul(reach,1.33),g.mul(local,1.16),g.mad(z,.329,tick))
    rough=g.noise(flow,.665,3.55,.6,.322)
    field=g.noise(g.off(flow,g.scale((.5,.385,.641),rough)),2.13,3.28,.597,.417)
    puff=g.ramp(g.add(rough,field),.616,1.34)
    width=g.mad(release,.117,1.)
    gap=g.m('DIVIDE',g.sub(r,.277),width)
    signed=g.sub(gap,g.mad(puff,.236,-.081))
    absolute=g.m('ABSOLUTE',signed)
    core=g.m('EXPONENT',g.mul(absolute,-5.824))
    haze=g.m('EXPONENT',g.mul(absolute,-1.433))
    eta=g.pow(puff,2.225)
    intensity=g.add(g.mul(core,g.mad(puff,1.641,.079)),g.mul(g.mul(haze,eta),1.262))
    e=g.mul(g.ramp(span,-.691,.602),g.pow(g.ramp(aft,21.,.0),1.727))
    peak=g.mad(g.ramp(z,-2.,shoulder),.54,.634)
    g.tag('03    Radiance    /    辐亮度')
    color=g.blend((1.,.044,.081),(1.,.439,.264),g.mul(core,face))
    gas=g.blend((1.,.065,.441),(.224,.066,1.),g.ramp(gap,.35,1.63))
    color=g.blend(color,gas,g.ramp(gap,.044,1.04))
    lum=g.mul(g.mul(g.mul(e,intensity),edge),peak)
    strength=g.mul(lum,g.value('Wing light    /    翼缘',1.,[(f,k*.956) for f,k in ENTRY]))
    volume=g.n('VolumePrincipled','Edge flow    /    翼端流光')
    g.feed(volume,'Emission Color',color);g.feed(volume,'Emission Strength',strength)
    volume.inputs['Density'].default_value=0.
    volume.inputs['Density Attribute'].default_value=''
    volume.inputs['Temperature Attribute'].default_value=''
    g.feed(g.n('OutputMaterial','Volume'),'Volume',volume.outputs[0])
    g.layout()
    vs=[];faces=[]
    rows=[height+4.,shoulder,0.,-1.,-2.,-2.7,-8.,-14.,-21.8]
    for j,h0 in enumerate(rows):
        tail=max(0.,-h0)
        cy=.528*tail*clamp(tail/2.7)
        rad=3.545+.149*tail
        centre=sg*(2.7+.052*tail)
        for i in range(4):
            a,b=((-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.))[i]
            vs.append((centre+a*1.296*rad,cy+b*rad,h0))
            if j<len(rows)-1:
                m=j*4+i;n=j*4+(i+1)%4
                faces.append((m,m+4,n+4,n))
    faces.extend([(0,1,2,3),tuple(range(len(vs)-1,len(vs)-5,-1))])
    mesh=bpy.data.meshes.new(tag+'    /    Volume')
    mesh.from_pydata(vs,[],faces);mesh.update()
    assert not mesh.validate(verbose=False)
    mesh.materials.append(ma)
    ob=assign(tag+'   /    Continuous edge',c,par,mesh)
    ob.visible_glossy=False

def blades(c,controls):
    for idx,par in enumerate(controls):
        fore=bool(par['fore']);sg=int(par['side'])
        tip,height,shoulder=(3.551,6.326,3.088) if fore else (3.27,12.045,7.515)
        tag='Entry   /   '+('Fore' if fore else 'Aft')+('.R' if sg>0 else '.L')
        wake(tag,c,par,fore,sg,tip,height,shoulder)
        light(tag+'  /  Edge light',c,par,(sg*(tip+.789),-.266,shoulder+.317),
              .706,(1.,.135,.169),235.,ENTRY)
        light(tag+'  /  Leading edge',c,par,(sg*1.869,-.687,height-1.145),
              .515,(1.,.184,.113),158.,ENTRY)

def entry(C,ship,controls):
    corona(C('Sheath   /   外层辉光',1),ship)
    blades(C('Trails   /   翼缘辉光',6),controls)
    c=C('Thermal   /   反射光',3)
    for n,p in enumerate(((0,-2.,51.),(2.67,-4.1,48.1),(-2.67,-4.1,48.1),(0,-5.68,42.),(0,-7.2,31.),(0,-7.7,19.),(0,-7.1,6.))):
        light('Entry   /   Heat %02d'%(n+1),c,ship,p,1.25 if n<3 else 2.65,
              (1.,.143,.084) if n<3 else (1.,.058,.199),318. if n<3 else 501.,ENTRY)
    for n in range(2):
        for i,z in enumerate((3.,21.,43.)):
            loc=((n*2-1)*(6.72 if i==1 else 8.04),.0,z)
            light('Entry   /   Spill %d.%d'%(n+1,i+1),c,ship,loc,2.21,(1.,.102,.234),
                  551. if i!=1 else 338.,ENTRY)

def halation(sc,k):
    tree=bpy.data.node_groups.new('%d   Luminous edges'%(k+16),'CompositorNodeTree')
    sc.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=tree.nodes.new('CompositorNodeRLayers');src.scene=sc
    src.location=(0,0)
    halo=tree.nodes.new('CompositorNodeGlare');halo.location=(284,0)
    halo.label='Light spread    /    辉光'
    halo.width=229
    for title,value in [('Type','Fog Glow'),('Quality','Medium'),('Threshold',(1.45,2.25,.816)[k]),
        ('Size',(.346,.21,.516)[k]),('Strength',(.532,.28,.62)[k]),('Smoothness',.31)]:
        halo.inputs[title].default_value=value
    out=tree.nodes.new('NodeGroupOutput');out.location=(617,0)
    tree.links.new(src.outputs['Image'],halo.inputs['Image'])
    tree.links.new(halo.outputs['Image'],out.inputs['Image'])
    sc.render.use_compositing=True

def build(sc,k,stages,controls,engines,C):
    if k==0:
        jets(C('Exhaust   /   尾焰',1),engines)
        ring(C('Interstage   /   级间火光',6),stages['HSR'])
    elif k==2:
        sc.cycles.volume_max_steps=112
        sc.cycles.volume_step_rate=1.32
        entry(C,stages['S30'],controls)
    halation(sc,k)
    sc.cycles.transparent_max_bounces=56
