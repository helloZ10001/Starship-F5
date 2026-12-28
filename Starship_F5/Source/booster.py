"""Booster 12 • first-generation tanks, four long chines and lower skirt."""
import geometry as g
from geometry import *
import shell, fins

def chine_equipment(c,base,tag,group):
    if g.WEB:return
    m=Mesh('titan');tubes=Mesh('inner')
    # An illustrative equipment bay inside each removable cover.
    for j in range(12):
        z=4.47+1.76*j
        m.box((.539,0,z),(1.118,.801,.067),'inner')
        m.box((.994,0,z),(.056,.807,.125),'rib')
        for sg in [-1,1]:
            m.box((.064,sg*.36,z),(.151,.068,.265),'gunmetal')
            m.bolt((1.025,sg*.347,z),X,.024)
    for sg in [-1,1]:
        m.rod((.057,.378*sg,4.443),(.057,.378*sg,24.365),.045,'titan',12)
        m.rod((.984,.367*sg,4.443),(.984,.367*sg,24.365),.032,'ring',12)
    for j in range(11):
        z=4.589+j*1.76
        for y in ([0] if group else [-.19,.19]):
            r=.343 if group else .171
            prof=[(.052,.061),(r*.68,.094),(r*.926,.177),(r,.265),(r,1.209),(r*.912,1.306),(r*.668,1.373),(.061,1.403)]
            tubes.lathe(prof,'titan' if group else 'graph',20,(.488,y,z))
            tubes.rod((.488,y,z),(.488,y,z+1.514),.047,'ring',10)
            for h in (.354,1.11):
                tubes.ring(r-.01,r+.023,h-.036,h+.036,'rib',20,V((.488,y,z)))
            tubes.bent([(.488,y,z+1.407),(.49,y,z+1.535),(.79,y,z+1.59),(.901,.304,z+1.585)],.020,'titan',8,.073)
    m.finish(tag+'  /  Equipment rack',c,base)
    tubes.finish(tag+'  /  Internal vessels • study',c,base,props={'status':'Illustrative volume study'})

def chines(c,p):
    for i,a in enumerate((45,135,225,315)):
        sub=collection('Chine  %d°'%a,c,5)
        tag='C'+str(i+1)
        base=anchor(tag+'  /  Chine base',sub,p,C(a*D,4.5),rot=(0,0,a*D-pi/2))
        # These long removable fairings are deeper than they are wide.
        X1=1.326;W=.517;L=-.097;z0=3.013;z1=4.806;z2=24.299;z3=26.06
        skirt=[(L,z0),(X1,z1),(X1,z2),(L,z3)]
        body=Mesh('skin')
        plates=Mesh('lid');detail=Mesh('titan');fast=Mesh('bolt')
        for sg in [-1,1]:
            body.poly(skirt,Y*(sg*W-.013),X,Z,Y*.026,'lid')
            # Top and bottom angled seams. The two side skins remain separate.
            body.beam((L,sg*W,z0),(X1,sg*W,z1),.046,.043,Y,'ring')
            body.beam((L,sg*W,z3),(X1,sg*W,z2),.042,.042,Y,'ring')
            body.box((X1-.016,sg*W,(z1+z2)*.5),(.055,.06,z2-z1),'rib')
            body.box((.016,sg*W,(z0+z3)*.5),(.092,.065,z3-z0-.23),'weld')
            # Slight outline change at each removable panel joint.
            for j in range(12):
                lo=z0+j*(z3-z0)/12;hi=lo+(z3-z0)/12
                panel=clip_poly(flat_rect(.017,X1-.017,lo+.009,hi-.009),skirt)
                if len(panel)<3:continue
                basepoint=Y*sg*(W+.011)
                plates.poly(panel,basepoint,X,Z,sg*Y*.007,'skin' if j%3!=1 else 'lid')
                if j>0:
                    detail.box((.663,sg*(W+.017),lo),(1.311,.024,.032),'rib')
                    if not g.WEB:
                        for u in range(9):
                            fast.bolt((.071+.152*u,sg*(W+.029),lo),Y*sg,.009)
            if not g.WEB:
                for dx in [.062,X1-.056]:
                    for j in range(86):
                        z=4.865+j*.224
                        fast.rod((dx,(W+.018)*sg,z),(dx,(W+.026)*sg,z),.010,'washer',7)
            # Recessed louvers just below the chamfer.
            for j in range(5):
                pos=V((.228+j*.119,sg*(W+.024),24.50))
                detail.box(pos,(.112,.016,.084),'graph')
                for z in [-.054,.054]:detail.box(pos+Z*z,(.118,.025,.017),'ring')
            if i in (1,2):
                for j in range(4):
                    detail.box((.69,.549*sg,4.899+j*.063),(.595,.022,.041),'gunmetal')
        body.box((X1-.009,0,(z2+z1)*.5),(.032,W*2,z2-z1),'rib')
        for j in range(12):
            lo=lerp(z1,z2,j/12);hi=lerp(z1,z2,(j+1)/12)
            plates.box((X1+.010,0,(lo+hi)*.5),(.015,2*W-.049,hi-lo-.014),'lid' if j%3==0 else 'skin')
            if j!=0:detail.box((X1+.019,0,lo),(.011,2*W-.004,.032),'weld')
            if not g.WEB:
                for k in range(7):
                    fast.bolt((X1+.025,-.424+k*.141,lo+.004),X,.009)
        # Four square Starlink terminals on sloping leading faces.
        for fwd in [True,False]:
            q=V((L,0,z3 if fwd else z0));q1=V((X1,0,z2 if fwd else z1))
            u=(q1-q).normalized()
            n=(u.cross(Y) if fwd else Y.cross(u))
            h=(q1-q).length
            center=q.lerp(q1,.5)
            body.box(center,(h,2*W,.041),'skin' if fwd else 'titan',(u,Y,n))
            if fwd:
                mid=center-u*.38
                for thickness,size,ma in [(.047,.824,'rib'),(.059,.753,'graph'),(.066,.677,'sensor')]:
                    body.poly(round_rect(0,0,size,size,.073,4),mid+n*.012,u,Y,n*(thickness-.012),ma)
                detail.box(mid+n*.066-u*.112,(.008,.626,.008),'titan',(u,Y,n))
                if not g.WEB:
                    for s1 in [-1,1]:
                        for s2 in [-1,1]:fast.bolt(mid+u*.36*s1+Y*.36*s2+n*.057,n,.012)
            else:
                detail.rod(center+n*.021,center+n*.05,.092,'weld',20)
                detail.rod(center+n*.05,center+n*.13,.046,'ring',12)
            if not g.WEB:
                for j in range(13):
                    for sg in [-1,1]:fast.bolt(q.lerp(q1,(j+.5)/13)+n*.021+Y*sg*.444,n,.013)
        body.finish(tag+'  /  Chine shell & square antenna',sub,base,bevel=.008)
        plates.finish(tag+'  /  Service panels',sub,base,bevel=.004)
        detail.finish(tag+'  /  Vents & seams',sub,base,bevel=.003)
        fast.finish(tag+'  /  Retainers',sub,base)
        chine_equipment(sub,base,tag,i in (1,2))

def belt_and_vents(c,p):
    ribs=Mesh('rib');holes=Mesh('titan')
    # Stiffeners are set clear of the four chine roots.
    for j in range(192):
        a=TAU*j/192
        if abs((j%48)-24)<4:continue
        ribs.rbox(a,4.535,4.428,(.076,.046,2.766),'rib')
        if not g.WEB:
            ribs.rbox(a,4.505,4.435,(.023,.095,2.769),'skin')
            ribs.rbox(a,4.577,4.417,(.012,.042,2.728),'ring')
            ribs.rbox(a,4.554,3.141,(.117,.075,.132),'titan')
            for z in (3.159,4.562):
                holes.bolt(C(a,4.613 if z<4 else 4.584,z),radial(a),.012)
    ribs.ring(4.459,4.567,2.967,3.068,'ring',count(192,96),bevel=.009)
    ribs.ring(4.455,4.616,2.924,2.972,'titan',count(192,96))
    # Eighteen circular outlets recessed between stringers.
    angles=[-32,-17,0,17,32,58,73,90,107,122,148,163,197,212,238,253,287,302]
    for ang in angles:
        a=ang*D
        shell.port(holes,a,4.844,.082,4.556,True,.079,18)
    ribs.finish('B40   Lower stringer band',c,p,bevel=.004)
    holes.finish('B41   Aft vents & fasteners',c,p)
    base=Mesh();housings=Mesh('rib');lips=Mesh('ring');fix=Mesh()
    base.lathe([(4.724,1.204),(4.72,1.306),(4.674,1.367),(4.628,2.34),(4.590,2.647),(4.523,2.915),(4.50,2.975)],'rib',count(240,120),caps=False)
    base.ring(4.536,4.726,1.171,1.283,'ring',count(240,120),bevel=.008)
    base.ring(4.586,4.703,1.307,1.357,'skin',count(240,120))
    for z,r in [(1.512,4.667),(1.723,4.656),(1.924,4.646),(2.14,4.639),(2.353,4.63),(2.514,4.62),(2.702,4.585)]:
        base.torus(r,.009,z,'weld',count(192,96),6)
    for j in range(20):
        a=(j+.5)*TAU/20
        u,v,w=basis(a)
        # Twenty formed shielding panels. The dark pocket and the silver cap
        # share the curved outline and flared neck of the pad interface.
        outline=[(-.205,1.392),(.205,1.392),(.289,1.469),(.417,2.034),(.428,2.242),(.363,2.387),(.23,2.549),(.192,2.74),(-.192,2.74),(-.23,2.549),(-.363,2.387),(-.428,2.242),(-.417,2.034),(-.289,1.469)]
        face=[(-.184,1.448),(.184,1.448),(.247,1.493),(.364,2.036),(.369,2.21),(.31,2.27),(-.31,2.27),(-.369,2.21),(-.364,2.036),(-.247,1.493)]
        def mapped(path,rr):
            return [u*(rr-(z-1.44)*.056)+v*y+Z*z for y,z in path]
        housings.loft([mapped(outline,4.594),mapped(outline,4.749)],'titan')
        housings.loft([mapped(face,4.749),mapped(face,4.768)],'lid' if j%4 else 'rib')
        p1=mapped([(-.37,2.266),(.37,2.266),(.19,2.687),(-.19,2.687)],4.767)
        housings.extrude(p1,u*.013,'ring')
        outline2=inset(face,.023)
        lips.bent(mapped(outline2+[outline2[0]],4.766),.013,'ring',count(8,5),.031)
        if not g.WEB:
            for k in range(6):
                lips.rod(*mapped([(-.14+.056*k,1.548),(-.14+.056*k,2.165)],4.771),.006,'rib',6)
            for x in [-.18,.18]:
                for z in (2.326,2.401):fix.bolt(mapped([(x,z)],4.78)[0],u,.013)
            for y,z in outline:fix.bolt(mapped([(y*.936,z)],4.755)[0],u,.012)
        housings.rbox(a,4.643,2.779,(.244,.41,.304),'rib')
        housings.rbox(a,4.769,2.774,(.052,.278,.223),'skin')
        housings.rbox(a,4.80,2.764,(.025,.247,.16),'weld')
        lips.rbox(a,4.806,2.808,(.028,.212,.034),'bright')
        for sg in [-1,1]:
            lips.rbox(a,4.74,2.742,(.134,.046,.302),'ring',sg*.194)
            fix.bolt(C(a,4.814,2.783)+v*sg*.192,u,.018)
        b=a+pi/20
        if not g.WEB:
            lips.beam(C(b,4.706,1.277),C(b,4.534,2.931),.024,.025,tangent(b),'ring')
            for i in range(9):
                z=1.402+i*.173
                r=curve([(1.402,4.67),(2.33,4.629),(2.649,4.592),(2.89,4.537)],z)
                for k in (-1,1):fix.rod(C(b+.008*k,r-.006,z),C(b+.008*k,r+.011,z),.011,'washer',6)
            for i in range(9):
                a1=b+(i-4)*.031
                fix.bolt(C(a1,4.723,1.234),radial(a1),.014)
            q=C(b,4.628,2.671)
            lips.box(q,(.086,.373,.097),'ring',basis(b))
            lips.bent([q-v*.11,q+radial(b)*.077-v*.11,q+radial(b)*.077+v*.11,q+v*.11],.014,'gunmetal',7,.042)
    base.finish('B42   Engine bay shield • bright rim',c,p)
    housings.finish('B43   Pad interface shrouds',c,p,bevel=.01)
    lips.finish('B44   Shroud edging & handles',c,p)
    fix.finish('B45   Lower band hardware',c,p)

def barrel(c,p):
    m=Mesh();cable=Mesh();duct=Mesh()
    shell.belt(m,41.56,1.182,112)
    for j in range(12):
        a=TAU*(j+.5)/12
        if abs(a-pi)<.299:continue
        m.sleeve(a,4.492,40.987,.28,.543,.043,'weld',3)
        u,v,_=basis(a)
        shape=[(-.117,-.31),(.152,-.219),(.117,.246),(-.114,.268)]
        m.poly(shape,C(a,4.572,40.966)-v*.135,u,Z,v*.27,'rib')
        m.rbox(a,4.647,40.745,(.212,.285,.146),'gunmetal')
        m.rod(C(a,4.663,40.72),C(a,4.729,40.612),.118,'titan',24)
        m.rod(C(a,4.727,40.616),C(a,4.737,40.598),.097,'recess',20)
    for j in range(12):
        a=j*TAU/12+.102
        shell.port(m,a,43.07,.052,4.5,True,.069,16)
    for ang,z,r in [(0.44,39.4,.34),(2.76,43.84,.439),(-2.8,6.875,.437),(-.418,7.041,.286),(.431,62.28,.191)]:
        shell.port(m,ang,z,r,4.501,False,.066,44)
    for a in [pi/2,pi*1.5]:
        for i in range(5):
            b=a+(i-2)*D*.8
            m.arc(b-.0012,b+.0012,4.491,4.513,26.94,39.51,'rib',2)
    for j in range(28):
        a=(j+.29)*TAU/28
        if abs(a-pi)<.29:continue
        for z in [23.27,27.011,34.236,37.89]:
            if j%4==1 and z<30:continue
            m.sleeve(a,4.499,z,.092,.501,.011,'weld' if j%3 else 'rib',2)
            if not g.WEB:
                for k in range(5):
                    m.bolt(C(a,4.512,z-.19+.094*k),radial(a),.006)
    m.finish('B30   Common-dome belt, vents & doublers',c,p,bevel=.003)
    for a in (pi,.041):
        r=4.684 if a==pi else 4.604
        z0=4.37 if a==pi else 4.151
        for j in [-1,1]:
            spacing=.139 if a==pi else .111
            shell.cable_leg(cable,a,z0,64.14,r,1.06,.049 if a==pi else .032,t=spacing*j,mat='titan' if j==1 else 'ring')
            v=tangent(a)
            cable.bent([C(a,r,64.11)+v*spacing*j,C(a,r,64.466)+v*spacing*j,C(a+.039*j,4.686,64.672),C(a+.039*j,4.643,66.62),C(a+.039*j,4.465,66.82)],.045 if a==pi else .032,'titan',10,.118)
            cable.bent([C(a,r,z0+.02)+v*spacing*j,C(a,r,z0-.38)+v*spacing*j,C(a,4.498,z0-.61)+v*spacing*j],.045,'ring',10,.088)
            for k in range(55):
                z=5.12+k*1.064
                cable.rbox(a,r-.021,z,(.055,.098,.088),'ring',j*spacing)
                if not g.WEB:
                    cable.rbox(a,r-.084,z,(.076,2*spacing,.056),'titan')
                    cable.bolt(C(a,r+.023,z)+v*(j*spacing),radial(a),.014)
    # Two off-centre folded service raceways.
    for a,z0,z1,w in [(pi+.117,3.065,64.581,.355),(pi+.202,4.07,44.597,.207)]:
        duct.sleeve(a,4.483,(z1+z0)*.5,w+.105,z1-z0,.053,'weld',6)
        n=ceil((z1-z0)/1.282)
        for j in range(n):
            h=(z1-z0)/n;z=z0+h*(j+.5)
            duct.sleeve(a,4.514,z,w,h-.013,.134,'lid' if j%3 else 'skin',5)
            duct.sleeve(a,4.636,z-h*.5,w+.021,.025,.019,'titan',4)
            if not g.WEB:
                for s in (-1,1):
                    for f in (-1,1):
                        b=a+s*w*.38/4.51
                        duct.bolt(C(b,4.646,z+f*h*.419),radial(b),.011)
        for z in [6.16,24.62,40.83,42.72,43.33]:
            duct.rbox(a,4.628,z,(.136,w+.164,.566),'titan')
            duct.rbox(a,4.707,z,(.047,w+.104,.489),'rib')
            for j in range(3):
                duct.rbox(a,4.736,z-.143+.14*j,(.031,w+.052,.047),'skin')
    for h in [23.2,45.794]:
        a=pi+.276;u,v,_=basis(a)
        duct.poly([(-.173,-.536),(.087,-.611),(.213,-.366),(.218,.326),(.074,.59),(-.166,.52)],C(a,4.511,h)-v*.174,u,Z,v*.348,'skin')
        duct.rbox(a,4.721,h,(.028,.294,.631),'lid')
        for j in (-1,1):
            for i in (-1,1):
                duct.bolt(C(a,4.734,h+.243*j)+v*(.115*i),u,.014)
        duct.bent([C(a,4.542,h-.466),C(a-.045,4.631,h-.662),C(a-.12,4.588,h-.72)],.024,'gunmetal',9,.09)
    cable.finish('B31   Twin external lines & standoffs',c,p)
    duct.finish('B32   Avionics raceways & enclosures',c,p,bevel=.003)
    add_qd(c,p)

def add_qd(c,p):
    q=Mesh('rib');service=Mesh()
    # Raised service box with the quick-disconnect face and twin lines below.
    a=pi
    u,v,_=basis(a);z=6.14
    def P(r,t,h):return u*r+v*t+Z*(z+h)
    def section(r,w,h):return [P(r,-w,h),P(r,w,h),P(4.442,w+.078,h),P(4.442,-w-.078,h)]
    q.loft([section(5.042,.765,-.566),section(5.042,.765,.46),section(4.817,.566,1.15)],'skin')
    q.poly(round_rect(0,0,1.423,.927,.073,2),P(5.021,0,-.026),v,Z,u*.113,'titan')
    q.poly(round_rect(0,0,1.376,.884,.073,2),P(5.13,0,-.026),v,Z,u*.046,'lid')
    for sg in [-1,1]:
        x=sg*.369
        for h,r in [(-.291,.077),(.269,.097),(-.012,.196)]:
            pt=P(5.239,x,h)
            q.flange(pt,u,r,.082,'titan',28,10)
            q.donut(pt,u,r*.767,.012,'ring',26,7)
            q.rod(pt,pt+u*.004,r*.685,'recess',24)
            q.rod(pt+u*.004,pt+u*.013,r*.393,'gunmetal',count(44,16))
            q.ring(r*.314,r*.401,.011,.037,'ring',count(48,16),pt,(v,Z,u),.003)
            q.rod(pt+u*.013,pt+u*.014,r*.307,'recess',24)
            q.rod(pt+u*.013,pt+u*.028,r*.202,'titan',24)
            q.donut(pt+u*.014,u,.542*r,.004,'washer',24,6)
            if not g.WEB:
                for ca,sa in circle(10 if r>.1 else 6):
                    q1=pt+u*.027+(v*ca+Z*sa)*(.145*r)
                    q.rod(q1,q1+u*.003,.034*r,'bronze',6)
                    q1=pt+u*.012+(v*ca+Z*sa)*(.572*r)
                    q.rod(q1-u*.011,q1+u*.008,.045*r,'gunmetal',8)
        for j in range(7):
            q.bolt(P(5.182,sg*.646,-.377+j*.117),u,.018)
            for t in [sg*.681,sg*.756]:
                q.bolt(P(5.046,t,-.49+j*.151),u,.012)
        q.box(P(5.084,sg*.261,.459),(.116,.224,.078),'ring',basis(a))
        q.beam(P(5.049,sg*.208,.422),P(4.835,sg*.208,1.14),.051,.057,v,'rib')
        q.bent([P(4.773,sg*.299,-.416),P(4.772,sg*.299,-.773),P(4.706,sg*.216,-1.271),P(4.618,sg*.216,-1.442),P(4.436,sg*.216,-1.514)],.068,'ring',14,.09)
        for j in range(2):
            a1=4.682+.166*j
            q.rod(P(a1,sg*.758,-.109),P(a1,sg*.832,-.109),.073,'titan',14)
        for h in [-.242,.187]:
            q.flange(P(5.257,sg*.115,h),u,.082,.139,'rib',18)
            q.rod(P(5.258,sg*.115,h),P(5.289,sg*.115,h),.048,'recess',18)
    q.rbox(a,5.258,z-.037,(.178,.348,.079),'titan')
    for sg in [-1,1]:
        for i in (-1,1):
            z0=.363*i
            q.box(P(5.19,sg*.547,z0),(.028,.114,.052),'rib',basis(a))
            q.bolt(P(5.208,sg*.548,z0),u,.012)
        if not g.WEB:
            for j in range(5):
                q.rod(P(5.043,sg*(.34-.021*j),.492+.128*j)-u*(.012+.042*j),
                      P(5.057,sg*(.34-.021*j),.492+.128*j)-u*(.01+.042*j),.018,'washer',10)
            q.beam(P(5.08,sg*.624,.361),P(4.862,sg*.492,1.154),.026,.026,v,'ring')
    q.finish('B33   Quick disconnect',c,p,bevel=.004)
    # Compact service connectors just above the lower shielding.
    for i in range(4):
        a=i*pi/2+.368
        shell.port(service,a,3.768,.113,4.552,True,.156,24)
        v=tangent(a)
        service.rbox(a,4.558,3.721,(.123,.381,.331),'skin')
        for sg in [-1,1]:service.rod(C(a,4.647,3.532)+v*sg*.161,C(a,4.714,3.843)+v*sg*.161,.021,'titan',12)
    for a in [pi-.42,pi+.42]:
        shell.lens_box(service,a,3.462,4.577,-.78,1.127)
    service.finish('B34   Aft instrumentation',c,p)

def build(c,p,controls):
    shell.roll(collection('B1  /  Tank rings    筒段',c,5),p,False)
    shell.bulkheads(collection('B2  /  Interior    贮箱示意',c,8),p,False)
    fins.build(collection('B3  /  Recovery    栅格舵与捕获销',c,3),p,controls)
    barrel(collection('B4  /  Body systems    管线和接口',c,5),p)
    chines(collection('B5  /  Chines    整流罩',c,5),p)
    belt_and_vents(collection('B6  /  Aft skirt    发动机护罩',c,5),p)
    mark('Booster external details complete')


