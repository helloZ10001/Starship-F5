"""Low-profile industrial scale cues for the launch site.
Counts and positions in the surrounding set are pictorial.
"""
from yard import *

def tanks(c,p):
    yard=Mesh('concrete')
    yard.box((.19,115.41,-.109),(67.16,43.36,.508),'concrete')
    base=Mesh('concrete');body=Mesh('vessel');work=Mesh('joint');clips=Mesh('teal')
    # One module built in local axes, then repeated with linked mesh data.
    profile=[(2.47*cos(i*D),-12.51+1.616*sin(i*D)) for i in (-88.,-73.,-57.,-43.,-29.,-15.,-7.,0.)]
    profile+=[(r,-y) for r,y in reversed(profile)]
    ax=(X,-Z,Y)
    body.lathe(profile,'vessel',count(44,20),base=Z*3.765,axes=ax)
    for j in range(9):
        d=3.117*(j-4)
        body.ring(2.463,2.497,d-.044,d+.044,'insulation',count(40,20),Z*3.765,ax)
    for s in (-1,1):
        a=8.427*s
        base.box((0,a,.296),(4.04,1.697,.428),'lightcrete')
        base.box((0,a,.623),(3.369,1.387,.456),'post')
        base.box((0,a,.892),(3.761,1.55,.091),'rail')
        body.ring(2.466,2.556,a-.616,a+.616,'enamel',count(40,20),Z*3.765,ax)
        for t in (-1,1):
            base.box((1.388*t,a,1.533),(.374,1.069,1.284),'post')
            base.beam(P(1.562*t,a,.931),P(.422*t,a,1.386),.74,.247,Z,'steel')
        block=P(0,s*13.986,3.765)
        work.flange(block+Y*(s*.581),Y*s,.61,.656,'insulation',count(20),8)
        work.flange(block+Y*(s*.797),Y*s,.524,.197,'vessel',count(20))
        for t in (-1,1):
            pipe(work,[(t*.83,s*13.701,3.11),(t*.83,s*14.914,3.11),
                 (t*1.133,s*15.23,1.453),(t*1.187,s*15.31,.617)],.184,'cond',.51)
            work.rod((t*.821,s*14.214,3.11),(t*.821,s*14.274,3.11),.248,'rail',count(20))
        work.cyl(.277,6.149,6.681,'cond',16,(0.,s*10.94))
        work.cyl(.38,6.678,6.801,'enamel',16,(0.,s*10.94))
        clips.rod((.396,s*10.94,6.24),(.397,s*10.94,6.916),.067,'teal',10)
    work.box((.566,.008,6.186),(.61,22.455,.137),'steel')
    for i in (-1,1):
        if not g.WEB:guard(work,P(.53+i*.352,-11.1,6.21),P(.53+i*.352,11.13,6.21),.891,2.21,'steel','post')
        else:work.box((.53+i*.352,.015,6.621),(.055,22.387,.894),'steel')
    for y in [-3.41,6.47]:
        work.rod((-1.36,y,5.624),(-1.36,y,7.428),.091,'rail',10)
        clips.cyl(.177,7.311,7.523,'teal',10,(-1.36,y))
    for mesh,title,bev in [(body,'P06   Storage   /   Insulated shell',0.),(work,'P07   Storage   /   Service platform',0.),
                       (base,'P08   Storage   /   Cradles',.021),(clips,'P09   Storage   /   Relief details',0.)]:
        ob=mesh.finish(title+'  01',c,p,loc=P(-28.92,114.63),bevel=bev)
        for i in range(1,10):
            instance(ob,title+'  %02d'%(i+1),c,p,loc=P(-28.92+i*6.4,114.63))
    # Transverse service racks in front of the tank row.
    lines=Mesh('pipe')
    for s in (-1,1):
        for j in range(4):
            y=114.63+(15.289+.627*j)*s
            z=.661 if j==0 else 1.017
            lines.rod((-31.08,y,z),(33.74,y,z),.243-j*.018,'enamel' if j%2==0 else 'pipe',count(14))
            for k in range(9):lines.rod((-28.03+k*7.539,y,z),(-27.956+k*7.539,y,z),.291,'rail',12)
        for x in range(-31,34,4):
            lines.box((x,114.63+16.28*s,.529),(.215,2.839,.309),'web')
            yard.box((x,114.63+16.28*s,.325),(.658,3.235,.482),'lightcrete')
        yard.box((-.18,114.63+20.245*s,.826),(66.872,.61,1.44),'lightcrete')
    # Service trench along the ramp and over a culvert, below the road.
    for i in range(6):
        x=14.43+i*.754
        pipe(lines,[(x,96.528,1.077),(x,95.917,1.077),(x,93.94,-1.016),(x,74.36,-1.016),
                (x,71.34,1.217),(x,66.3,1.217),(x,52.1,1.217),(x,34.274,1.217),
                (x,29.211,1.145),(x,26.07,-1.06)],.291-.021*i,['enamel','insulation','rail'][i%3],.912)
        for k in range(7):
            y=33.097+5.611*k
            lines.rod((x,y,1.217),(x,y+.153,1.217),.344-i*.021,'joint',14)
    for y in np.arange(31.5,71.274,4.2):
        lines.box((16.187,y,.426),(5.26,.522,.817),'concrete')
        lines.box((16.187,y,.825),(5.41,.51,.182),'rail')
    for j in range(3):
        x=14.437+j*1.731
        pipe(lines,[(x,39.21,1.19),(x,39.21,2.105+j*.43),(10.813,39.21,2.105+j*.43),
            (7.911,38.315,2.105+j*.43),(5.249,36.852,2.105+j*.43)],.176,'pipe',.611)
    yard.finish('P10   Storage berms and slabs',c,p,bevel=.026)
    lines.finish('P11   Surface rack and transverse headers',c,p)

def shelters(c,p):
    # Precast service room. Corrugated roll-up doors, louvers, stairs and bollards.
    r=Mesh('concrete');a=Mesh('lightcrete');b=Mesh('rail');d=Mesh('cond')
    r.box((0,0,.268),(13.77,24.6,.527),'lightcrete')
    r.box((0,.52,2.689),(12.696,22.168,4.467),'concrete')
    r.box((0,.4,5.024),(13.469,22.752,.374),'concrete')
    r.box((0,.4,5.25),(13.168,22.52,.129),'asphalt')
    for s in (-1,1):
        for i in range(7):
            y=-9.46+3.373*i
            a.box((6.362*s,y,2.748),(.156,.214,4.135),'lightcrete')
        for i in range(6):
            y=-7.842+i*3.373
            a.box((6.363*s,y,2.697),(.102,3.016,3.923),'post')
            if i in (1,2,5):
                a.box((6.454*s,y,3.434),(.104,2.42,.927),'wash')
                for k in range(6):
                    b.box((6.537*s,y,3.053+.157*k),(.149,2.338,.062),'rib')
        for y in (-9.824,4.387,11.15):
            pipe(d,[(s*6.336,y,5.11),(s*6.793,y,5.01),(s*6.841,y,4.732),
              (s*6.841,y,.34),(s*7.219,y,.03)],.134,'rail',.166)
    for i,(x,wide) in enumerate(((-3.66,3.8),(.895,3.94),(4.349,1.256))):
        h=3.635 if i<2 else 2.363
        z=.531+h*.5
        a.box((x,-10.601,z),(wide+.194,.126,h+.136),'rail')
        a.box((x,-10.681,z),(wide,.083,h),'door')
        b.box((x,-10.776,.564),(wide,.128,.138),'graphite')
        if i<2:
            for j in range(22):
                b.box((x,-10.729,.639+.16*j),(wide-.08,.042,.047),'post')
        else:
            b.box((x,-10.741,2.248),(.988,.087,.931),'rail')
            b.box((x,-10.795,2.235),(.881,.029,.833),'lens')
            b.box((x+.371,-10.77,1.476),(.322,.085,.091),'rail')
        flood(d,(x,-10.839,h+.873),-Y-Z,.453,'lamp')
    for x in [-5.941,-1.41,3.187,5.429]:
        a.cyl(.144,.45,1.562,'railYellow',12,(x,-11.498))
        for z in (.796,1.175):b.cyl(.148,z,z+.163,'graphite',12,(x,-11.498))
    a.box((0,-12.465,.287),(12.281,.344,.366),'concrete')
    for j in range(2):
        y=-4.12+j*7.752
        a.box((2.383,y,6.03),(3.871,5.064,1.367),'rib')
        a.box((2.383,y,6.743),(4.026,5.253,.125),'steel')
        for s in (-1,1):
            d.cyl(.869,6.777,6.931,'wash',20,(2.228,y+1.168*s))
            d.cyl(.808,6.928,6.95,'graphite',20,(2.228,y+1.168*s))
            for h in range(9):
                b.box((2.221,y+1.168*s+.157*(h-4),6.965),(1.492,.051,.042),'rail')
        for j1 in range(22):
            b.box((.428,y+(j1-11)*.202,6.124),(.064,.067,1.008),'wash')
        pipe(d,[(.947,y,5.623),(-1.14,y,5.698),(-1.133,y,5.21)],.296,'cond',.471)
    ladder(b,(-6.77,-3.746,.465),(-6.77,-3.746,6.177),-X)
    guard(b,P(-6.421,-9.848,5.301),P(-6.421,-4.26,5.301))
    guard(b,P(-6.421,-3.212,5.301),P(-6.421,10.814,5.301))
    items=[(r,'P12   Service building   /   Walls',.045),(a,'P13   Services   /   Hatches',.011),
           (b,'P14   Services   /   Hardware',0.),(d,'P15   Services   /   Drainpipes and vents',0.)]
    for mesh,title,bev in items:
        obj=mesh.finish(title,c,p,loc=P(44.046,35.272),bevel=bev)
        for i in range(3):instance(obj,title+' • '+str(i+2),c,p,loc=P(43.661+15.194*i,114.607),rot=(0,0,pi))
    # Short concrete blast walls, tapered sides and lifting eyes.
    a=Mesh('concrete');b=Mesh('rail')
    for x0,x1,y in [(-40,-13,57.614),(21.,51.,18.311),(22.,46.,-21.151),(-41.,-25.,-18.34)]:
        n=int((x1-x0)/3.431)
        for i in range(n):
            x=lerp(x0,x1,(i+.5)/n);L=(x1-x0)/n-.038
            def corners(z,w):return [P(x+s*L*.5,y+t*w*.5,z) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            hi=2.67 if y>0 else 1.355
            a.loft([corners(z,w) for z,w in ((.053,1.211),(.416,1.212),(.721,.482),(hi,.309))],'concrete')
            for s in (-1,1):
                b.donut(P(x+s*.942,y,hi-.054),Y,.148,.027,'steel',12,6)
                if i in (0,n-1):
                    a.box((x+s*(L*.5-.273),y-.199,hi-.277),(.175,.04,.36),'padmark')
    a.finish('P16   Freestanding baffles',c,p,bevel=.021)
    b.finish('P17   Eyes',c,p)

def cabinet(c,p):
    a=Mesh('door');b=Mesh('rail');d=Mesh('post')
    for s in (-1,1):
        a.box((s*1.564,.021,.214),(.226,1.216,.193),'rail')
        a.box((s*1.564,.021,.307),(.416,1.278,.136),'post')
    a.box((0,0,.086),(4.073,1.943,.228),'concrete')
    b.box((0,0,.413),(3.81,1.227,.136),'wash')
    b.box((0,0,2.484),(3.891,1.31,.135),'rail')
    a.box((0,.034,1.494),(3.739,1.08,2.117),'door')
    for i in range(4):
        x=(i-1.5)*.921
        b.box((x,-.526,1.447),(.902,.033,1.871),'rail')
        a.box((x,-.557,1.447),(.868,.043,1.838),'enamel')
        b.box((x+.301,-.612,1.49),(.048,.109,.392),'graphite')
        d.box((x,-.578,1.909),(.441,.013,.121),'hazard' if i==1 else 'teal')
        d.box((x+.265,-.584,2.227),(.153,.032,.095),'lens')
        for k in range(5 if not g.WEB else 2):
            d.box((x,-.587,.638+k*.051),(.651,.042,.023),'rail')
        pipe(d,[(x,.412,.57),(x,.417,.267),(x,.731,.218),(x,.733,-.199)],.066,'graphite')
    for m,label,bev in [(a,'P18   Cabinets   /   Plinths',.016),(b,'P19   Cabinets   /   Frames',.008),
                        (d,'P20   Cabinets   /   Vents',0)]:
        ob=m.finish(label+'  01',c,p,loc=P(-19.82,44.,0.),bevel=bev)
        for j,(x,y,rot) in enumerate([(-15.478,44.,0.),(-11.12,44.,0.),(26.36,43.,-90.),
            (26.36,38.1,-90.),(43.34,-9.77,-90.),(43.34,-4.5,-90.),(-33.829,14.13,90.),
            (-33.829,9.702,90.),(-33.829,5.31,90.)]):
            instance(ob,label+'  %02d'%(j+2),c,p,loc=P(x,y,0.),rot=(0,0,rot*D))
    # Field lighting stanchions outside the vehicle silhouette.
    a=Mesh('steel');b=Mesh('rail');lanterns=Mesh('rail')
    for i,(x,y,z) in enumerate([(-32.481,-14.17,5.94),(36.517,-13.66,5.77),
                 (-32.016,48.334,9.3),(33.711,53.812,10.82),(-29.817,92.118,12.662),
                 (37.142,86.745,13.11),(-45.143,143.491,10.94)]):
        a.box((x,y,.726),(1.472,1.482,1.524),'concrete')
        a.cyl(.262,1.044,z,'post',12,(x,y),.146)
        b.cyl(.322,1.47,1.551,'rail',12,(x,y))
        for j in range(3):
            a.cyl(.281-.042*j,z*(.374+j*.249),z*(.374+j*.249)+.091,'rail',12,(x,y))
        b.box((x,y,z),(2.12,.242,.248),'rail')
        for j in (-1,0,1):
            pt=P(x+.783*j,y,z+.316)
            flood(lanterns,pt,P(-x,-y,-17.),.592,'lamp')
            b.rod(pt-Z*.34,pt,.056,'web',8)
        if i>=4:beacon(lanterns,P(x,y,z+.612))
    a.finish('P21   Area lighting   /   Posts',c,p,bevel=.023)
    b.finish('P22   Area lighting   /   Collars',c,p)
    lanterns.finish('P23   Area lighting   /   Lamps',c,p)
def build(c,p):
    tanks(c,p);shelters(c,p);cabinet(c,p)
    mark('Perimeter equipment ready')
