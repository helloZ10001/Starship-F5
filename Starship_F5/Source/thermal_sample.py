"""A seven-tile display section. The construction is schematic and flattened.
The seven example tiles are NOT counted again in the vehicle statistics.
"""
from geometry import *
import geometry as g
import studio
from mathutils.geometry import delaunay_2d_cdt

SCENE='07   •   TPS   /   热防护分层'
SHOTS=[
 ('29_TPS_layers',(0,0,.263),(28,17),1.19,4200,3620,0,2.21,1),
 ('30_TPS_back',(0,0,.78),(14,19),.403,3880,3176,-10,1.20,220),
 ('31_TPS_pins',(0.,-.037,.018),(27,22),.223,3976,2776,13,.93,1),
 ('32_TPS_fitted',(0,0,-.007),(30,51),.955,3940,3080,2,1.89,76)
]
PITCH=TAU*4.56/118
HEX=PITCH/sqrt(3)
POINTS=[O]+[V((x*PITCH,y*PITCH,0)) for x,y in circle(6)]
PINS=[C(TAU*k/3,.069) for k in range(3)]
def outline():
    # Cancel shared hexagon edges, leaving one continuous outer contour.
    edges=set()
    for center in POINTS:
        loop=[]
        for i in range(6):
            u=center+C(pi*i/3,HEX)
            loop.append((round(u.x,6),round(u.y,6)))
        for a,b in zip(loop,loop[1:]+loop[:1]):
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    assert len(edges)==18,len(edges)
    next_pt=dict(edges);pt=min(next_pt)
    path=[]
    for k in range(len(edges)):
        path.append(pt)
        pt=next_pt[pt]
    assert pt==path[0] and len(set(path))==len(path)
    return path

def punched(m,edge,holes,r,lo,hi,mat,sides):
    coords=[];links=[];gaps=[]
    def loop(vs):
        k=len(coords)
        coords.extend(V(p) for p in vs)
        links.extend((k+j,k+(j+1)%len(vs)) for j in range(len(vs)))
    loop(edge)
    for pos in holes:
        x,y=pos.x,pos.y
        gaps.append((x,y))
        loop([(x+u*r,y+v*r) for u,v in circle(count(40,16))])
    vs,_,fs,*_=delaunay_2d_cdt(coords,links,[],1,.0000001)
    ls=m.loop([(x,y,lo) for x,y in vs]);hs=m.loop([(x,y,hi) for x,y in vs])
    rim=set()
    def inside(x,y):
        f=False
        for (x1,y1),(x2,y2) in zip(edge,edge[1:]+edge[:1]):
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:f=not f
        return f
    for face in fs:
        x,y=sum((vs[k] for k in face),V((0,0)))/len(face)
        if not inside(x,y) or any((x-xx)**2+(y-yy)**2<(r-.000003)**2 for xx,yy in gaps):continue
        m.face([hs[k] for k in face],mat)
        m.face([ls[k] for k in face[::-1]],mat)
        for pair in zip(face,face[1:]+face[:1]):
            if pair[::-1] in rim:rim.remove(pair[::-1])
            else:rim.add(pair)
    assert len(rim)==len(links)
    for u,v in rim:m.face([ls[u],ls[v],hs[v],hs[u]],sides,u>=len(edge))

def rounded(width,height,rad=.003):
    r=width/sqrt(3)-rad*2/sqrt(3)
    pts=[]
    for j in range(6):
        a=j*TAU/6;ctr=C(a,r,height)
        n=count(6,3)
        pts.extend(ctr+C(a+pi/3*(i/n-.5),rad) for i in range(n+1))
    return pts

def tile(c,par,i):
    body=Mesh();core=Mesh('porous');grip=Mesh('titan')
    w=PITCH-.0046
    tint=['tile0','tile2','tile3','tile1','tile6','tile4','tile0'][i]
    body.loft([rounded(w-.033,.029),rounded(w-.027,.022),rounded(w-.023,.0014),rounded(w-.020,.0004),
               rounded(w-.005,.0004),rounded(w-.002,.002),rounded(w,.0105),rounded(w,.0423),rounded(w-.002,.045),rounded(w-.006,.0465)],
        tint,bandmats=['porous','porous','porous','porous','porous','graph',tint,'tpsedge',tint])
    body.ids[-2]=body.palette['porous']
    # The lower face is an open pocket with a three-armed white core.
    for j,loc in enumerate(PINS):
        u,v,_=basis(j*TAU/3)
        t=u*.070
        for s in (-1,1):
            poly=[(.001,.006),(.115,.006),(.116,.018),(.075,.024),(.034,.022),(.001,.015)]
            core.poly(poly,O+Z*.0016,u,v*s,Z*.028,'porous')
            grip.box(t+v*(s*.008)+Z*.003,(.091,.004,.003),'ring',(u,v,Z))
            grip.box(t+v*(s*.006)+Z*.010,(.091,.002,.014),'gunmetal',(u,v,Z))
            for x in (.035,.104):
                grip.rod(u*x+v*s*.012+Z*.002,u*x+v*s*.012-Z*.0001,.0023,'washer',count(14,6))
        grip.box(t+Z*.022,(.099,.016,.004),'nozzle',(u,v,Z))
        for x in (.016,.116):
            core.box(u*x+Z*.0155,(.015,.021,.028),'porous',(u,v,Z))
        # Three branches on the unglazed underside.
        mid=-u*.049
        core.box(mid+Z*.023,(.101,.009,.015),'porous',(u,v,Z))
        grip.ring(.0026,.0055,.018,.021,'titan',count(32,10),loc)
    core.cyl(.0208,.001,.0294,'porous',count(64,22))
    core.cyl(.0114,.0008,.0021,'fabric',count(40,14))
    body.finish('TPS.%02d    Glazed ceramic envelope'%i,c,par)
    core.finish('TPS.%02d    Porous support'%i,c,par,bevel=.00135,segments=3)
    grip.finish('TPS.%02d    Retention slots'%i,c,par,bevel=.00031)
def plates(c,steel,ablator,blanket):
    edge=outline()
    holes=[p+q for p in POINTS for q in PINS]
    base=Mesh('skin');hardware=Mesh('ring');weld=Mesh('halo')
    base.extrude([(u,v,-.008) for u,v in edge],Z*.008,'skin')
    # Independent three-pin steel pedestals. Each fastener is made of two spring leaves.
    for i,pos in enumerate(holes):
        u,v,_=basis((i%3)*TAU/3)
        for a,b,z,ma in [(.014,.017,.00009,'halo'),(.0104,.014,.00013,'weld'),(.0097,.0104,.00042,'bronze')]:
            weld.ring(a,b,.00001,z,ma,count(36,14),pos)
        weld.torus(.0094,.00084,.00062,'titan',count(44,16),6,pos)
        hardware.rod(pos,pos+Z*.0017,.0095,'ring',count(36,16))
        hardware.rod(pos+Z*.0013,pos+Z*.0065,.0052,'gunmetal',count(32,12))
        hardware.ring(.0048,.0059,.0023,.0048,'ring',count(28,10),pos)
        for s in (-1,1):
            pts=[(.0006,.0052),(.0021,.0052),(.0023,.0201),(.0041,.0247),(.0041,.027),(.0016,.0304),(.00039,.0304),(.0024,.0266),(.0024,.0254),(.0006,.021)]
            hardware.poly(pts,pos-u*.0021,v*s,Z,u*.0042,'ring')
            if not g.WEB:
                hardware.rod(pos-u*.0022+v*s*.0024+Z*.0259,pos+u*.0022+v*s*.0024+Z*.0259,.00063,'gunmetal',10)
    base.finish('T01    Brushed steel substrate',c,steel,bevel=.00065,segments=3)
    weld.finish('T02    Stud welds',c,steel)
    hardware.finish('T03    21 spring clips',c,steel,bevel=.00012)
    m=Mesh()
    punched(m,edge,holes,.0105,0,.00475,'char','mat')
    m.finish('T04    Ablative layer • punched apertures',c,ablator,bevel=.000195)
    m=Mesh();holesmat=Mesh('fabric')
    punched(m,edge,holes,.0079,0,.00675,'weave','porous')
    if not g.WEB:
        for pos in holes:
            holesmat.torus(.0083,.00051,.00655,'fabric',36,6,pos)
        for a,b in zip(edge,edge[1:]+edge[:1]):
            pa,pb=V((*a,0)),V((*b,0))
            v=Z.cross((pb-pa).normalized())
            for i in range(25):
                t=pa.lerp(pb,(i+.5)/25)+Z*.00686
                holesmat.rod(t+v*.0008,t+v*.003,.00032,'whitecer',6)
    m.finish('T05    Felt & retaining mesh',c,blanket,bevel=.00045)
    holesmat.finish('T06    Edge binding',c,blanket)

def create(sc,web=False):
    c=collection('TPS   /   七片局部样件   •   schematic',sc.collection,3)
    parent=anchor('TPS  /  DETAIL',c,size=.03)
    parent['component']='sample'
    def make(no,label,layer,base,travel):
        sub=collection('%02d  /  '%no+label,c,no+1)
        root=anchor('Sample  /  '+label,sub,parent,loc=(0,0,base+travel),size=.024)
        root['component']='layer'
        root['layer']=layer
        root['rest_m']=base
        root['lift_m']=travel
        return sub,root
    metal,steel=make(1,'Steel & clips   钢壳与固定销','steel',0.,0.)
    black,ablator=make(2,'Ablator   烧蚀层','char',.0005,.147)
    cloth,blanket=make(3,'Felt   纤维毡','felt',.0057,.302)
    skin,surface=make(4,'Tiles   陶瓷瓦','tile',.0133,.456)
    plates(metal,steel,ablator,blanket)
    if not web:
        # Re-link batched meshes to the appropriate physical layer.
        for ob in list(metal.objects):
            if ob.parent not in (ablator,blanket):continue
            dest=black if ob.parent==ablator else cloth
            dest.objects.link(ob);metal.objects.unlink(ob)
    widgets=[]
    for i,pos in enumerate(POINTS):
        seat=anchor('Ceramic   %02d'%i,skin,surface,loc=pos,size=.018)
        seat['component']='coupon' if i==0 else 'petal'
        seat['slot']=i
        tile(skin,seat,i)
        widgets.append(seat)
    centre=widgets[0]
    def key(obj,prop,idx,keys):
        for frame,val in keys:
            getattr(obj,prop)[idx]=val
            obj.keyframe_insert(data_path=prop,index=idx,frame=frame,group='Layer separation')
    for ob in [ablator,blanket,surface]:
        base=ob['rest_m'];raised=base+ob['lift_m']
        key(ob,'location',2,[(1,raised),(10,raised),(75,base),(104,base),(167,raised),(300,raised)])
    key(centre,'location',2,[(1,.120),(26,.120),(74,0.),(103,0.),(160,.12),(175,.145),(206,.316),(245,.316),(286,.12),(300,.12)])
    key(centre,'rotation_euler',0,[(1,0.),(185,0.),(218,-2.04),(238,-2.04),(274,0.),(300,0.)])
    for frame,label in [(1,'分层  /  LAYERS'),(76,'合装  /  SEATED'),(167,'展开  /  LIFT'),(220,'背部槽位  /  UNDERNEATH')]:
        sc.timeline_markers.new(label,frame=frame)
    sc.frame_set(1)

def sample(src):
    sc=bpy.data.scenes.new(SCENE)
    studio.configure(sc);sc.world=src.world
    sc.render.filepath='//Views/TPS.png';sc.frame_end=300
    sc['About / 说明']='平面化展示样件，厚度、间距、背面卡槽和销钉外形按照片推测。第 76 帧合装，第 220 帧查看背面。'
    sc.cycles.device=src.cycles.device
    sc.view_settings.exposure=-.54
    create(sc)
    c=collection('TPS   /   Studio',sc.collection,6)
    def area(label,loc,r,h,energy,col):
        data=bpy.data.lights.new(label,'AREA')
        data.shape='RECTANGLE';data.size=r;data.size_y=h;data.energy=energy;data.color=col
        ob=object_at(label,data,c,loc=loc)
        ob.rotation_euler=(V(loc)-Z*.271).to_track_quat('Z','Y').to_euler()
        ob.hide_viewport=True
    area('TA • ceramic',(-.52,-.723,1.12),.39,.94,21,(.99,.905,.80))
    area('TB • edge',(.752,.58,.929),.56,.57,19,(.757,.88,1.))
    area('TC • lower',(.675,-.297,.252),.127,.55,7,(.65,.802,1.))
    area('TD • bounce',(-.46,-.21,-.42),.68,.38,4,(.895,.917,1.))
    for i,row in enumerate(SHOTS):
        cam=studio.camera(c,*row)
        cam.hide_viewport=True
        if i==0:sc.camera=cam;sc.render.resolution_x=row[4];sc.render.resolution_y=row[5]
    return sc

def isolate(sc,num):
    for obj in sc.objects:
        if obj.type!='MESH':continue
        if num==30:obj.hide_render=obj.parent.get('component')!='coupon'
        elif num==31:obj.hide_render=obj.parent.get('layer')!='steel'
        else:obj.hide_render=False
