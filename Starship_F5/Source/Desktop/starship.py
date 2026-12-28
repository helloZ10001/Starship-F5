"""Ship 30, including detachable double-tab wings and individually raised tiles."""
from common import *
from joints import pegs,sockets,flight_recesses
from relief import START,TIP,TIP_R,ZJ,ZC,OGIVE,JOIN,relief,radius

def station(forward):
    # Hinge offset from vehicle axis, lower end, lean, length, tab heights.
    # The hinge is enlarged slightly for the alignment keys.
    if forward:return 25.45,187.65,-.166,31.65,(5.,25.8)
    return 24.95,.675,0.,60.3,(6.8,53.5)

def install(m,forward,right=True):
    r,z,angle,_,_=station(forward)
    part=m.rotate((0,angle/D,0)).translate((r,0,z))
    return part if right else part.mirror((1,0,0))

def wing(forward,right):
    r,z,angle,h,tabs=station(forward)
    if forward:base=[(.07,.02),(2.84,.002),(3.58,3.102),(.327,6.33),(.07,6.33)]
    else:base=[(.07,.006),(3.29,.004),(3.29,7.54),(.337,12.06),(.07,12.06)]
    outline=poly(np.array(base)*5)
    # The continuous leeward face is the plate on the bed. Engraving is shallow.
    core=outline.extrude(2.25).rotate((90,0,0)).translate((0,1.25,0))
    name=('Fore.' if forward else 'Aft.')+('R' if right else 'L')
    tiles=relief(name)
    fixed=[core,tiles,cyl(1.22,0,h,48)]
    inner=outline.offset(-.652,mf.JoinType.Miter)
    border=(outline.offset(-.41,mf.JoinType.Miter)-inner).extrude(.5).rotate((90,0,0)).translate((0,1.52,0))
    lines=[border]
    for i,v in enumerate(tabs):
        t=4.35 if i else 5.15
        fixed.append(box((-2.94,.125,v),(7.98,2.25,t)))
        for sg in (-1,1):
            z1=v+sg*(t/2+.77)
            fixed.append(cyl(1.27,z1-.40,z1+.40,48))
    for v in np.arange(4.72,h-.68,4.72):
        lines.append(box((9.08,1.34,v),(15.37,.56,.292)))
    # Thin spine running inside the fixed rolled edge.
    for x in [4.23,9.19,14.17]:
        lines.append(box((x,1.41,h*.5),(.315,.62,h-2.19)))
    return finish(cut(united(fixed),lines).trim_by_plane((0,-1,0),-1.25),0.,h,tolerance=.0014)

def bearings(forward):
    r,z,angle,h,tabs=station(forward)
    land=[xz([(-8.0,.1),(-1.49,.1),(-1.49,h+.03),(-7.5,h+.03)],-1.78,1.78)]
    # Solid wedge sits on the ship. The second, tapered return rounds off the
    # top of the fairing and covers the miniature registration slot.
    tail0=h+.29
    land.append(xz([(-7.7,h-.87),(-1.48,h-.87),(-1.48,h+.24),(1.02,h+.53),
           (1.0,h+1.65),(-4.10,h+6.15),(-8.,h+6.16)],-1.91,1.91))
    land.append(box((-1.768,-1.77,(h+1.19)/2),(.53,.69,h-1.07)))
    openings=[]
    for i,v in enumerate(tabs):
        t=4.35 if i else 5.15
        land.append(box((-2.71,.0,v),(2.35,4.34,t+2.14)))
        openings.append(box((-4.14,.125,v),(6.59,2.25+2*TAB_GAP,t+2*TAB_GAP)))
    base=united(land)
    voids=united(openings)
    return [install(base,forward,side) for side in [False,True]],[install(voids,forward,side) for side in [False,True]]

def wrap(angle,extent,r0,r1,z,h,n=84):
    sect=poly([(r0,z-h/2),(r1,z-h/2),(r1,z+h/2),(r0,z+h/2)])
    return at(M.revolve(sect,n,extent),angle-90-extent/2)

def band(angle,extent,z,w):
    s=radius(z)
    sect=poly([(s-.315,z-w),(radius(z-w)+.105,z-w+.135),(radius(z+w)+.105,z+w-.135),(s-.315,z+w)])
    return at(M.revolve(sect,98,extent),angle-90-extent/2)

def skin_trim(lo,hi):
    rings=[]
    for k in range(1,21):
        z=9.15*k
        if lo+.3<z<hi-.3:
            rings.append(band(180,123 if z<150 else 91,z,.249))
    return rings

def equipment(lo,hi):
    top=min(135.45,hi);low=max(8.3,lo)
    item=[pad(186.51,22.68,(low+top)/2,2.04,.96,top-low)]
    slots=[]
    for z in np.arange(10.94,135.,5.6):
        if z<low+.28 or z>top-.28:continue
        item.append(pad(186.51,23.12,z,2.14,.43,.325))
    for a in (181.,175.61):
        item.append(at(cyl(.321,low,top,16,0,-22.81),a))
        item.append(pad(a,22.42,(low+top)/2,.48,.87,top-low))
    for a,z,w,h in [(190.51,100.70,3.28,3.82),(187.69,105.65,2.03,5.0),
      (191.03,128.65,3.23,3.39),(169.71,9.04,2.92,5.08),(186.90,29.09,1.47,2.66),
      (201.39,89.7,1.55,2.48),(128.98,31.4,1.88,2.19)]:
        if z<lo or z>hi:continue
        item.append(face(a,z,w,h,.31,22.06,23.63,12))
        item.append(face(a,z,w-.42,h-.44,.25,23.52,23.91,12))
        if w>2.2:
            for j in [-1,0,1]:slots.append(pad(a,23.92,z+j*.59,w*.6,.54,.311))
    return item,slots

def bay():
    # Two shoulders and a dark recessed slot give the dispenser its profile.
    z=154.7
    a=[wrap(180,86.17,22.22,22.83,z,5.52)]
    for side in (-1,1):
        a.append(hole(180+side*43.04,0,z,22.04,22.83,2.68,48))
    cutouts=[wrap(180,84,22.37,23.14,z,4.50)]
    for side in (-1,1):
        cutouts.append(hole(180+side*41.99,0,z,22.37,23.18,2.25,40))
    door=wrap(180,83.6,22.1,22.64,z,3.86)
    for side in (-1,1):
        door+=hole(180+side*41.8,0,z,22.01,22.64,1.90,40)
    a1=[]
    for j in range(-5,6):a1.append(face(180+j*6.67,z+2.47,1.1,.58,.18,22.28,23.14,12))
    for j in range(-2,3):a1.append(face(180+j*15.95,z-2.61,1.24,1.2,.21,22.18,23.17,12))
    a1.append(wrap(180,125,22.22,22.77,128.2,2.39))
    for j in range(-21,22):
        if j==-2:continue  # this saddle is occupied by the longitudinal line
        a1.append(pad(180+j*2.82,22.68,128.2,.36,.58,2.55))
    for side in [-1,1]:
        a1.append(hole(180+side*22.35,0,z+4.47,22.06,23.04,.497))
        a1.append(hole(180+side*22.35,0,z-4.47,22.06,23.04,.497))
    return a,cutouts,united(door,a1)

def aft():
    low,high=0.,S_SPLIT
    core=shell([(22.32,0),(22.5,.19),(22.50,high-.16),(22.34,high)],240)
    layers=relief('tube1')
    fixed,voids=bearings(False)
    equipment_panels,vents=equipment(low,high)
    features=skin_trim(low,high)+[core,layers,pegs('N',high)]+equipment_panels+fixed
    openings=voids+vents+[sockets('S',0),flight_recesses()]
    a=183.72
    features.extend([face(a,5.97,6.53,9.2,.89,21.89,23.43,20),face(a,5.68,5.91,7.88,.56,23.21,23.84,16)])
    for z,x,r in [(4.44,-1.205,1.),(4.44,1.205,1.),(6.685,0,.77),(6.95,1.655,.44),(6.95,-1.655,.44),(8.32,0,.4),(2.72,1.2,.39),(2.72,-1.2,.39)]:
        features.append(at(hole(0,0,z,23.32,24.31,r).translate((x,0,0)),a))
        openings.append(at(hole(0,0,z,23.52,24.51,r*.61).translate((x,0,0)),a))
    for j in range(-7,8):
        if abs(j)<2:continue
        features.append(face(180+j*8.478,15.37,.68,1.56,.197,22.21,22.87,12))
    return finish(cut(united(features),openings),low,high,tolerance=.002)

def nose():
    profile=[(22.34,S_SPLIT),(22.50,S_SPLIT+.16),(22.50,START)]
    for angle in np.linspace(0,JOIN,81)[1:]:
        profile.append((R-OGIVE*(1-cos(angle)),START+OGIVE*sin(angle)))
    a1=asin((249.32-ZC)/TIP_R)
    for a in np.linspace(JOIN,a1,18)[1:]:profile.append((TIP_R*cos(a),ZC+TIP_R*sin(a)))
    profile.extend([(1.736,249.44),(1.739,249.66),(1.36,249.81),(.84,249.95),(.33,250.)])
    skin=shell(profile,240)
    core=united(skin,relief('tube2'),relief('cone'))
    fixed,voids=bearings(True)
    add,subtract=equipment(S_SPLIT,250.)
    door,slot,lip=bay()
    features=skin_trim(S_SPLIT,250)+[core]+fixed+add+door
    for z,w in [(191.4,106),(203.90,83),(210.5,83),(221.5,88),(230.8,80)]:
        features.append(band(180,w,z,.323))
    features.append(hole(161.44,0,135.35,22.16,23.20,2.69,56))
    openings=[sockets('N',S_SPLIT)]+subtract+voids+slot+[hole(161.44,0,135.35,22.63,23.5,2.19,56)]
    for side in [-1,1]:
        for z in (136.1,137.9):
            openings.append(hole(180+side*31.13,0,z,21.34,23.36,.61,20))
        for z in [205.14,210.2]:
            rr=radius(z)
            features.append(hole(180+side*14.37,0,z,rr-.8,rr+.52,.82))
            openings.append(hole(180+side*14.37,0,z,rr-.12,rr+.7,.47))
        a=180+side*6.77
        z=203.05
        features.append(face(a,z,3.59,2.10,.35,radius(z)-.62,radius(z)+.52,16))
    panel=cut(united(features),openings)
    return finish(panel+lip,S_SPLIT,250.,tolerance=.002)
