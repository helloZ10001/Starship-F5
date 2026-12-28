"""Optional photographic study of a lit approach to the arms.
Procedural emission and water vapour illustrate scale. No telemetry, fluid
solver, engine model or flight prediction is used for these effects.
"""
from yard import *
from optics import Graph
import studio,skydome

class Field(Graph):
    def mix(self,a,b,t,x,y):
        # Keep all links explicit. Cycles 5.2 volume optimization cannot
        # reliably fold a legacy MixRGB node with an unlinked factor.
        if isinstance(b,str):
            diff=self.vec(tone(b)[:3],a,x-370,y-71,'SUBTRACT')
            return self.vec(a,self.vec(diff,t,x-189,y-63),x,y,'ADD')
        return self.add(a,self.mul(self.sub(b,a,x-391,y-77),t,x-198,y-69),x,y)

def envelope(label,color,step,direction=1,stretch=.1):
    m=bpy.data.materials.new('FX   /   '+label);M[label]=m
    m.diffuse_color=tone(color)
    mt=m.node_tree;mt.nodes.clear()
    a=Field(mt)
    v=a.n('VolumePrincipled',1780,310)
    v.inputs['Density Attribute'].default_value=''
    v.inputs['Temperature Attribute'].default_value=''
    v.inputs['Anisotropy'].default_value=.192
    v.inputs['Color'].default_value=tone(color)
    dest=a.n('OutputMaterial',2111,291);a.put(v.outputs[0],dest.inputs['Volume'])
    m.cycles.volume_step_rate=step
    t=a.n('TexCoord',-2009,306,'Volume envelope')
    q=t.outputs['Generated'];x,y,z=a.sep(q,-1803,754)
    if direction<0:z=a.sub(1.,z,-1611,735)
    st=a.vec(q,(2.,2.,0.),-1794,304)
    pt=a.vec(st,(1.,1.,0.),-1573,264,'SUBTRACT')
    n=a.n('VectorMath',-1362,387);n.operation='LENGTH';a.put(pt,n.inputs[0])
    radial=n.outputs[1]
    # Animated 3D texture coordinates sustain detail as the envelope shortens.
    drift=a.n('VectorMath',-1727,-121,'Moving gas field')
    drift.operation='ADD';a.put(q,drift.inputs[0])
    shift=drift.inputs[1]
    for f in (1,240):
        shift.default_value=(.012*(f-1)*stretch,0.,-direction*stretch*(f-1))
        shift.keyframe_insert('default_value',frame=f)
    p=drift.outputs[0]
    return a,v,z,radial,p,q

def response(n,pairs):
    for f,k in pairs:
        n.default_value=k;n.keyframe_insert(data_path='default_value',frame=f)

def burn_curve(node,factor):
    response(node,[(1,factor*1.03),(17,factor),(36,factor*1.119),(51,factor*.931),
                   (82,factor*1.04),(103,factor*.974),(114,factor*.904),(123,factor*.68),
                   (130,factor*.251),(136,0.),(240,0.)])

def flame_profile(tag,bundle):
    s,v,t,r,p,q=envelope(tag,'e07631',1.121 if bundle else .713,-1,.0197 if bundle else .071)
    # Radial fall-off and a sheared turbulent edge. Two different spatial
    # frequencies keep the column round at the bell and broken up at its tip.
    vec=s.vec(p,(1.,1.,3.87 if bundle else 4.57),-1475,-209)
    a=s.noise(vec,2.16,4,.624,-1234,-157,'Large eddies',.31)
    b=s.noise(vec,7.81,3,.607,-1224,-529,'Ragged edge',.117)
    f=s.mix(a,b,.285,-905,-109)
    small=s.sub(f,.5,-711,-261)
    dev=s.rng(t,0.,1.,.584 if bundle else .121,2.579,-711,-535)
    d=s.mul(small,dev,-485,-314)
    ay=s.ramp(t,[(0,.255),(.131,.32),(.379,.41),(.692,.419),(.899,.379),(1.,.327)] if bundle
         else [(0.,.384),(.044,.443),(.188,.334),(.471,.506),(.619,.411),(.913,.591),(1.,.362)],-874,676)
    u=s.add(ay,d,-247,545)
    margin=s.sub(u,r,15,531)
    body=s.rng(margin,-.013 if bundle else -.019,.231 if bundle else .183,0.,1.,234,493)
    atten=s.ramp(t,[(0.,0.),(.057,.413),(.196,.913),(.332,1.12),(.461,.912),(.734,.373),(.891,.125),(1.,0.)]
        if bundle else [(0.,.902),(.106,1.21),(.273,.977),(.479,1.15),(.677,.829),(.827,.646),(1.,0.)],
        -419,138,'Axial intensity')
    level=s.mul(atten,body,542,421)
    flicker=s.rng(b,.286,.689,.15,1.48,-673,-771)
    fac=s.mul(level,flicker,757,323)
    pale=s.ramp(body,[(0.,'ff3208'),(.177,'ff4410'),(.446,'ff730c'),(.751,'ffa534'),(.936,'ffd789'),(1.,'fff2cf')],523,48,'White core and warm edge')
    blue=s.rng(t,0.,.268,.0 if bundle else .47,0.,492,-268)
    color=s.mix(pale,'7776ff',blue,1066,72)
    point=s.n('Math',1164,533,'Glow envelope');point.operation='MULTIPLY'
    s.put(fac,point.inputs[0]);burn_curve(point.inputs[1],2.469 if bundle else 17.17)
    s.put(point.outputs[0],v.inputs['Emission Strength']);s.put(color,v.inputs['Emission Color'])
    s.put(s.mul(level,.008,997,-272),v.inputs['Density'])

def wake_profile(tag):
    s,v,t,r,p,q=envelope(tag,'bcb7b4',1.21,1,.007)
    n1=s.noise(s.vec(p,(2.,2.,1.12),-1471,-121),2.65,5,.623,-1237,-176,'Hot gas',.31)
    n2=s.noise(s.vec(p,(1.,1.,.43),-1496,-597),14.4,3.41,.58,-1264,-668,'Streamers',.118)
    x=s.mix(n1,n2,.22,-878,-144)
    a=s.rng(t,.118,.97,.769,.552,-718,717)
    f=s.rng(s.sub(x,s.mul(t,.196,-695,-416),-441,-74),.445,.634,0.,1.,-166,-189)
    d=s.math('ABSOLUTE',s.sub(r,a,-433,474),None,-236,434)
    g1=s.rng(d,.018,.197,1.,0.,15,333)
    er=s.ramp(t,[(0.,0.),(.081,.481),(.197,1.),(.477,.381),(.649,.201),(.918,.048),(1.,0.)],-32,736)
    strength=s.mul(s.mul(g1,f,477,274),er,689,282)
    color=s.ramp(f,[(0.,'ea340c'),(.221,'ff4209'),(.677,'ff841b'),(1.,'ffbc39')],616,81)
    glow=s.n('Math',1172,494);glow.operation='MULTIPLY';s.put(strength,glow.inputs[0])
    burn_curve(glow.inputs[1],2.416)
    s.put(glow.outputs[0],v.inputs['Emission Strength']);s.put(color,v.inputs['Emission Color'])
    s.put(s.mul(strength,.067,1049,-276),v.inputs['Density'])

def fire(c,rig):
    for tag,multiple in [('Triple',False),('Tail',True)]:flame_profile(tag,multiple)
    wake_profile('Recirculation')
    # The source points inherit the actual three centre nozzle origins.
    def cone(tag,anchor,height,r,name,start=0.,dir=-1):
        m=Mesh(tag)
        m.cyl(r,min(0.,height*dir),max(0.,height*dir),tag,24)
        ob=m.finish(name,c,anchor,loc=Z*start)
        ob.display_type='WIRE';ob.visible_shadow=False
        ob['description']='Illustrative volume • F12'
        channel(ob,'scale',2,[(1,1.021),(21,.976),(53,1.054),(68,1.011),(96,.903),
             (113,.861),(122,.588),(132,.195),(136,.03),(240,.03)])
        for f in (1,135,136,240):
            ob.hide_render=f>=136;ob.keyframe_insert(data_path='hide_render',frame=f)
        return ob
    for i in range(3):
        root=next(o for o in rig.children_recursive if o.get('engine_index',0)==i+1 and o.get('component')=='engine')
        cone('Triple',root,[13.177,14.542,14.076][i],1.369,'F01   Emission   /   '+str(i+1),.043)
    cone('Tail',rig,41.149,6.51,'F02   Merged envelope',-4.184)
    cone('Recirculation',rig,10.42,6.148,'F03   Lower rim glow',-1.118,1)
    for z,p,r in [(-2.612,2931,2.1),(-12.19,14742,5.46),(-29.19,20678,9.74)]:
        d=bpy.data.lights.new('F04   Warm spill','POINT')
        d.color=(1.,.299,.089);d.shadow_soft_size=r
        for f,k in [(1,.81),(40,1.1),(58,.922),(94,1.),(114,.833),(120,.617),(130,.244),(136,0.),(240,0.)]:
            d.energy=p*k;d.keyframe_insert(data_path='energy',frame=f)
        object_at(d.name,d,c,rig,loc=Z*z)

def cloud_shader(tag,soot=False):
    s,v,t,r,p,q=envelope(tag,'76716b' if soot else 'e3e6ea',1.548 if soot else 2.348,1,.00184)
    oc=s.n('ObjectInfo',-1946,-672).outputs['Random']
    u=s.vec(p,s.mul(oc,7.39,-1712,-529),-1456,-329,'ADD')
    grain=s.noise(u,5.26 if soot else 3.97,5.313,.683,-1231,-255,'Swirl',.49)
    b=s.noise(u,13.7,3,.643,-1213,-706,'Fine vapour',.21)
    a=s.mix(grain,b,.258,-895,-367)
    off=s.sub(a,.486,-621,-298)
    radius=s.vec(q,(.5,.5,.5),-1011,632,'DISTANCE')
    mask=s.sub(s.add(.264,s.mul(off,1.162,-418,-197),-196,206),radius,37,368)
    density=s.rng(mask,-.011,.109,0.,1.,235,382)
    outer=s.rng(radius,.361,.491,1.,0.,-882,221)
    f=s.mul(s.mul(density,outer,481,319),a,731,317)
    end=s.n('Math',1014,241,'Suspended vapour');end.operation='MULTIPLY'
    s.put(f,end.inputs[0])
    k=.0268 if soot else .203
    response(end.inputs[1],[(1,k*1.12),(120,k*.81),(161,k*.541),(201,k*.163),(240,k*.077)])
    v.inputs['Anisotropy'].default_value=.117 if soot else .247
    s.put(end.outputs[0],v.inputs['Density'])
    warmth=s.rng(a,.32,.725,.273,.074,932,-258)
    tint=s.ramp(a,[(.299,'c2cde0'),(.496,'e6e5e5'),(.568,'f5f0e3'),(.734,'d7dde7')],978,-579)
    if not soot:s.put(tint,v.inputs['Color'])
    lit=s.mul(end.outputs[0],.14 if soot else warmth,1344,-162)
    s.put(lit,v.inputs['Emission Strength'])
    v.inputs['Emission Color'].default_value=tone('636774' if soot else 'b3c7ef')

def mist(c,rig):
    def ball(tag,name):
        sphere=Mesh(tag)
        sphere.lathe([(cos(i*D),sin(i*D)) for i in [-89,-75,-60,-45,-30,-15,0,15,30,45,60,75,89]],tag,24)
        o=sphere.finish(name,c)
        o.display_type='WIRE';return o
    cloud_shader('Spray')
    cloud_shader('Soot',True)
    steam=ball('Spray','F05   Steam   /   01')
    seed=random.Random(512)
    places=[]
    for j in range(9):
        a=j*TAU/9+.175
        r=8.151+seed.random()*5.77
        p=C(a,r,3.+seed.random()*8.65)
        places.append((p,(19+seed.random()*17.,20.+seed.random()*13.,16.1+seed.random()*14.29)))
    for q,a in [((-17.,24.,18.),(29.,22.6,15.69)),((8.,31.,9.8),(19.,27.,12.44)),
          ((-22.,-19.,24.),(34.,26.,19.)),((-39.,-31.,16.),(35.,29.,20.)),
          ((7.1,-37.,21.),(37.,26.,21.4)),((-18.44,-47.,12.6),(31.,38.,19.737)),
          ((2.583,-13.756,30.),(23.,22.,14.61)),((-11.,-28.,27.),(28.,29.,18.61))]:
        places.append((V(q),a))
    for i,(x,scale) in enumerate(places):
        o=steam if not i else instance(steam,'F05   Steam   /   %02d'%(i+1),c,None)
        if i:o.animation_data_clear()
        o.rotation_euler.z=TAU*seed.random()
        o.scale=scale
        move=P(-.38,-.968,.377+seed.random()*.473)*(12.7+seed.random()*12.43)
        for j in range(3):
            channel(o,'location',j,[(1,x[j]-.39*move[j]),(124,x[j]),(240,x[j]+move[j])])
    haze=ball('Soot','F06   Warm air   /   01')
    for j in range(6):
        p=P(-2.173-j*1.298,2.13-j*1.839,70.61+j*5.446)
        v=haze if j==0 else instance(haze,'F06   Warm air   /   %02d'%(j+1),c,None)
        if j:v.animation_data_clear()
        v.parent=rig
        v.scale=(4.183+j*1.361,3.351+j*1.644,8.173+j*1.442)
        v.rotation_euler=(.316,-.202,0.)
        for k in range(3):channel(v,'location',k,[(1,p[k]),(130,p[k]),(240,p[k]+[-7.34,-9.12,11.6][k])])

IMAGES=[
 ('F01_Arrival',(0.,11.23,77.72),(90.17,-1.21),264.1,4952,3244,0.,314.,73),
 ('F02_Glow',(0,2.118,58.91),(121.607,-9.725),40.52,4096,3472,0.,61.411,48),
 ('F03_Engagement',(0,12.21,93.3),(-66.,10.4),113.71,4096,5036,0.,174.,101),
 ('F04_Wake',(0.,4.82,85.716),(69.37,48.48),77.36,4496,5292,13.54,119.373,88),
 ('F05_Thrusters',(0.,0.,57.071),(120.456,-49.84),16.043,4208,3840,22.147,31.37,67)]
def create(sc,rec):
    sc.world=rec.world
    for a in list(rec.collection.children):
        if not a.name.startswith('03'):sc.collection.children.link(a)
    bpy.context.window.scene=sc
    sc.cycles.volume_biased=True;sc.cycles.volume_bounces=1
    sc.cycles.volume_step_rate=1.582;sc.cycles.volume_max_steps=88
    sc.cycles.volume_preview_step_rate=4.0
    sc.view_settings.exposure=-.407
    sc['motion']='Fast photographic study. Frames, emission and cloud volumes are artistic. Render with Cycles.'
    for x in rec.timeline_markers:sc.timeline_markers.new(x.name,frame=x.frame)
    c=collection('05   /   Lit return    视觉效果',sc.collection,2)
    rig=next(o for o in sc.objects if o.name.startswith('B12   /   Approach'))
    fire(c,rig);mist(c,rig)
    cameras=collection('03   /   Return cameras    相机',sc.collection,1)
    shots=[]
    for spec in IMAGES:
        cam=studio.camera(cameras,*spec);cam.data.clip_start=.1;cam.data.clip_end=44500.
        shots.append(cam)
    studio.setup_shot(sc,shots[0],.55,80)
    skydome.photographic_glow(sc)
    bpy.context.view_layer.update()
    for ob in list(sc.objects):
        if ob.type in ('LIGHT','CAMERA') or ob.name.startswith(('L01','L02','L03','F0')):
            ob.hide_set(True)
    mark('Photographic return setup ready')
