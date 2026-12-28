"""Printable B12. All longitudinal details follow the physical section seam."""
from common import *
from joints import pegs,sockets,bells

BREAKS=([5*(3.01+1.4*i) for i in range(4)] +
        [5*(8.61+1.83*i) for i in range(34)])
SHOULDER=23.88
FIN_DEPTH=2.36
ROOT_WIDTH=3.0

def fin():
    # A flat lower face means all diagonal vanes begin on the bed.
    # Keep the outer brace and 82 through-openings, with thicker webs.
    start=2.07;pitch=1.99;length=8*pitch;width=6*pitch
    rect=C.square((length,width)).translate((start,-width/2))
    diamond=poly([(-.679,0),(0,-.679),(.679,0),(0,.679)])
    voids=[]
    for i in range(1,16):
        for j in range(1,12):
            if (i+j)%2:
                voids.append(diamond.translate((start+i*pitch/2,-width/2+j*pitch/2)))
    assert len(voids)==82
    lattice=C.batch_boolean([rect]+voids,SUB)
    fork=poly([(-.18,-1.50),(start+.3,-width/2),(start+.3,width/2),(-.18,1.50)])
    slot=poly([(.30,-1.22),(2.08,-4.13),(2.08,-1.53),(.30,-.63)])
    fork=C.batch_boolean([fork,slot,slot.mirror((0,1))],SUB)
    tab=poly([(-5.95,-1.14),(-5.59,-1.5),(.76,-1.50),(.76,1.50),(-5.59,1.5),(-5.95,1.14)])
    main=axial(C.batch_boolean([lattice,fork,tab],ADD),-FIN_DEPTH/2,FIN_DEPTH/2)
    trim=[]
    for s in (-1,1):
        trim.append(box((start+length/2,s*(width/2-.23),1.23),(length,.46,.25)))
    trim.append(box((start+length-.23,0,1.23),(.46,width,.25)))
    trim.append(box((1.36,0,1.22),(1.58,2.26,.56)))
    for y in (-.57,.57):trim.append(cyl(.32,1.2,1.77,12,1.36,y))
    return united(main,trim)

def install_fin(m,angle):
    return at(m.translate((SHOULDER,0,PIVOT)),angle-90)

def barrel(lo,hi):
    profile=[(22.32,lo),(22.50,lo+.18)]
    for h in BREAKS:
        if h<lo+.62 or h>hi-.62:continue
        profile.extend([(R,h-.225),(22.625,h-.098),(22.625,h+.097),(R,h+.224)])
    profile.extend([(R,hi-.18),(22.32,hi)])
    return shell(profile,240)

def raceways(lo,hi):
    q=[]
    for a,r,v in [(180,23.37,.70),(2.349,23.02,.557)]:
        a0=max(lo,21.56);a1=min(hi,323.1)
        for j in (-1,1):
            m=cyl(.366,a0,a1,16,v*j,-r)
            foot=box((j*v,-(r+22.24)/2,(a0+a1)/2),(.54,r-22.24,a1-a0))
            q.append(at(m+foot,a))
        for z in np.arange(25.6,321,5.32):
            if z>lo+.6 and z<hi-.6:
                q.append(pad(a,(r+22.67)/2,z,2*v+1.,r-21.78,.48))
    for a,z0,z1,w in [(186.704,15.32,322.9,1.79),(191.574,20.36,222.9,1.04)]:
        bottom=max(z0,lo);top=min(z1,hi)
        q.append(pad(a,22.66,(top+bottom)/2,w,.87,top-bottom))
        for z in np.arange(z0+6.41,z1-.1,6.41):
            if lo+.3<z<hi-.3:q.append(pad(a,23.055,z,w+.24,.49,.4))
    return united(q)

def chine(opposed):
    # Side fairings with canted ends. The raised transverse joints stop just
    # short of each bevel, to maintain a continuous printable outer skin.
    zlo,zbase,ztop,zhi=15.08,24.03,121.48,130.30
    q=[rib(0,[(zlo,21.96,22.66,5.05),(zbase,21.96,29.12,5.18),
                (ztop,21.96,29.12,5.18),(zhi,21.96,22.65,5.05)])]
    for s in [-1,1]:
        q.append(box((2.40*s,-29.09,(zbase+ztop)/2),(.39,.48,ztop-zbase-.13)))
    for i in range(1,12):
        z=zlo+(zhi-zlo)*i/12
        q.append(box((0,-25.6,z),(5.48,7.14,.37)))
    h=92.2 if opposed else 72.98
    q.append(face(0,h,4.20,4.24,.38,28.84,29.47,16))
    q.append(face(0,h,3.24,3.25,.24,29.37,29.62,16))
    for z in (28.2,52.3,108.6):
        q.append(face(0,z,2.88,4.4,.44,28.86,29.36,16))
    slots=[]
    for z in [34.18,59.95,83.03,114.2]:
        for i in range(5):slots.append(box((0,-29.08,z+i*.87),(2.87,.76,.435)))
    return cut(united(q),slots)

def base_tools():
    features=[];cuts=[]
    features.extend([ring(22.22,23.57,6.03,7.22,240,.18),ring(22.14,23.32,13.97,15.03,240,.18)])
    for i in range(20):
        a=i*18
        # Flattened trapezoidal interface housings with a recess and crown.
        features.extend([rib(a,[(6.82,21.8,23.68,5.87),(11.32,21.8,23.87,5.66),(14.66,21.8,23.42,4.5)]),
           face(a,10.43,4.16,5.05,.47,23.37,24.04,12),
           face(a,10.36,3.53,4.1,.47,23.78,24.30,12)])
        for d in [-1,1]:
            features.append(at(box((d*2.7,-23.79,9.19),(.46,.50,3.67)),a))
        for j in range(4):cuts.append(pad(a,24.26,9.2+j*.766,2.65,.51,.345))
    for i in range(96):
        a=i*360/96
        features.append(pad(a,22.69,21.79,.48,.87,13.68))
    for j in range(12):
        a=j*30
        if j==6:continue
        features.append(face(a,21.29,2.44,3.95,.47,22.41,23.32,12))
        for i in range(3):cuts.append(pad(a,23.30,20.58+i*.77,1.75,.66,.39))
    # The main ground service plate is a relief. Its fittings are closed pockets.
    features.extend([face(180,23.12,7.44,9.32,.99,21.77,24.08),
        face(180,23.14,6.36,8.27,.83,23.8,24.41)])
    for x,y,r in [(-1.37,25.05,.93),(1.44,25.0,.74),(-1.52,21.89,.82),(1.36,21.72,1.0),(.14,20.12,.45)]:
        features.append(at(hole(0,0,y,23.97,24.78,r,20).translate((x,0,0)),180))
        cuts.append(at(hole(0,0,y,23.79,25.,r*.53,20).translate((x,0,0)),180))
    # Back up the small joint between the adjacent raceway and lower rib.
    features.append(pad(184.38,22.65,28.02,.90,1.00,1.65))
    return features,cuts

def lower():
    lo=5.85;hi=B_SPLIT
    structures,holes=base_tools()
    a=chine(False);b=chine(True)
    for i in range(4):structures.append(at(a if i%2==0 else b,45+90*i))
    structures.extend([ring(22.16,22.81,29.12,31.46,240,.18),ring(22.23,22.78,32.31,33.11,240,.12)])
    for j in range(24):
        a=j*15+7.5
        structures.append(face(a,30.21,2.75,1.16,.45,22.46,23.07,12))
    parts=[barrel(lo,hi),pegs('B',hi),bells(),raceways(lo,hi)]
    return finish(cut(united(parts,structures),holes),0.,hi)

def upper():
    lo=B_SPLIT;hi=B_HEIGHT
    fixed=[barrel(lo,hi),raceways(lo,hi),pegs('H',hi),
        ring(22.28,22.78,342.65,344.87,240,.13),ring(22.22,22.75,317.09,318.53,240,.19),
        ring(22.26,22.73,204.83,210.78,240,.12)]
    holes=[sockets('B',lo)]
    for i in range(96):
        a=i*3.75
        fixed.append(pad(a,22.69,331.45,.527,.88,25.9))
    for i in range(12):
        a=i*30+15
        fixed.extend([face(a,205.36,1.95,3.03,.32,22.38,23.25,12),hole(a,0,204.21,23.0,23.87,.59)])
        holes.append(hole(a,0,204.21,23.45,24.02,.30))
    for a in (90,270):
        fixed.extend([face(a,338.5,5.30,4.53,.64,22.31,23.77),
           face(a,338.49,4.24,3.61,.58,23.50,24.48),pad(a,25.05,338.49,3.2,2.5,1.95),
           face(a,206.17,4.8,8.26,.88,22.16,23.12),pad(a,23.27,205.13,3.35,.91,3.55)])
        for y in [-1,1]:
            for z in [337.32,339.64]:
                fixed.append(at(hole(0,0,z,23.52,24.33,.33,12).translate((y*1.77,0,0)),a))
        holes.append(pad(a,23.59,205,2.55,.76,2.46))
    for a in FIN_ANGLES:
        fixed.extend([face(a,PIVOT,6.57,6.25,.87,21.70,23.28,16),
            face(a,PIVOT,5.49,4.86,.84,22.94,23.56,16)])
        holes.append(pad(a,21.4,PIVOT,ROOT_WIDTH+2*TAB_GAP,8.35,FIN_DEPTH+2*TAB_GAP))
    for a,z,r in [(25,197,1.52),(158,219.2,2.04),(24.7,311.4,.95)]:
        fixed.append(hole(a,0,z,22.06,22.94,r,28))
        holes.append(hole(a,0,z,21.9,23.46,r*.68,28))
    return finish(cut(united(fixed),holes),lo,hi)
