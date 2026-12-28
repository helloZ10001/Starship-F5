"""S30 body flaps. A fixed bearing frame carries a separately pivoted blade."""
from geometry import *
from tiles import put_tile,tile_id,radius,witness
import geometry as g

def panel_tiles(c,blade,key,outline,depth,sign,rng):
    limit=inset(outline,.096)
    pitch=.231
    step=pitch*sqrt(3)/2
    n=0
    mesh=Mesh('mat')
    def mapper(x,z,d):return (sign*x,-depth(x)-d,z)
    for j in range(1+ceil(max(z for x,z in outline)/step)):
        y=.04+j*step
        for i in range(19):
            x= (i+.5*(j%2))*pitch
            poly=[(x+u,y+v) for u,v in [(0,-step*2/3),(pitch/2,-step/3),(pitch/2,step/3),
                                       (0,step*2/3),(-pitch/2,step/3),(-pitch/2,-step/3)]]
            poly=clip_poly(poly,limit)
            if sign<0:poly.reverse()
            if not poly or abs(area2(poly))<.0014:continue
            def xyz(u,v,d):return mapper(sign*u,v,d)
            # Mirror input coordinates, leaving the winding in the outward direction.
            n+=int(put_tile(mesh,[(sign*u,v) for u,v in poly],xyz,tile_id(rng),
                        .050+rng.uniform(-.0009,.0009),.0004,.004))
    mesh.finish('TPS  /  '+key+' blade  ·  '+str(n)+' tiles',c,blade,props={'tile_count':n,'zone':'Flaps'})
    return n

def edge_cover(m,a,b,w,d,sgn,depth,rng):
    x,z=a
    u,v=b
    p=V((sgn*x,0,z));q=V((sgn*u,0,v))
    along=(q-p).normalized()
    out=(along.cross(Y)*sgn)*-1
    # e.g. an outer vertical edge (along +Z) has an outward normal sign*X
    length=(q-p).length
    def ring(t,s):
        ctr=p.lerp(q,t)
        h=depth(abs(ctr.x))
        return [ctr+out*(w*cx+s)+Y*((h+.035+s)*cy-.016) for cx,cy in circle(12 if not g.WEB else 8)]
    def loft(loops,mat):
        if sgn<0:loops=[lp[::-1] for lp in loops]
        m.loft(loops,mat,True)
    loft([ring(0,-.015),ring(1,-.015)],'graph')
    steps=round(length/.213)
    for i in range(steps):
        gap=.003/length
        ta=i/steps+gap;tb=(i+1)/steps-gap
        if g.WEB:loft([ring(ta,0),ring(tb,0)],tile_id(rng))
        else:
            loft([ring(ta,-.002),ring(ta+gap,0),ring(ta+2*gap,0),ring(tb-2*gap,0),ring(tb-gap,0),ring(tb,-.002)],tile_id(rng))

def flap(c,parent,side,fore,controls):
    sg=side
    f=fore
    key=('Fore' if f else 'Aft')+'.'+('R' if sg>0 else 'L')
    label=('F' if f else 'A')+('R' if sg>0 else 'L')
    rng=random.Random(431 if f else 777)
    origin=(sg*(4.986 if f else 4.973),-.028,37.53 if f else .135)
    lean=-sg*(.166 if f else 0)
    base=anchor('Bearing  /  '+key,c,parent,origin,(0,lean,0),.48)
    blade=anchor('Flap  /  '+key,c,base,size=.84)
    blade['purpose']='Rotate local Z • positive toward leeward on R'
    blade['component']='flap';blade['side']=sg;blade['fore']=bool(f)
    controls.append(blade)
    if f:
        path=[(.100,.055),(2.82,.002),(3.551,3.088),(.31,6.326),(.10,6.33)]
        h=6.33
        joins=[.49,2.54,5.65]
        step=.94
    else:
        path=[(.10,.006),(3.27,.004),(3.27,7.515),(.34,12.045),(.10,12.06)]
        h=12.06
        joins=[.615,4.22,8.35,11.31]
        step=.978
    def depth(x):return (.220 if f else .233)-.033*x
    def at(x,z,offset=0):return V((sg*x,depth(x)+offset,z))
    # Dark core with taper across the span, panelled stainless back and ceramic face.
    core=Mesh('graph')
    a=[V((sg*x,-depth(x),z)) for x,z in path]
    b=[V((sg*x, depth(x),z)) for x,z in path]
    if sg>0:a.reverse();b.reverse()
    core.loft([a,b],'graph')
    core.finish(key+'  /  Tapered frame',c,blade,bevel=.026,segments=3)
    coat=Mesh('black')
    a1=inset(path,.093)
    a2=inset(path,.127)
    for shape,d,ma in [(a1,.007,'titan'),(a2,.014,'skin')]:
        coat.extrude([at(x,z,d-.009) for x,z in shape],Y*.009,ma)
    # Discrete panel breaks across the span and diagonal seams in the upper triangle.
    for j in range(13):
        z=j*step+.131
        if z>h-.1:break
        po=clip_poly(flat_rect(.13,4.1,z+.004,z+step-.005),a2)
        if len(po)<3:continue
        coat.extrude([at(x,z,.011) for x,z in po],Y*.008,('skin' if j%4 else 'spun'))
    seams=Mesh('weld')
    def line(u,v,thick,bolts=False,m='weld'):
        start,end=at(*u,.022),at(*v,.022)
        length=(end-start).length
        if length<.018:return
        seams.beam(start,end,thick,.007,Y,m)
        if bolts and not g.WEB:
            for j in range(1,ceil(length/.155)):
                t=j/ceil(length/.155)
                p=start.lerp(end,t)+Y*.005
                seams.rod(p,p+Y*.003,.009,'washer',7)
    border=inset(path,.169)
    for p,q in zip(border,border[1:]+border[:1]):line(p,q,.015,True,'fps')
    for j in range(1,15):
        z=.131+j*step
        w=[(x+(u-x)*(z-y)/(v-y)) for (x,y),(u,v) in zip(a2,a2[1:]+a2[:1]) if min(y,v)<z<=max(y,v)]
        if len(w)>=2:line((min(w),z),(max(w),z),.012,True)
    for x in ([1.05,2.10] if f else [1.07,2.15]):
        zz=[(y+(v-y)*(x-hh)/(u-hh)) for (hh,y),(u,v) in zip(a2,a2[1:]+a2[:1]) if min(hh,u)<x<=max(hh,u)]
        if len(zz)>=2:line((x,min(zz)),(x,max(zz)),.009)
    if f:
        for u,v in [((.273,5.771),(2.61,2.011)),((.273,2.011),(3.29,2.951)),((.273,2.951),(2.42,3.891)),((.273,2.011),(2.84,1.071))]:line(u,v,.018,False,'rib')
    else:
        for u,v in [((.39,11.55),(2.71,7.98)),((.23,8.93),(1.87,9.15)),((.32,.3),(2.86,2.1)),((.32,3.03),(2.51,2.12))]:line(u,v,.012)
    coat.finish(key+'  /  Leeward Inox panels',c,blade)
    seams.finish(key+'  /  Spot welds & panel seams',c,blade)
    total=panel_tiles(c,blade,key,path,depth,sg,rng)
    edges=Mesh()
    for i in (0,1,2):
        edge_cover(edges,path[i],path[i+1],.082 if i!=2 else .122,.12,sg,depth,rng)
    edges.finish(key+'  /  Radiused edge shoes',c,blade)
    # The bearing sleeve itself is fixed. Its drive lugs and one half of each
    # hinge are attached to the moving part.
    bearings=Mesh('titan');fixed=Mesh('graph');lugs=Mesh('ring')
    xax=X*sg
    fixed.cyl(.237,.011,h-.021,'graph',count(40,20))
    fixed.cyl(.193,-.042,.023,'titan',32)
    fixed.cyl(.160,-.048,-.022,'black',32)
    fixed.box((-sg*.313,.00,h*.5),(.275,.296,h-.032),'black')
    fixed.box((-sg*.317,.164,h*.5),(.260,.045,h-.025),'foil')
    fixed.box((-sg*.36,-.223,h*.5),(.34,.261,h-.004),'graph')
    if f:
        # Fill the variable-depth hinge seat along the ogive.
        fixed.box((-sg*.421,0,h*.5),(.256,.248,h-.07),'graph')
    def hull_mount(y,z,dr):
        x=-.32*sg
        for _ in range(5):
            height=origin[2]+cos(lean)*z-sin(lean)*x
            x=(sg*sqrt(max(.03,(radius(height)+dr)**2-(origin[1]+y)**2))-origin[0]-sin(lean)*z)/cos(lean)
        return V((x,y,z))
    for t in joins:
        # A flanged seat follows the changing curvature under each pivot.
        tabs=round_rect(.263,t,.332,.564,.052,4)
        for depth1,depth2,ma in [(-.032,.024,'weld'),(.023,.041,'titan')]:
            outline=tabs if depth1<0 else inset(tabs,.018)
            if sg<0:outline=outline[::-1]
            loops=[[hull_mount(y,z,dr) for y,z in outline] for dr in [depth1,depth2]]
            fixed.loft(loops,ma)
        for dz in (-.171,.171):
            seat=hull_mount(.267,t+dz,.049)
            fixed.beam(seat,O+Y*.251+Z*(t+dz),.116,.075,Z,'rib')
            fixed.rod(seat-Y*.014,seat+Y*.081,.046,'titan',20)
            fixed.bolt(seat+Y*.08,Y,.023)
            if not g.WEB and dz>0:
                for j in (-.216,0,.216):
                    pin=hull_mount(.371,t+j,.041)
                    fixed.bolt(pin,xax,.014)
        bearings.cyl(.263,t-.187,t+.183,'gunmetal',32)
        for shift in (-.171,.171):
            bearings.ring(.207,.286,t+shift-.035,t+shift+.035,'ring',32)
            fixed.box((-.28*sg,.164,t+shift),(.48,.247,.075),'rib')
            fixed.rod((-.565*sg,.163,t+shift),(-.022*sg,.163,t+shift),.048,'ring',12)
            lugs.box((.22*sg,.179,t+shift),(.491,.176,.067),'fps')
            for dx in (.095,.354,-.42):
                part=lugs if dx>=0 else fixed
                part.bolt((sg*dx,.273,t+shift),Y,.024)
        bearings.cyl(.277,t-.035,t+.035,'bright',36)
        fixed.rod((-.434*sg,.31,t-.045),(.02*sg,.293,t-.017),.052,'ring',18)
        lugs.rod((-.00*sg,.294,t-.017),(.455*sg,.233,t+.077),.036,'titan',16)
        if not g.WEB:
            for u in [-1,1]:
                fixed.bent([(-.396*sg,.175,t+u*.407),(-.356*sg,.246,t+u*.272),(-.169*sg,.313,t+u*.117),(-.091*sg,.233,t+u*.076)],.0155,'hose',8,.091)
            lugs.flange((sg*.28,.301,t),Y,.083,.106,'titan',18,6)
    for dz in [0,.1]:
        fixed.rod((-sg*(.26+dz),.204,.128),(-sg*(.26+dz),.204,h-.122),.027,'gunmetal',10)
    if not g.WEB:
        for i in range(round(h/.33)):
            fixed.box((-sg*.317,.221,(i+.52)*.33),(.235,.032,.023),'rib')
    bearings.finish(key+'  /  Hinge collars',c,base,bevel=.004)
    fixed.finish(key+'  /  Actuator spine & sockets',c,base,bevel=.004)
    lugs.finish(key+'  /  Moving hinge lugs',c,blade,bevel=.005)
    # Tile the rounded windward hinge fairing with its own lattice.
    fair=Mesh('mat');gapfelt=Mesh('whitecer')
    fairN=0
    u0,u1=(-.586,.232) if sg>0 else (-.232,.586)
    rr=.354
    def map_cuff(x,z,d):
        a=x/rr
        return (-.043*sg+sin(a)*(rr+d),-.012-cos(a)*(rr+d),z)
    step=.195
    pitch=step*2/sqrt(3)
    for j in range(ceil(h/step)+1):
        z=j*step
        for i in range(-3,4):
            x=(i+.5*(j%2))*pitch
            poly=[(x+u,z+v) for u,v in [(0,-step*2/3),(pitch/2,-step/3),(pitch/2,step/3),
                                   (0,step*2/3),(-pitch/2,step/3),(-pitch/2,-step/3)]]
            poly=clip_poly(poly,flat_rect(u0,u1,.004,h-.017))
            poly=clean2(poly,.0011)
            ok=put_tile(fair,poly,map_cuff,tile_id(rng),.031,.0001,.00665,.0035,'felt',curved=True)
            fairN+=int(ok)
            if ok:
                # Narrow compressed fibre follows the edges of each curved shoe.
                cx=sum(a for a,b in poly)/len(poly)
                cy=sum(b for a,b in poly)/len(poly)
                outside=gapfelt.loop([map_cuff(a,b,.02696) for a,b in poly])
                inside=gapfelt.loop([map_cuff(lerp(a,cx,.156),lerp(b,cy,.156),.02641) for a,b in poly])
                gapfelt.bridge(outside,inside,'whitecer' if (i+3*j)%9 else 'fabric')
    fair.finish('TPS  /  '+key+' hinge  ·  '+str(fairN)+' tiles',c,base,props={'tile_count':fairN,'zone':'Flaps'})
    gapfelt.finish(key+'  /  Cuff seam blanket',c,base)
    cover=Mesh('graph')
    # Shingle strip covers the slip gap.
    nz=round(h/.242)
    for i in range(nz):
        cover.box((sg*.237,-.312,h*(i+.5)/nz),(.17,.070,h/nz-.005),tile_id(rng))
        cover.box((-sg*.466,-.304,h*(i+.5)/nz),(.215,.12,h/nz-.006),'graph')
        if not g.WEB:
            # Flexible plates at the slip joint, laid in staggered rows.
            pos=h*(i+.5)/nz
            if abs(pos-h/2)>.467*h:continue
            cover.box((-sg*.459,-.3635,pos),(.173,.011,h/nz-.014),'black')
            for off in (-.048,.048):
                a=V((-sg*.458,-.369,pos+off))
                cover.rod(a,a-Y*.004,.013,'graph',12)
                cover.rod(a-Y*.004,a-Y*.005,.005,'washer',6)
    cover.finish(key+'  /  Overlapping gap seals',c,base,bevel=.006)
    # Tiled fixed horn above each movable hinge.
    horn=Mesh('nose');chalk=Mesh('whitecer')
    levels=[(.016,-.093,.624,.498),(.100,-.096,.651,.526),(.212,-.124,.616,.508),(.39,-.198,.528,.468),(.74,-.315,.396,.389),(1.035,-.434,.262,.26),(1.37,-.571,.101,.145),(1.5,-.654,.028,.072)]
    if f:levels=[(t*.81,x-.025*t,r*.965,v) for t,x,r,v in levels]
    def rim(a,i,offset=0):
        t,x,r,w=levels[i]
        return V((sg*x+(r+offset)*cos(a),-.01+(w+offset)*sin(a),h+t))
    seat=Mesh('graph')
    seat.loft([[rim(a*TAU/64,j,-.019) for a in range(64)] for j in range(len(levels))],'graph',True)
    seat.loft([[V((-.088*sg+.507*cos(a*TAU/40),-.01+.417*sin(a*TAU/40),h+t)) for a in range(40)] for t in (-.001,.034)],'graph')
    seat.finish(key+'  /  Horn substructure',c,base,bevel=.003)
    hn=0
    for j in range(len(levels)-1):
        n=max(5,round(TAU*levels[j][2]/.23))
        gap=.0024/(levels[j+1][0]-levels[j][0])
        seam=.0026/levels[j][2]
        ang=TAU/n
        steps=max(2,ceil(ang/.078))
        for i in range(n):
            pts=[]
            for k in range(steps+1):
                a=ang*i+seam+(ang-2*seam)*k/steps
                pts.append([rim(a,j,dr).lerp(rim(a,j+1,dr),t) for dr,t in
                            ((.012,gap),(-.006,gap),(-.006,1-gap),(.012,1-gap))])
            horn.loft(pts,tile_id(rng));hn+=1
            if j<5 and not g.WEB:
                # Each short chalk string sits on one facet of the fairing.
                k=steps//2
                L,R=pts[k],pts[k+1]
                direction=(R[0]-L[0]).normalized()
                along=(R[3]-R[0]+L[3]-L[0]).normalized()
                mid=(L[0]+R[0]+R[3]+L[3])*.25
                if mid.y<-.062:
                    # Move outward enough to allow for the curvature across a code.
                    witness(chalk,mid+direction.cross(along)*.0017,direction,along,3517+i*77+j)
    chalk.finish(key+'  /  Fairing tile inspection marks',c,base)
    horn.finish('TPS  /  '+key+' horn  ·  '+str(hn)+' pieces',c,base,bevel=.0017,props={'tile_count':hn,'zone':'Flaps'})
    return total+fairN+hn

def build(c,p,controls):
    countall=0
    for f in [True,False]:
        for sg in [1,-1]:
            sub=collection(('Forward' if f else 'Aft')+('   +X' if sg==1 else '   −X'),c)
            countall+=flap(sub,p,sg,f,controls)
    mark('Flap TPS: '+str(countall)+' separate pieces')
    return countall
