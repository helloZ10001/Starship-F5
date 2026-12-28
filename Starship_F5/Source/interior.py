"""Visual interior panels for the longitudinal exhibit.
These shapes illustrate public photos and the relative positions of major volumes.
They intentionally omit the real plumbing design, structure and flight parameters.
"""
from geometry import *
import geometry as g
from tiles import radius

# All geometry in this module is schematic.
def add(m,name,c,root,bevel=0,whole=False):
    return m.finish(name,c,root,bevel=bevel,props={
        'interior':True,'keep_in_section':whole,'status':'Conceptual interior only • 示意'})

def foot(m,axis,at,r):
    m.flange(at,axis,r,.047,'ring',count(24,10),6)
    if not g.WEB:m.donut(at,axis,r*.84,.008,'gunmetal',24,6)

def bottle(m,at,r,h,skin='titan'):
    profile=[(.18*r,0),(.46*r,.072*h),(.83*r,.118*h),(.967*r,.185*h),(r,.24*h),(r,.76*h),(.967*r,.816*h),(.83*r,.89*h),(.46*r,.932*h),(.18*r,h)]
    m.lathe(profile,skin,count(36,12),at)
    for z in [.271,.724]:
        m.ring(.987*r,1.056*r,(z-.017)*h,(z+.017)*h,'ring',count(36,12),at)
    m.rod(at-Z*.028,at+Z*.055,r*.21,'ring',14)
    m.rod(at+Z*(h-.035),at+Z*(h+.021),r*.24,'ring',14)

def forward(c,root):
    q=Mesh('titan');slings=Mesh('rib');fast=Mesh('bolt')
    # Upper reserve at the nose tip, followed by a suspended near-spherical tank.
    z0=47.274
    r0=radius(z0)-.096
    vis=[(r0*sin(t*pi/32),z0-.977*cos(t*pi/32)) for t in range(1,17)]
    vis+=[(radius(z0+(49.77-z0)*k/24)-.096,z0+(49.77-z0)*k/24) for k in range(1,25)]
    q.lathe(vis,'titan',count(104,40))
    q.torus(r0,.041,z0,'ring',count(96,40),count(10,6))
    q.cyl(.176,z0-1.076,z0-.94,'gunmetal',count(48,18))
    for zz in (48.19,49.015):
        q.torus(radius(zz)-.093,.024,zz,'ring',count(96,36),6)
    z=44.375;r=1.446
    profile=[(r*cos(t*pi/64),z+r*sin(t*pi/64)) for t in range(-31,32)]
    q.lathe(profile,'inner',count(112,44))
    for a in (-.553,0,.504):
        q.torus(r*cos(a),.025,z+r*sin(a),'ring',count(96,40),7)
    for s in (-1,1):
        q.flange(Z*(z+s*(r+.035)),Z*s,.233,.139,'titan',count(40,16),12)
        q.flange(Z*(z+s*(r+.12)),Z*s,.131,.115,'ring',count(40,16),8)
    if not g.WEB:
        for j in range(12):
            a=j*pi/6+.052
            q.bent([C(a,rr+.002,h) for rr,h in profile[3:-3:2]],.009,'weld',6)
            q.bent([C(a,rr+.005,h) for rr,h in vis[1:-1]],.009,'weld',6)
    for i in range(6):
        a=i*TAU/6+pi/6
        footpos=C(a,3.405,42.637)
        slings.rbox(a,3.381,42.666,(.281,.357,.251),'titan')
        for sg in [-1,1]:
            start=footpos+tangent(a)*(.136*sg)
            hub=C(a+sg*.255,1.364,44.013)
            u=(hub-start).normalized()
            slings.rod(start,hub,.045,'ring',count(16,8))
            slings.rod(hub-u*.156,hub+u*.101,.079,'gunmetal',14)
            slings.rod(start-u*.065,start+u*.216,.067,'titan',12)
            if not g.WEB:
                for t in [.14,.862]:
                    fast.donut(start.lerp(hub,t),u,.046,.012,'bronze',16,6)
                foot(fast,u,hub+u*.093,.108)
                fast.bolt(start+Z*.163,Z,.021)
        bot=C(a+.46,2.89,41.743)
        bottle(q,bot,.242,1.856,'graph' if i%2 else 'titan')
        for d in (.514,1.342):
            slings.rbox(a+.46,3.227,bot.z+d,(.673,.192,.078),'rib')
        slings.bent([bot+Z*1.831,bot+Z*2.016,bot-radial(a+.46)*.352+Z*2.132,C(a+.41,2.656,44.13),C(a+.40,2.867,44.283)],.025,'ring',count(12,7),.112)
    # Two sheathed runs along the aft wall. No schematics or routing data.
    tubes=Mesh('foil')
    for sg in [-1,1]:
        a=.043*sg
        route=[C(a,r,h) for r,h in [(4.008,26.387),(4.042,27.52),(4.048,31.15),(4.048,36.81),(3.958,39.636),(3.697,41.123),(3.327,42.318)]]
        if sg<0:
            route+=[C(a,2.832,44.575),C(a,2.132,46.368),C(a,1.247,46.672)]
        else:
            route+=[C(a,2.867,42.422),C(a,1.613,42.465),C(a,.127,42.556),C(a,.059,42.926)]
        rr=.107 if sg>0 else .143
        tubes.bent(route,rr,'foil' if sg>0 else 'titan',count(26,10),.32,7)
        if not g.WEB:
            for a0,b in zip(route,route[1:]):
                n=max(1,int((b-a0).length/.672))
                for k in range(n):
                    p=a0.lerp(b,(k+.50)/n)
                    tubes.donut(p,b-a0,rr+.001,.012,'gunmetal',22,6)
            for t in (.54,.816):
                head=route[3].lerp(route[4],t)
                fast.flange(head,Z,rr+.037,.061,'ring',24,10)
    add(q,'I01   Nose reserves & spherical vessel',c,root,whole=True)
    add(slings,'I02   Suspension & pressure bottles',c,root,.003,True)
    add(fast,'I03   Pins & collars',c,root,whole=True)
    add(tubes,'I04   Twin insulated lines',c,root,whole=True)

def bay(c,root):
    m=Mesh('rib');rail=Mesh('inner');piping=Mesh('titan');hardware=Mesh('bolt')
    # A deliberately empty payload bay, shown as a frame and service shelves.
    levels=[(27.875,4.271),(29.023,4.292),(30.25,4.296),(31.67,4.286),
            (34.004,4.286),(36.57,4.266),(38.762,4.148),(40.722,3.86),(42.557,3.417)]
    for j,(z,r) in enumerate(levels):
        if j==len(levels)-1:
            # The upper bearer supports all twelve stays. Show it whole even in a section.
            suspension=Mesh('rib')
            suspension.ring(r-.105,r+.069,z-.046,z+.046,'rib',count(128,64))
            suspension.ring(r-.111,r-.061,z-.06,z+.06,'ring',count(128,64))
            for i in range(6):
                a=pi/6+i*pi/3
                suspension.beam(C(a,3.417,42.584),C(a,3.402,43.127),.072,.101,radial(a),'titan')
                suspension.rbox(a,3.424,43.088,(.19,.223,.085),'ring')
            add(suspension,'I05a   Continuous support hoop',c,root,whole=True)
        else:
            m.ring(r-.105,r+.069,z-.046,z+.046,'rib',count(124,64))
        if not g.WEB:
            if j!=len(levels)-1:m.ring(r-.111,r-.061,z-.06,z+.06,'ring',128)
            for k in range(48):
                ang=k*TAU/48
                hardware.bolt(C(ang,r-.006,z+.046),Z,.016)
    for j in range(12):
        a=(j+.5)*TAU/12
        for (z,r),(z1,r1) in zip(levels,levels[1:]):
            p=C(a,r,z);q=C(a,r1,z1)
            rail.beam(p,q,.105,.14,radial(a),'titan')
            if z>31:
                b=a+(1 if j%2==0 else -1)*TAU/12
                rail.beam(p,C(b,r1,z1),.073,.09,radial((a+b)*.5),'ring')
            if not g.WEB:
                rail.beam(p-radial(a)*.057,q-radial(a)*.057,.162,.022,radial(a),'rib')
                rail.rbox(a,r-.048,z,(.116,.304,.186),'titan')
                for sg in [-1,1]:hardware.bolt(C(a,r-.106,z)+tangent(a)*.106*sg,-radial(a),.018)
        if j not in [0,3,5,6,8,11]:
            plate=C(a,3.993,32.632)
            eq=Mesh('gunmetal')
            eq.box(plate,(.439,.732,.715),'titan',basis(a))
            eq.box(plate-radial(a)*.222,(.026,.672,.657),'gunmetal',basis(a))
            for k in range(-2,3):
                eq.rbox(a,3.758,32.632+k*.096,(.037,.476,.027),'rib')
            for sg in (-1,1):
                for ix in (0,1,2):
                    x=tangent(a)*sg*(.161+ix*.055)
                    piping.bent([plate+x-Z*.302,plate+x-Z*.544,plate+x-Z*.606+radial(a)*.203,plate+x-Z*.981+radial(a)*.227],.016,'hose' if ix else 'ring',8,.076)
            add(eq,'I09   Equipment housing  %02d'%j,c,root,.011)
    for sg in (-1,1):
        for x in (.144,.181,.232):
            a=sg*x
            piping.bent([C(a,4.128,26.557),C(a,4.127,35.67),C(a,4.061,38.904),C(a,3.64,40.671),C(a,3.155,42.486)],.021 if x<.2 else .043,'gunmetal' if x<.2 else 'ring',8,.371)
        for z in (28.46,29.66,31.39,32.947,34.531,36.311,38.074,39.812):
            for dx in (0,1):
                span=sg*(.185+.037*dx)
                r=radius(z)-.36
                m.rbox(span,r,z,(.321,.426,.041),'titan')
    add(m,'I05   Payload bay • annular rails',c,root)
    add(rail,'I06   Lifting frame & cross bracing',c,root,.003)
    add(piping,'I07   Equipment looms',c,root)
    add(hardware,'I08   Inspection bolts',c,root)

def vessel_frames(c,root,ship):
    m=Mesh('inner');crowns=Mesh('rib');lines=Mesh('titan');clips=Mesh('bolt')
    name='S' if ship else 'B'
    poles=[(5.96,16.25),(18.98,25.58)] if ship else [(6.2,41.43),(44.35,65.11)]
    for k,(z0,z1) in enumerate(poles):
        n=ceil((z1-z0)/5.84)
        for j in range(n+1):
            z=lerp(z0,z1,j/n)
            m.ring(4.181,4.464,z-.024,z+.024,'titan',count(148,64))
            m.ring(4.183,4.214,z-.052,z+.052,'ring',count(144,64))
            if not g.WEB:
                for i in range(32):
                    a=TAU*i/32
                    m.poly([(4.182,z-.028),(4.44,z-.233),(4.449,z-.215),(4.449,z-.024)],tangent(a)*-.015,radial(a),Z,tangent(a)*.03,'rib')
                    clips.rod(C(a,4.241,z+.024),C(a,4.241,z+.035),.017,'ring',6)
        for a in [-.615,.915,2.691]:
            for j in range(3):
                b=a+.027*j;r=4.083
                bend=[C(b,4.435,z0-.26),C(b,r,z0-.123),C(b,r,z1+.163),C(b,4.424,z1+.32)]
                lines.bent(bend,.044 if j==1 else .028,'ring' if j else 'gunmetal',count(14,7),.114)
            for j in range(ceil((z1-z0)/1.62)):
                z=z0+.31+j*1.62
                if z>=z1:break
                m.rbox(a+.027,4.23,z,(.364,.369,.051),'rib')
                if not g.WEB:
                    for s in [-1,1]:clips.bolt(C(a+.027,4.045,z)+tangent(a)*(.14*s),-radial(a),.021)
    off=.21 if ship else .355
    # Straight centre tube supports, rotational ribbing and a separate lower volume.
    for i,z in enumerate([6.44,9.72,14.47] if ship else [10.95,13.3,21.77,31.63,38.61,42.05]):
        crowns.ring(off-.015,off+.078,z-.103,z+.103,'ring',count(64,28))
        if i%2==0:
            for j in range(4 if ship else 6):
                a=TAU*j/(4 if ship else 6)+.18
                q=C(a,off+.068,z);t=C(a,4.43,z+.19)
                m.rod(q,t,.032,'titan',count(12,6))
                m.rod(q,q.lerp(t,.055),.061,'gunmetal',12)
                if not g.WEB:
                    clips.rbox(a,4.426,z+.19,(.086,.355,.306),'titan')
                    for xx in (-.135,.135):
                        clips.bolt(C(a,4.379,z+.19)+tangent(a)*xx,-radial(a),.026)
        if not g.WEB:
            for j in range(18):
                a=TAU*j/18
                clips.bolt(C(a,off+.077,z),radial(a),.015)
    if not ship:
        for j in range(12):
            a=j*TAU/12
            crowns.rod(C(a,1.513,9.256),C(a,1.543,8.33),.047,'ring',10)
            crowns.beam(C(a,1.527,8.226),C(a,1.854,6.209),.094,.119,radial(a),'titan')
            crowns.beam(C(a,1.854,6.209),C(a,1.632,4.633),.072,.094,tangent(a),'ring')
            if not g.WEB:
                clips.rbox(a,1.8,6.208,(.183,.208,.151),'titan')
                clips.bolt(C(a,1.892,6.21),radial(a),.033)
        for r,z in [(1.612,4.569),(1.739,6.212),(1.617,8.31),(.744,9.429)]:
            crowns.ring(r-.091,r+.051,z-.091,z+.071,'ring',count(96,38))
    add(m,'I10   '+name+' / Internal ties & shell channels',c,root)
    add(lines,'I11   '+name+' / Inner wall tubes',c,root)
    add(crowns,'I12   '+name+' / Transfer sleeve detail',c,root,whole=True)
    add(clips,'I13   '+name+' / Structural retainers',c,root)
def build(scoll,s,bcoll,b):
    ship=collection('S7  /  Interior detail    舱内示意',scoll,3)
    nose=collection('S7a  /  Header tanks    鼻锥贮箱',ship,8)
    bayframes=collection('S7b  /  Payload bay    空舱框架',ship,8)
    booster=collection('B8  /  Interior detail    舱内示意',bcoll,3)
    forward(nose,s);bay(bayframes,s)
    vessel_frames(ship,s,True);vessel_frames(booster,b,False)
    mark('Interior display components complete')


