"""Drop-away hot-stage ring with real apertures, clamps and a ribbed shield."""
from geometry import *
import geometry as g
import shell

def window(q,a,z,w,h,hole_w,hole_h,r,ma='skin',gusset=0):
    # Local tangent/vertical contours with quarter-round inner corners.
    loops=[];n=1 if g.WEB else 4
    for layer in [4.468,4.503]:
        op=[];ip=[]
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            outerx=sx*w/2
            outerz=z+sy*h/2
            op.append(C(a+outerx/4.5,layer,outerz))
            for k in range(n+1):
                t=(j+k/n)*pi/2
                x=sx*(hole_w/2-r)+r*cos(t)
                y=sy*(hole_h/2-r)+r*sin(t)
                if gusset and (sy>0)==(z>1) and sx==gusset:
                    y-=sy*.192
                ip.append(C(a+x/4.5,layer,z+y))
        outer=q.loop(op);inner=q.loop(ip)
        rev=layer<4.49
        for j in range(4):
            k=j*(n+1)
            face=[outer[j],outer[(j+1)%4],inner[(k+n+1)%len(ip)],inner[k+n]]
            q.face(face[::-1] if rev else face,ma)
            for i in range(n):
                face=[outer[j],inner[k+i+1],inner[k+i]]
                q.face(face[::-1] if rev else face,ma)
        loops.append((outer,inner))
    q.bridge(loops[0][0],loops[1][0],'rib')
    q.bridge(loops[1][1],loops[0][1],'titan')
def frame(c,p):
    q=Mesh()
    rail=Mesh('ring')
    just=Mesh()
    n=count(288,144)
    rail.ring(4.161,4.527,.001,.093,'titan',n,bevel=.008)
    rail.ring(4.334,4.525,.091,.125,'bright',n,bevel=.006)
    rail.ring(4.162,4.517,1.905,1.998,'ring',n,bevel=.007)
    rail.ring(4.31,4.527,1.878,1.912,'titan',n)
    rail.ring(4.263,4.487,.981,1.018,'rib',n,bevel=.004)
    rail.ring(4.438,4.508,.966,1.033,'skin',n)
    # Six groups separated by deep transfer posts and clamp receivers.
    columns=96;step=TAU/columns
    for i in range(columns):
        a=step*i
        jump=i%16==0
        w=4.5*step
        if jump:
            rail.arc(a-.50*step,a+.50*step,4.292,4.513,.119,1.885,'skin',4)
            for side in [-1,1]:
                rail.rbox(a,4.437,1.0,(.194,.038,1.774),'rib',side*.116)
                rail.rbox(a,4.523,1.0,(.036,.061,1.774),'ring',side*.114)
        else:
            gusset=1 if i%16==15 else -1 if i%16==1 else 0
            for z in [.550,1.451]:
                window(q,a,z,w,.901,.215,.806,.044,'skin',gusset)
        b=a+.5*step
        rail.rbox(b,4.38,1,(.18,.025,1.835),'titan')
        if not g.WEB:
            for z in [.274,.594,.907,1.104,1.42,1.742]:
                pt=C(b,4.505,z)
                just.rod(pt,pt+radial(b)*.008,.009,'washer',6)
            for z in [.148,1.845]:
                rail.rbox(b,4.516,z,(.031,.076,.104),'ring')
                just.bolt(C(b,4.532,z),radial(b),.014)
            for z in [.024,1.952]:
                for t in [-.18,.18]:
                    just.bolt(C(b+step*t,4.519,z),radial(b),.014)
            for z in [1.9975,.001]:
                just.rod(C(a,4.321,z),C(a,4.321,z+(.0015 if z>1 else -.001)),.023,'weld',8)
                for rr in [4.196,4.43]:
                    just.rod(C(b,rr,z),C(b,rr,z+(.0015 if z>1 else -.001)),.012,'washer',8)
    q.finish('H01   Vent panels • radiused openings',c,p,props={'apertures':180})
    rail.finish('H02   Flanges, internal stringers & posts',c,p,bevel=.003)
    just.finish('H03   Weld pads & fasteners',c,p)
    lock=Mesh('ring')
    for i in range(6):
        a=i*TAU/6;u,v,w=basis(a)
        for sg in [-1,1]:
            for z in [.18,1.824]:
                pt=C(a,4.521,z)+v*sg*.082
                lock.rod(pt,pt+u*.063,.058,'gunmetal',18)
                lock.rod(pt+u*.062,pt+u*.077,.043,'bolt',8)
            for b in [.45,.73,1.28,1.55]:
                lock.bolt(C(a,4.522,b)+v*(sg*.068),u,.013)
        if i%2==0:
            # Load hooks tucked beneath the upper mating band.
            lock.rbox(a,4.237,1.565,(.353,.366,.517),'gunmetal')
            for s in [-1,1]:
                lock.poly([(4.021,1.54),(4.105,1.86),(4.318,1.894),(4.31,1.495),(4.152,1.349)],v*(s*.153-.038),u,Z,v*.076,'ring')
            lock.rod(C(a,4.17,1.675)-v*.246,C(a,4.17,1.675)+v*.246,.066,'bronze',20)
            lock.rbox(a,4.128,1.847,(.174,.186,.105),'ring')
            lock.rbox(a,4.108,1.935,(.159,.182,.075),'titan')
        else:
            lock.rbox(a,4.206,.255,(.38,.357,.336),'rib')
            lock.rbox(a,4.038,.226,(.138,.214,.217),'graph')
            for j in [-1,1]:
                lock.rod(C(a,4.265,.210)+j*.181*v,C(a,4.286,.719)+j*.147*v,.037,'gunmetal',12)
    lock.finish('H04   Interface & clamp housings',c,p,bevel=.008)

def shield(c,p):
    top=Mesh('hsr');brace=Mesh('rib');weld=Mesh('titan')
    r1,r2=1.914,4.295
    z0,z1=.205,1.374
    # Two skins with independently named visible and back faces.
    top.lathe([(r2,z0-.047),(r2,z0),(r1,z1),(r1-.028,z1),(r1-.028,z1-.048)],'hsr',count(192,96),wrap=True,bandmats=['rib','hsr','ring','titan'])
    top.lathe([(.038,z1-.062),(r1-.024,z1-.061),(r1-.016,z1+.004),(r1-.039,z1+.014),(.035,z1+.022)],'skin',count(160,84),caps=True)
    top.ring(4.195,4.436,.075,.215,'titan',count(192,96))
    top.torus(1.91,.021,z1+.004,'ring',count(144,72),7)
    for j in range(12):
        a=j*TAU/12
        p1=C(a,r1,z1);p2=C(a,r2,z0)
        brace.beam(p1,p2,.057,.032,Z,'titan')
        if not g.WEB:
            for i in range(9):
                t=(i+.45)/9
                q=p1.lerp(p2,t)
                normal=(Z+radial(a)*.48).normalized()
                for sg in [-1,1]:
                    weld.bolt(q+tangent(a)*(.065*sg),normal,.017)
            if j in [2,5,9]:
                for k in range(4):
                    point=p1.lerp(p2,.24+.147*k)
                    brace.beam(point+Z*.032,point+tangent(a)*.48+Z*.032,.03,.013,Z,'graph')
    # Twelve underslung ribs to the centre boss, doubled between inner ring and base.
    for n,r,z in [(40,3.688,.4),(36,1.886,1.224),(16,.568,1.241)]:
        brace.ring(r-.056,r+.044,z-.014,z+.029,'ring',count(144,72),bevel=.004)
        for j in range(n):
            a=TAU*j/n
            if not g.WEB:
                weld.bolt(C(a,r,z-.014),-Z,.018)
                if n==36:weld.bolt(C(a,r-.081,z1+.021),Z,.021)
    for j in range(36):
        a=TAU*j/36
        pt=C(a,1.874,1.237);pt2=C(a,4.269,.080)
        brace.beam(pt,pt2,.033,.153,Z,'rib')
        brace.beam(pt-Z*.068,pt2-Z*.064,.111,.026,Z,'ring')
        brace.poly([(3.646,.421),(4.203,.039),(4.37,.056),(4.37,.163),(3.697,.421)],tangent(a)*-.032,radial(a),Z,tangent(a)*.064,'titan')
        if not g.WEB:
            for k in range(10):
                weld.bolt(pt.lerp(pt2,.05+.1*k)-Z*.085,-Z,.013)
    for j in range(12):
        a=TAU*(j+.5)/12
        brace.rbox(a,1.208,1.259,(1.368,.064,.105),'ring')
    brace.cyl(.625,1.191,1.324,'titan',56)
    brace.ring(.44,.612,1.147,1.224,'ring',56)
    top.finish('H05   Conical blast shield',c,p)
    brace.finish('H06   Radial shield truss',c,p,bevel=.005)
    weld.finish('H07   Shield fasteners',c,p)

def build(c,p):
    frame(c,p);shield(c,p)
    mark('Hot-stage ring ready')

