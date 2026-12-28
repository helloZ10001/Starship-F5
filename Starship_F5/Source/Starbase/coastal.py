"""Surrounding apron and a small coastal set for scale, not a site survey."""
from yard import *
from optics import ground_palette
SEALEVEL=-3.17
EDGE_PAD=[(-61,-16),(-31,-47),(54,-47),(91,-7),(91,134),(62,171),(-37,171),(-62,126),(-67,71),(-67,10)]
RAMP=[(-46,-11),(-24,-32),(42,-32),(54,-18),(54,55),(38,70),(-32,70),(-46,54)]
def noise2(x,y,key):
    def hash01(a,b):
        t=np.sin(44.11811*a+66.03269*b+61.44059*key)*10619.19878
        return t-np.floor(t)
    i=np.floor(x)
    j=np.floor(y)
    h=x-i;k=y-j
    h=h*h*(3-2*h);k=k*k*(3-2*k)
    p=(1-h)*hash01(i,j)+h*hash01(i+1,j)
    q=(1-h)*hash01(i,j+1)+h*hash01(i+1,j+1)
    return 2*((1-k)*p+k*q)-1.
def coast(x,y):
    # Broad dry channels divide the low marsh into irregular islands.
    w=x+31*np.sin(.011*y+.17)+17*np.sin(.024*y+1.2)+9*np.sin(.053*y)
    def f(s,k):return noise2((w+y*.481)/s,(y-x*.362)/s,k)
    a=f(212,3)
    b=f(81,17)
    c=f(32,42)
    d=f(15,72)
    fine=f(5.21,61)
    e=.263+1.401*a+.75*b+.38*c+.18*d+.131*fine
    ar=np.clip((w+620+98*np.sin(y*.0021)+.043*y)/31.,-1.,1.)
    near=1.-np.abs(ar)
    dike=np.clip(1.87-np.sqrt((x/83)**2+((y-57)/134)**2),0,1.0)
    rising=1.06+.84*b+.63*c-.131*d
    z=SEALEVEL+e*(1-near)+near*rising
    z=np.where(ar<-.02,SEALEVEL+1.26+8.1*ar+.18*d,z)
    z=np.maximum(z,SEALEVEL+(dike*3.66-.832+.26*b+.123*c+.075*fine))
    return np.minimum(z,-.47)
def land(c,p):
    o=Mesh('swell')
    o.patch([P(-29500,-29500,SEALEVEL),P(29500,-29500,SEALEVEL),
             P(29500,29500,SEALEVEL),P(-29500,29500,SEALEVEL)])
    o.finish('L01   Gulf and waterways',c,p)
    # Denser topology around the pad. One continuous mesh from surf to tidal flats.
    nx,ny=(173,181) if g.WEB else (390,443)
    tx=np.linspace(-1,1,nx);ty=np.linspace(-1,1,ny)
    x,y=np.meshgrid(449*tx+(tx**3)*np.where(tx>0,2160,495),444*ty+ty**3*2400)
    x=x+1.033*np.sin(14.379*x+1.366*y)
    y=y+.987*np.cos(5.337*y-9.308*x)
    z=coast(x,y)
    ids=np.arange(nx*ny,dtype=np.int32).reshape(ny,nx)[:-1,:-1].ravel()
    quads=np.stack((ids,ids+1,ids+1+nx,ids+nx),1)
    terrain=bpy.data.meshes.new('L02   Coast and salt flats')
    terrain.from_pydata(np.stack((x.ravel(),y.ravel(),z.ravel()),1).tolist(),[],quads.tolist())
    terrain.materials.append(M['flats']);terrain.update()
    terrain.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype=np.bool_))
    object_at(terrain.name,terrain,c,p)
    rng=np.random.default_rng(12279)
    # Small silhouette-forming clumps along the near shoreline.
    sea_oats=Mesh('green')
    budget=2141 if g.WEB else 11084
    xs=rng.uniform(-196,177,size=budget);ys=rng.uniform(-164,188,size=budget)
    zs=coast(xs,ys)
    for x,y,z in zip(xs,ys,zs):
        if -73<x<97 and -53<y<176 or z<SEALEVEL+.46:continue
        height=.134+.395*rng.random()
        size=.31+.59*rng.random();color=['dry','green','olive','bush','bush'][int(rng.random()*5)]
        q=P(x,y,z-height*.54)
        sea_oats.rod(q,q+Z*(height*1.67)+X*.121,size,color,5,size*.41,True,False)
        if not g.WEB and rng.random()>.64:
            for j in range(2):
                q1=q+P(size*rng.random(),size*rng.random())
                sea_oats.rod(q1,q1+Z*(height*1.48)+X*.09,.327,'dry' if j else 'olive',5,.158,True,False)
    sea_oats.finish('L03   Shore vegetation',c,p)

def apron(c,p):
    deck=Mesh('dust');pavement=Mesh('apron');edge=Mesh('stone')
    # Cast edge, stepped embankment and expansion seams.
    def off(shape,d,z):
        return [P(x*(1+d/76),61+(y-61)*(1+d/106),z) for x,y in shape]
    deck.loft([off(EDGE_PAD,d,z) for d,z in [(8.,-4.27),(4.1,-2.36),(1.6,-.371),(0.,-.132)]],'dust')
    for i in range(len(EDGE_PAD)):
        a,b=map(lambda t:P(*t,-.212),(EDGE_PAD[i],EDGE_PAD[(i+1)%len(EDGE_PAD)]))
        if i in (3,4):continue
        u=unit(b-a);v=Z.cross(u)
        steps=ceil((b-a).length/3.125)
        for j in range(steps):
            t=a.lerp(b,(j+.5)/steps)
            edge.box(t-Z*.44,((b-a).length/steps-.047,.52,1.45),'concrete',(u,v,Z))
            edge.box(t+Z*.285,((b-a).length/steps-.021,.58,.15),'lightcrete',(u,v,Z))
    # Access road disappearing into the middle distance.
    deck.box((366.,84.,-1.782),(560,17.37,2.813),'dust')
    deck.box((366.,84.,-.316),(560,12.08,.193),'asphalt')
    for j in (-1,1):
        edge.box((366,84+j*5.56,-.207),(560,.12,.025),'stripe')
        for i in range(24):
            y=84+j*6.284
            edge.box((100.5+i*8.,y,.068),(.135,.125,1.21),'concrete')
            edge.box((100.5+i*8.,y,.544),(.144,.141,.12),'hazard')
        edge.box((192.5,84+j*6.217,.445),(185.37,.103,.248),'post')
    for i in range(58):edge.box((92+i*9.93,84,-.206),(3.94,.132,.028),'stripe')
    for y in [84.0,141.7]:
        x0,x1=(19,95) if y<90 else (-44,62)
        pavement.box(((x0+x1)/2,y,-.12),(x1-x0,12.68,.134),'concrete')
    deck.poly(RAMP,Z*-.486,X,Y,Z*.489,'stone')
    for xx in range(-48,55,6):
        for yy in range(-36,68,6):
            shape=clip_poly(flat_rect(xx+.021,xx+5.982,yy+.018,yy+5.979),RAMP)
            if len(shape)>=3 and abs(area2(shape))>.073:
                pavement.poly(shape,Z*-.091,X,Y,Z*.157,'apron')
    # Long drain channels, service covers and painted bay limits.
    lines=Mesh('stripe');drains=Mesh('rail')
    for x in [-28.,32.]:
        drains.box((x,18.,.072),(.481,66.61,.037),'graphite')
        for i in (-1,1):drains.box((x+.218*i,18.,.094),(.057,66.61,.03),'rail')
        for z in np.arange(-15.,51.209,.39 if g.WEB else .12):
            drains.box((x,z,.093),(.353,.053,.031),'wash')
        for y in (-14.431,-3.39,15.38,26.781,39.785,46.622):
            j=-1 if x<0. else 1
            q=P(x+1.07*j,y,.084)
            drains.box(q,(1.135,.94,.057),'rail')
            drains.box(q+Z*.025,(1.022,.868,.041),'web')
            for t in (-1,1):
                drains.box(q+X*t*.29+Z*.043,(.08,.237,.027),'bogie')
    for j in range(48):
        a=j*TAU/48
        if abs(cos(a))>.733:continue
        lines.arc(a+.017,a+.107,21.413,21.507,.067,.075,'padmark',4)
    for x in [-22.5,22.5]:
        for y in (22,49):
            lines.box((x,y,.071),(.111,14.378,.01),'stripe')
            for i in (-1,1):lines.box((x+1.12*(1 if x>0 else -1),y+i*7.125,.072),(2.281,.121,.013),'stripe')
        for i in range(9):
            y=22+(i-4)*1.41
            lines.box((x,y,.074),(.24,.277,.014),'railYellow')
    # Windward approach stripes beside the table.
    for j in (-1,1):
        lines.box((11.465*j,-26.75,.072),(.158,8.086,.012),'stripe')
        for a in range(9):
            lines.box((12.701*j,-23.41-.814*a,.071),(2.661,.184,.01),'padmark',turn('Z',-.23*j))
        for k in range(8):
            lines.box((8.78*j,-31.109+k*.944,.078),(.118,.636,.018),'stripe')
    deck.finish('P01   Coastal embankment',c,p)
    pavement.finish('P02   Slabs with expansion joints',c,p,bevel=.014)
    edge.finish('P03   Seawall and approach road',c,p)
    lines.finish('P04   Faded ramp marks',c,p)
    drains.finish('P05   Drains and utility hatches',c,p)

def build(c,p):
    ground_palette()
    land_c=collection('G8   /   Coastal horizon   海岸',c,5)
    stage=collection('G7   /   Apron and ground systems   场坪',c,7)
    land(land_c,p)
    apron(stage,p)
    import equipment
    equipment.build(stage,p)
    mark('Coastal set and apron complete')
