"""Keyed, removable joints for an inert display miniature. Units: mm."""
from common import *
# Two different diameters suppress 180-degree assembly errors.
# The phase changes at the ring so the upper and lower joints can coexist.
# (angle about Z, distance from axis, radius, engagement)
JOINT={
    'B':[(0,11.4,3.25,5.25),(180,11.4,2.55,5.25)],
    'H':[(90,10.0,3.00,4.3),(270,10.0,2.40,4.3)],
    'S':[(0,14.0,2.86,4.8),(120,14.0,2.30,4.8)],
    'N':[(90,10.7,3.25,5.4),(270,10.7,2.55,5.4)],
}
def pegs(group,z):
    models=[]
    for a,r,t,l in JOINT[group]:
        x,y=polar(a,r)
        m=shell([(t,z-.8),(t,z+l-.55),(t-.55,z+l)],40)
        models.append(m.translate((x,y,0)))
    return united(models)

def sockets(group,z,gap=PIN_GAP):
    # A lead-in chamfer tolerates first-layer spread. Cone roofs support the
    # small blind holes when growing a section upwards from its lower datum.
    models=[]
    for a,r,t,l in JOINT[group]:
        x,y=polar(a,r)
        radius=t+gap
        models.append(shell([(radius+.48,z-.6),(radius+.48,z),
            (radius,z+.48),(radius,z+l+.48),(.16,z+l+.48+radius-.16)],40).translate((x,y,0)))
    return united(models)

def bells():
    # Rolled rim and flared outside of a miniature nozzle, with a blind recess.
    def bell(outer):
        return lathe([(0,6.9),(2.56 if outer else 2.26,6.9),(2.72 if outer else 2.53,5.68),
            (2.72 if outer else 2.53,4.66),(2.54 if outer else 2.35,4.46),
            (2.10,4.42),(2.42,2.74),(2.52,2.62),(2.52,2.33),(2.48,2.26),
            (2.74,.46),(2.81,.38),(2.81,.12),(2.72,0),(2.17,0),
            (2.08,.15),(1.77,1.82),(1.32,3.38),(.83,4.29),(.56,4.71),(0,5.01)],48)
    sl=bell(False);rim=bell(True)
    bank=[]
    for j,(n,r,a0) in enumerate(((3,4.195,0),(10,10.855,18),(20,19.29,0))):
        for i in range(n):
            x,y=polar(a0+360*i/n,r)
            bank.append((rim if j==2 else sl).translate((x,y,0)))
    return united(bank)

def flight_recesses():
    # These six blind reliefs leave a flat mating face for the separate ring.
    def nozzle(rad,depth):
        return shell([(rad,-.8),(rad,.09),(rad*.88,depth*.38),(rad*.61,depth*.73),
                      (rad*.35,depth*.91),(rad*.22,depth),(.16,depth+rad*.22-.16)],64)
    cuts=[]
    for vac in [False,True]:
        r,angle,center=(5.88,180,14.61) if vac else (2.84,0,4.185)
        core=nozzle(r-(.72 if vac else .63),7.3 if vac else 4.95)
        ann=lathe([(r,-1),(r,.76),(r+.14,.92),(r+.51,.92),(r+.57,.78),(r+.57,-1)],64)
        bell=united(core,ann)
        for j in range(3):
            x,y=polar(angle+j*120,center);cuts.append(bell.translate((x,y,0)))
    return united(cuts)

def interstage():
    # Open slot behind two rows of actual pierced windows, including the six
    # main posts. The thickened internal shield also acts as the upper register.
    body=lathe([(0,0),(22.34,0),(22.65,.21),(22.65,.62),(22.52,.72),
      (22.52,4.74),(22.61,4.85),(22.61,5.15),(22.52,5.26),
      (22.52,9.2),(22.65,9.34),(22.65,9.82),(22.48,10),
      (21.17,10),(21.17,.97),(18.93,.97),(18.93,7.74),
      (17.6,9.2),(17.6,9.72),(17.32,10),(0,10)],288)
    apertures=[];bosses=[]
    # 72 stations per row leave more material between slots than the master.
    for i in range(72):
        a=(i+.5)*5
        for z in [2.93,7.06]:
            w=1.21 if i%12 not in (0,11) else .95
            apertures.append(face(a,z,w,3.25,.21,20.7,23.1,12))
        if i%12==0:
            bosses.extend([pad(i*5,20.60,4.9,1.25,3.95,8.55),
                face(i*5,5.,1.34,2.80,.24,22.10,22.98,12)])
    skin=united(cut(body,apertures),bosses)
    return cut(united(skin,pegs('S',10)),sockets('H',0))

def test_coupon():
    # A small female coupon; test the two booster pegs before building the stack.
    main=rounded(11.6,34.5,2.4,20).extrude(10.4)
    # The two side slots test a spare grid fin and a short piece of the real
    # wing. The dimple at the larger peg end identifies the fin side.
    fin=box((2.95,-3.7,5.2),(6.70,3.0+2*TAB_GAP,2.36+2*TAB_GAP))
    wing=box((2.95,4.36,5.2),(6.70,2.25+2*TAB_GAP,5.15+2*TAB_GAP))
    return cut(main,sockets('B',0),fin,wing,face(0,5.3,3,3,.5,15.8,18.5))

def test_keys():
    return united(rounded(11.6,34.5,2.4,20).extrude(2.8),pegs('B',2.8))
