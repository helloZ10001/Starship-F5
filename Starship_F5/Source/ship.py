"""Starship S30 • dorsal fittings, flaps and stage overview."""
from geometry import *
import geometry as g
import shell, tiles, flaps

def curved_plate(m,path,a0,thick,mat,offset=.009,cone=False,base=4.50):
    path=clean2(path)
    if area2(path)<0:path=path[::-1]
    def vertex(x,z,r):
        rad=tiles.radius(z) if cone else base
        angle=a0+x/rad
        return C(angle,rad+offset+r,z)
    # Subdivide the two broad faces into strips before conforming to the cylinder.
    nz=max(z for x,z in path)-min(z for x,z in path)
    w=max(x for x,z in path)-min(x for x,z in path)
    x0=min(x for x,z in path);z0=min(z for x,z in path)
    nx=max(1,ceil(w/.146))
    joined={}
    def face(verts):
        ix=[]
        for v in verts:
            coord=tuple(round(x,6) for x in v)
            if coord not in joined:joined[coord]=m.loop([v])[0]
            ix.append(joined[coord])
        m.face(ix,mat,True)
    for i in range(nx):
        strip=clip(clip(path,-1,0,-x0-w*i/nx),1,0,x0+w*(i+1)/nx)
        strip=clean2(strip)
        if len(strip)<3:continue
        face([vertex(x,z,thick) for x,z in strip])
        if not g.WEB:face([vertex(x,z,0) for x,z in strip[::-1]])
    for (x,z),(xx,zz) in zip(path,path[1:]+path[:1]):
        steps=max(1,ceil(hypot(xx-x,zz-z)/.14))
        for j in range(steps):
            q=[(lerp(x,xx,f/steps),lerp(z,zz,f/steps)) for f in (j,j+1)]
            v=[vertex(u,s,0) for u,s in q]+[vertex(u,s,thick) for u,s in q[::-1]]
            m.patch(v,mat)

def dorsal(c,p):
    m=Mesh('rib')
    for sg in [-1,1]:
        for angle,z,size,h in [(23.9,43.63,.626,.641),(36.2,43.63,.626,.641),(28.5,46.47,.346,.232)]:
            a=pi+sg*D*angle
            for d,t,width,ma in [(0,.026,.102,'ring'),(.025,.041,.047,'graph'),(.066,.008,0,'sensor')]:
                curved_plate(m,round_rect(0,z,size+width,h+width,.038,2),a,t,ma,d,True)
            if not g.WEB:
                for x in [-.5,.5]:
                    for y in [-.5,.5]:
                        zz=z+y*(h-.024);rr=tiles.radius(zz);ang=a+(size-.024)*x/rr
                        m.bolt(C(ang,rr+.074,zz),radial(ang),.009)
        for ang,z in [(39.6,40.22),(49.2,38.84)]:
            a=pi+sg*ang*D
            q=round_rect(0,z,.318,.462,.102,2)
            curved_plate(m,q,a,.044,'titan',.002,True)
            curved_plate(m,inset(q,.029),a,.008,'sensor',.043,True)
        shell.lens_box(m,pi+sg*D*35.2,45.76,tiles.radius(45.76),-.64,.65)
        shell.raised_letters('S30  /  Nose serial  '+('L' if sg<0 else 'R'),'S30',.435,pi+sg*D*37.16,38.865,lambda z:tiles.radius(z)+.0047,p,c)
        # Tiny fittings near the lower edge of the ogive.
        for x in (17.5,28.6):
            a=pi+sg*D*x;u,v,_=basis(a)
            for z in (35.71,35.82):
                m.flange(C(a,4.55,z),u,.049,.069,'titan',16)
                m.bolt(C(a,4.551,z),u,.023)
        for z in (40.82,41.93):
            a=pi+sg*D*14.25
            shell.port(m,a,z,.049,tiles.radius(z),True,.038,14)
    m.finish('S20   Nose telemetry & cameras',c,p)
    # Close-fitted payload dispenser door with curved ends and separate lip.
    slot=Mesh()
    z=30.94
    for ma,extra,r0,h in [('weld',.19,.0,.018),('ring',.107,.018,.018),('recess',.05,.036,.015),('lid',0,.051,.014)]:
        curved_plate(slot,round_rect(0,z,7.42+extra,.987+extra,.48+extra*.5,12),pi,h,ma,r0)
    for a0 in [-.782,.782]:
        slot.sleeve(pi+a0,4.563,z,.32,.033,.023,'titan',4)
        slot.sleeve(pi+a0,4.586,z,.078,.017,.009,'bright',3)
    for a in [i*.116+pi for i in range(-5,6)]:
        slot.sleeve(a,4.558,z+.511,.23,.042,.031,'rib',3)
        slot.rod(C(a-.025,4.597,z+.525),C(a+.025,4.597,z+.525),.018,'bright',9)
        if not g.WEB:
            for j in [-1,1]:slot.bolt(C(a+j*.017,4.589,z+.51),radial(a),.010)
    for i in range(5):
        a=(i-2)*.28+pi;u,v,_=basis(a)
        q=C(a,4.553,z-.513)
        slot.poly([(-.009,-.082),(.144,-.055),(.042,.298),(-.007,.298)],q-.024*v,u,Z,v*.048,'titan')
        slot.box(q+u*.043,(.101,.19,.056),'ring',(u,v,Z))
        slot.rod(q-v*.108+u*.084,q+v*.108+u*.084,.027,'gunmetal',12)
        for b in (-1,1):slot.bolt(q+u*.092+b*v*.082,u,.013)
    if not g.WEB:
        for i in range(-30,31):
            for h in [-.568,.568]:
                a=pi+i*.0234
                slot.rod(C(a,4.52,z+h),C(a,4.532,z+h),.011,'titan',6)
        for sg in [-1,1]:
            for j in [-1,1]:
                a=pi+sg*.39
                slot.rbox(a,4.524,z+j*.908,(.04,.23,.143),'ring')
                slot.rod(C(a,4.552,z+j*.908),C(a,4.632,z+j*.908),.072,'titan',8)
    slot.finish('S21   Closed dispenser hatch • latches & lip',c,p)
    a=pi-.324
    m=Mesh()
    z=27.07
    shell.belt(m,25.63,.575,108,4.50,1.89,4.397)
    u,v,_=basis(a)
    base=C(a,4.5,z)
    shell.port(m,a,z,.537,4.50,True,.086,64)
    m.rod(base+.045*u,base+.089*u,.515,'graph',64)
    m.rod(base+.089*u,base+.097*u,.441,'sensor',64)
    if not g.WEB:
        for ca,sa in circle(24):m.bolt(base+.089*u+(v*ca+Z*sa)*.479,u,.013)
        for sg in [-1,1]:
            q=base+.097*u+sg*.189*v
            m.box(q,(.038,.028,.554),'washer',(u,v,Z))
            m.bent([q-Z*.10,q-Z*.10+.063*u,q+Z*.10+u*.063,q+Z*.10],.015,'ring',9,.036)
    for z in [27.22,27.58]:shell.port(m,a-.31,z,.099,4.5,True,.062,20)
    for z in [27.31,28.38]:
        for b in [pi+.091,pi+.216]:
            m.flange(C(b,4.539,z),radial(b),.055,.057,'titan',12)
    for ang in [pi-.013,pi+1.13]:
        for s,offset,ma in [(1.19,.004,'halo'),(1.05,.019,'ring'),(1,.032,'black')]:
            path=[(s*x,28.61+s*t) for x,t in [(-.231,-.246),(0,-.446),(.231,-.246),(.231,.255),(0,.445),(-.231,.255)]]
            curved_plate(m,path,ang,.017,ma,offset)
        if not g.WEB:
            for dx in [-.065,.065]:
                m.rbox(ang+dx,4.518,28.61,(.025,.048,.52),'weld')
    for sg in [-1,1]:
        shell.port(m,pi+sg*.434,24.88,.16,4.5,True,.084,24)
        shell.lens_box(m,pi+sg*.822,29.32,4.51,-.94,.85)
    m.finish('S22   Access cover, antenna tiles & payload belt',c,p)

def avionics(c,p):
    race=Mesh()
    # Distinctly offset duct and the run of bare small tubes next to it.
    a=pi+.1135
    for z0,z1 in [(1.66,20.81),(20.81,27.11)]:
        n=ceil((z1-z0)/1.12)
        race.sleeve(a,4.492,z0/2+z1/2,.453,z1-z0,.036,'titan',5)
        for i in range(n):
            z=lerp(z0,z1,(i+.5)/n)
            h=(z1-z0)/n
            race.sleeve(a,4.515,z,.351,h-.015,.095,'lid' if i%4 else 'skin',5)
            for sg in [-1,1]:
                race.sleeve(a+sg*.043,4.522,z,.032,h-.022,.028,'ring',1)
                if not g.WEB:
                    for j in [-1,1]:race.bolt(C(a+sg*.033,4.61,z+.423*j*h),radial(a),.012)
    a=pi-.005
    for i,(offset,z0,z1,r) in enumerate([(-.082,1.69,26.83,.027),(.005,1.84,27.1,.046),(.085,1.76,26.91,.023)]):
        a0=a+offset/4.5
        shell.cable_leg(race,a0,z0,z1,4.615,.79,r,mat='ring' if i!=2 else 'gunmetal')
        race.bent([C(a0,4.615,z1-.022),C(a0,4.615,z1+.187),C(a0+.047,4.62,z1+.42),C(a0+.047,4.467,z1+.42)],r,'ring',count(14,7),.087)
        race.bent([C(a0,4.615,z0+.022),C(a0,4.615,z0-.055),C(a0+.054-i*.013,4.718,1.21)],r,'ring',count(14,7),.052)
    for z in (3.41,5.46,7.34,9.24,16.14,18.43,20.03,24.18):
        race.rbox(a,4.631,z,(.161,.248,.152),'titan')
        race.rod(C(a,4.688,z),C(a,4.74,z),.077,'ring',18)
    for z in (1.79,4.47,5.55,11.77,14.09,20.61,24.42):
        race.rbox(a+.082,4.578,z,(.156,.151,.18),'rib')
        race.rbox(a+.082,4.657,z,(.018,.123,.14),'gunmetal')
    for z0,z1 in [(1.82,6.91),(7.01,7.45)]:
        shell.cable_leg(race,pi+.27,z0,z1,4.557,.575,.021)
    race.finish('S23   Raceway & exposed services',c,p)
    vent=Mesh()
    # Instrument enclosures, thermally isolated vent bosses and optical recesses.
    for a,z,w,h,depth in [(3.325,20.14,.657,.763,.244),(3.276,21.13,.404,1.000,.21),(3.334,25.73,.646,.677,.186),(2.962,1.807,.585,1.017,.268),(3.262,5.818,.294,.532,.216),(3.515,17.94,.315,.499,.142),(2.251,6.28,.375,.438,.089)]:
        base=C(a,4.483,z)
        u,v,_=basis(a)
        for dist,mult,m in [(0,1.16,'weld'),(.038,1.,'rib'),(depth-.026,.93,'titan'),(depth,.857,'skin')]:
            vent.poly(round_rect(0,0,w*mult,h*mult,.085,2),base+u*dist,v,Z,u*(depth-.04 if dist==.038 else .042),m)
        for j in [-1,1]:
            for k in [-1,1]:
                vent.bolt(base+u*(depth+.042)+v*(w*.33*j)+Z*(h*.33*k),u,.015)
        if not g.WEB:
            for i in (-1,0,1):
                q=base+v*(w*.27*i)
                vent.bent([q+u*depth*.52-Z*(h*.46),q+u*depth*.53-Z*(h*.67),q+u*.079-Z*(h*.82),q-Z*(h*.82)],.017,'hose',8,.08)
    for a,z,r in [(3.503,19.32,.184),(3.619,18.99,.084),(3.567,18.34,.072),(3.627,17.43,.088),(2.51,8.48,.377),(3.98,8.10,.31),(4.066,5.41,.156),(3.915,4.11,.139),(3.692,11.01,.14),(2.49,34.91,.086)]:
        shell.port(vent,a,z,r,4.501,r<.23,.095,32)
    for sg in (-1,1):
        shell.sensor(vent,pi+sg*.934,6.07,.33,.48)
        shell.lens_box(vent,pi+sg*.617,3.423,4.521,-.91)
    for i in range(17):
        a=pi+(i-8)*.147
        if abs(a-pi)<.174:continue
        vent.sleeve(a,4.502,3.077,.107,.288,.022,'rib',2)
        vent.sleeve(a,4.524,3.086,.068,.172,.013,'graph',2)
    for z in [1.736,3.635,4.154]:
        vent.arc(1.71,4.57,4.498,4.52,z,z+.057,'ring',100)
    vent.finish('S24   Avionics housings, vents & covers',c,p,bevel=.004)
    qd=Mesh()
    a=pi+.065
    qd.sleeve(a,4.486,1.195,1.288,1.822,.14,'weld',16)
    qd.sleeve(a,4.612,1.195,1.221,1.736,.063,'graph',16)
    qd.rbox(a,4.685,1.126,(.185,1.146,1.475),'rib')
    for z,x,r in [(.889,-.241,.204),(.889,.241,.204),(1.337,0,.154),(1.39,.331,.083),(1.39,-.331,.083),(1.669,0,.074),(.545,.211,.064),(.545,-.211,.064)]:
        base=C(a,4.76,z)+tangent(a)*x;axis=radial(a)
        qd.flange(base+axis*.149,axis,r,.149,'titan',24,8)
        qd.rod(base+axis*.145,base+axis*.16,r*.73,'black',20)
        qd.donut(base+axis*.16,axis,r*.76,.011,'ring',20,6)
        if not g.WEB:qd.rod(base+axis*.16,base+axis*.164,r*.46,'gunmetal',20)
    for sg in [-1,1]:
        qd.rbox(a,4.825,1.044,(.158,.072,1.449),'ring',.553*sg)
        for j in range(8):
            qd.bolt(C(a,4.905,.425+.175*j)+tangent(a)*(.551*sg),radial(a),.02)
    qd.finish('S25   Ship service umbilical',c,p,bevel=.005)

def surface_hardware(c,p):
    panel=Mesh('satin');rail=Mesh('ring');inspection=Mesh('halo')
    z=10.527
    a=pi+.449
    u,v,w=basis(a)
    base=C(a,4.50,z)
    # Belly-side offset service opening. The outline and small capped fitting
    # match the visible outline in close photos. No internal valve mechanism.
    path=[(-.51,-.142),(-.492,-.286),(-.322,-.391),(.241,-.391),
          (.387,-.211),(.387,.173),(.264,.304),(-.287,.304),(-.482,.153)]
    flange=[(x,z+y) for x,y in path]
    for delta,th,finish,offs in [(0,.012,'weld',.001),(.019,.008,'spun',.012)]:
        curved_plate(panel,inset(flange,delta),a,th,finish,offs)
    shell.port(panel,a,z,.154,4.511,True,.098,count(48,24))
    q=base+u*.078
    panel.ring(.047,.095,0,.069,'gunmetal',count(36,16),q,(v,w,u),.004)
    panel.ring(.052,.102,.055,.074,'ring',count(36,16),q,(v,w,u),.003)
    panel.rod(q+u*.048,q+u*.071,.044,'black',20)
    for ca,sa in circle(8):
        panel.bolt(q+u*.073+(v*ca+w*sa)*.082,u,.007)
    r=base-v*.318-Z*.149
    panel.box(r+u*.043,(.116,.155,.237),'titan',(u,v,Z))
    panel.flange(r+u*.144,u,.093,.058,'gunmetal',count(32,12),8)
    panel.rod(r+u*.140,r+u*.182,.055,'ring',10)
    panel.rod(r+u*.18,r+u*.199,.025,'black',6,s=False)
    for j in range(2):
        x=r+v*(.028+j*.038)-Z*.073
        panel.bent([x+u*.119,x+u*.149-Z*.061,x-v*.048+u*.129-Z*.113,
                    x-v*.04+u*.032-Z*.152,x-v*.027-Z*.161],.012,'hose' if j else 'titan',9,.028)
    for sign in (-1,1):
        for line in (-1,1):
            k1=a+sign*.063
            q=C(k1,4.526,z+.146+line*.043)
            panel.box(q,(.023,.11,.031),'halo',basis(k1))
            if not g.WEB:panel.bolt(q+.009*radial(k1),radial(k1),.012)
    # A chamfered inspection cover above the raceway.
    a=pi+.1135
    z=12.36
    u,v,w=basis(a)
    path=[(-.609,-.37),(-.338,-.564),(.34,-.564),(.615,-.37),
          (.615,.364),(.34,.564),(-.338,.564),(-.609,.364)]
    for inset_m,d,th,ma in [(0,-.064,.17,'rib'),(.025,.105,.038,'halo'),(.046,.142,.018,'skin')]:
        panel.poly(inset(path,inset_m),C(a,4.5+d,z),v,Z,u*th,ma)
    panel.poly(round_rect(0,0,.56,.91,.044,3),C(a,4.656,z),v,Z,u*.028,'satin')
    for sg in (-1,1):
        panel.rbox(a,4.681,z,(.034,.022,.894),'weld',sg*.284)
        panel.rbox(a,4.613,z,(.093,.104,.274),'titan',sg*.642)
        panel.rod(C(a,4.697,z)+v*(.588*sg),C(a,4.635,z)+v*(.675*sg),.034,'ring',10)
        panel.bolt(C(a,4.696,z)+v*(.588*sg),u,.027)
        for j in [-1,1]:
            rail.rbox(a,4.614,z+j*.751,(.042,.387,.037),'ring')
            rail.rbox(a,4.623,z+j*.612,(.021,.038,.123),'gunmetal',.152*sg)
    if not g.WEB:
        outline=inset(path,.076)
        for (x,y),(x1,y1) in zip(outline,outline[1:]+outline[:1]):
            n=ceil(hypot(x1-x,y1-y)/.127)
            for k in range(n):
                panel.bolt(C(a,4.659,z)+v*lerp(x,x1,k/n)+Z*lerp(y,y1,k/n),u,.012)
        for j in range(-3,4):
            for sg in (-1,1):
                panel.bolt(C(a,4.685,z)+v*(sg*.242)+Z*j*.135,u,.009)
        for j in (-1,1):
            rail.rbox(a,4.687,z+.382*j,(.004,.123,.041),'darkink')
            rail.rbox(a,4.692,z+.382*j,(.003,.092,.018),'lid')
    panel.finish('S26   Inspection cover & recessed vent',c,p,bevel=.002)
    # Interrupted bands, weld witnesses and small clamping plates around the hatch.
    a=pi-.005
    for k in range(22):
        z=2.46+k*1.082
        rail.rbox(a,4.666,z,(.027,.272,.033),'ring')
        for sg in (-1,1):
            x=a+sg*.028
            rail.rbox(x,4.571,z,(.19,.037,.033),'titan')
            if not g.WEB:
                rail.bolt(C(x,4.682,z),radial(x),.012)
                rail.rbox(x,4.503,z,(.022,.147,.134),'weld')
    q=C(a+.019,4.615,11.363)
    rail.lathe([(.044,-.186),(.069,-.145),(.126,-.092),(.145,-.021),(.138,.042),
                (.098,.122),(.054,.14),(.043,.199)],'titan',count(32,14),q)
    rail.ring(.135,.155,-.028,-.014,'ring',32,q)
    for h in [-.52,-.33,.34]:
        rail.ring(.04,.068,h-.031,h+.028,'halo',20,q)
    for sg in (-1,1):
        a=pi+sg*.013
        for j in range(6):
            x=a+.0501
            z=28.334+j*.112
            rail.sleeve(x,4.495,z,.120,.029,.022,'halo',3)
            if not g.WEB:rail.bolt(C(x,4.521,z),radial(x),.011)
    for sign in (-1,1):
        a=pi+sign*.774
        for j in range(-7,8):
            t=j*pi/15
            pos=a+sign*.142*cos(t)
            h=30.94+.668*sin(t)
            rail.sleeve(pos,4.495,h,.046,.029,.019,'titan',2)
            if not g.WEB:rail.bolt(C(pos,4.513,h),radial(pos),.009)
    rail.finish('S27   Retainers & instrument details',c,p)
    if g.WEB:return
    # A few irregular rows of tiny tack marks and tags echo the features on S30.
    rng=random.Random(9245)
    for h,steps in [(25.22,54),(25.987,54),(30.22,60),(31.664,60),(33.01,53),(34.84,51)]:
        for j in range(-steps,steps+1):
            a=pi+j*.017
            if h<26 and abs(a-pi)<.178:continue
            z=h+rng.uniform(-.008,.008)
            ma=rng.choice(['halo','halo','titan','weld'])
            inspection.sleeve(a,4.493,z,.048,.015,.014,ma,2)
            for sg in (-1,1):
                t=a+sg*.0036
                inspection.rod(C(t,4.505,z),C(t,4.511,z),rng.uniform(.006,.011),'halo',6)
    for k in (-1,1):
        a=pi+k*.841
        for j in range(10):
            t=a+j*.021*k
            for f in [-1,1]:
                z=30.94+f*(.752+.301*(.5-.5*cos(pi*j/9)))
                inspection.sleeve(t,4.498,z,.029,.102,.011,'halo',3)
                for sg in [-1,1]:
                    inspection.rod(C(t,4.505,z+sg*.037),C(t,4.516,z+sg*.037),.011,'titan',8)
    # Generic small paint labels. No registration or manufacturer ID is implied.
    for idx,(a,h) in enumerate([(pi-.39,27.794),(pi-.423,27.674),(pi+.317,12.681),(pi+.398,10.017)]):
        inspection.sleeve(a,4.50,h,.249,.089,.008,'white',4)
        inspection.sleeve(a,4.508,h,.215,.062,.004,'warning' if idx==0 else 'darkink',4)
        for k in range(12):
            if k in (3,8):continue
            x=a+(k-5.5)*.0035
            inspection.sleeve(x,4.512,h,.011,.014+.022*rng.random(),.002,'white',1)
    inspection.finish('S28   Weld witnesses & inspection tags',c,p)

def build(c,p,controls):
    hull=collection('S1  /  Flight shell    船体',c,5)
    shell.roll(hull,p,True)
    tiles.cone(hull,p)
    shell.bulkheads(collection('S2  /  Internal volumes    贮箱示意',c,8),p,True)
    t=tiles.thermal(collection('S3  /  Thermal protection    防热瓦',c,4),p)
    t+=flaps.build(collection('S4  /  Control surfaces    襟翼',c,4),p,controls)
    p['tile_count_model']=t
    ext=collection('S5  /  Leeward systems    舱门及管线',c,5)
    dorsal(ext,p)
    avionics(ext,p)
    surface_hardware(ext,p)
    # Leeward registration. The covered raceway is left of the bare pipes
    # when viewing the ship squarely from the stainless side.
    for ob in ext.objects:
        if ob.type!='MESH' or not ob.name.startswith(('S22','S23','S24','S25','S26','S27','S28')):continue
        ob.data.transform(Matrix.Diagonal((-1.,1.,1.,1.)))
        ob.data.flip_normals()
        ob.data.update()
    mark('Ship external details complete')

