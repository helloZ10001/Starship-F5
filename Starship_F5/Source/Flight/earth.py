"""Limb, open ocean, cloud decks and solar sparkle. Local direction field.

A true spherical horizon is intersected independently for every ray. Tables
from air.py are packed into the file. No network assets or render plug-ins.
"""
import bpy,numpy as np,math
from mathutils import Vector
from nodes import Graph
import air

def packed(name,data):
    h,w,_=data.shape
    im=bpy.data.images.new(name,width=w,height=h,alpha=True,float_buffer=True,is_data=True)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=data
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    im.file_format='OPEN_EXR'
    im.pack()
    assert im.packed_file
    return im

def uv(g,x,n):return g.mad(x,(n-1)/n,.5/n)

def atmosphere(g,k,d,mu,table):
    base=air.horizon(k)
    g.tag('01   Limb   /   地平线')
    t=g.sub(mu,base)
    above=g.m('GREATER_THAN',t,0)
    delta=g.m('DIVIDE',g.m('ABSOLUTE',t),g.mad(above,-2*base,1+base))
    v=g.mad(g.m('SQRT',delta),g.sub(above,.5),.5)
    g.tag('02   Scattering   /   大气散射')
    az=math.radians(air.STAGES[k][2])
    proj=g.v('NORMALIZE',g.prod(d,(1,1,0)))
    u=g.mul(g.m('ARCCOSINE',g.dot(proj,(math.sin(az),math.cos(az),0))),1/math.pi)
    sky=packed('F%d   •   Scatter'%(16+k),table['sky'])
    trans=packed('F%d   •   Optical depth'%(16+k),table['trans'])
    uvw=g.xyz(uv(g,u,sky.size[0]),uv(g,v,sky.size[1]),0)
    return g.texture(sky,uvw),g.texture(trans,uvw)

def ground(g,k,d,mu):
    ro=air.R+air.STAGES[k][0]
    g.tag('03   Planet   /   海面交点')
    q=g.mul(mu,-ro)
    t=g.sub(q,g.m('SQRT',g.pos(g.mad(q,q,air.R**2-ro**2))))
    p=g.scale(d,t)
    normal=g.v('NORMALIZE',g.off(p,(0,0,ro)))
    return p,normal,t

def weather(g,k,p,n,t):
    sun=air.sun(k);dry=air.STAGES[k][4]
    h=g.dot(n,sun)
    g.tag('04   Marine layers   /   海洋云系')
    # Wind-sheared bands. Rotating a large warp with the smaller weather
    # field creates the long bright wisps at the edge of a cloud deck.
    # A broad curving front with an opening of clear air behind it.
    center=((-78.,196.,-3.5),(267.,372.,-16.),(159.,231.,-6.))[k]
    radius=(238.,455.,320.)[k]
    width=g.mul(g.v('DISTANCE',p,center),1./radius)
    swirl=g.n('VectorRotate','Maritime low    /    旋流')
    swirl.rotation_type='Z_AXIS'
    g.feed(swirl,'Vector',p);g.feed(swirl,'Center',center)
    g.feed(swirl,'Angle',g.mul(g.pow(g.ramp(width,1.36,0.),2.55),(-2.3,-3.92,-2.15)[k]))
    v=g.off(swirl.outputs[0],(0,0,52*dry))
    scale_front=g.prod(v,(1.,.565,.7))
    weather=g.noise(scale_front,(.00345,.00255,.00226)[k],2.4,.579,.165)
    front=g.ramp(weather,.377,.631)
    broad=g.prod(v,(.0036,.0099,.0047))
    warp=g.dif(g.noise(broad,1.,3.4,.56,.28,True),(.5,.5,.5))
    f=g.off(v,g.prod(warp,(73.,24.,6.)))
    scale=g.prod(f,(.78,1.44,.92))
    banks=g.noise(scale,.009,3.8,.624,.078)
    macro=g.add(g.mad(front,.35,-.179),banks)
    shape=g.blend(g.off(p,(0,0,dry*52)),v,.136)
    local=g.dif(g.noise(shape,.11,3.4,.62,.194,True),(.5,.5,.5))
    s=g.off(g.off(shape,g.prod(warp,(9.,4.4,2.))),g.scale(local,3.8))
    ridge=g.noise(s,.099,5.6,.586,.175)
    cell=g.noise(g.off(s,g.scale(local,-2.45)),.516,4.6,.62)
    cirrus=g.noise(g.prod(f,(.5,3.4,1.02)),.036,5.4,.56,.38)
    broad_deck=g.ramp(macro,.353,.746)
    g.tag('05   Relief   /   对流云顶')
    def mask(m,r,c):
        field=g.add(g.mad(m,.473,-.233),g.mad(r,.415,-.225))
        field=g.add(field,g.mad(c,.25,-.093))
        return g.ramp(field,-.005,.085)
    fog=mask(macro,ridge,cell)
    body=g.pow(fog,.74)
    # Project a second sample towards the sun to find cloud shadows. A
    # compact fine normal term suggests the small sunlit cumulus crests.
    shift=g.off(s,tuple(x*3.9 for x in sun))
    under=g.noise(shift,.099,4.7,.59,.175)
    behind=mask(macro,under,.495)
    b=g.noise(g.off(g.off(s,g.scale(local,-2.45)),tuple(x*.59 for x in sun)),.516,4.6,.62)
    occlusion=g.ramp(g.add(g.sub(ridge,under),g.mul(g.sub(cell,b),.64)),-.188,.244)
    bank=g.mul(g.ramp(cirrus,.49,.722),g.inv(g.mul(.464,broad_deck)))
    bank=g.mul(bank,g.ramp(g.add(ridge,cell),.515,1.28))
    g.tag('06   Ocean   /   海面色')
    blue=g.blend((.0016,.011,.055),(.005,.048,.127),g.ramp(macro,.29,.72))
    blue=g.scale(blue,g.mad(behind,-.70,1.))
    cloud=g.blend((.139,.249,.397),(.99,.99,1.),occlusion)
    # Towering cores have a warmer crest, the thin fringe a blue cast.
    cloud=g.scale(cloud,g.mad(g.ramp(cell,.31,.645),.64,.68))
    albedo=g.blend(blue,cloud,body)
    albedo=g.blend(albedo,(.665,.793,.96),g.mul(bank,.463))
    return albedo,body,bank,h,macro

def environment(sc,k,folder):
    w=bpy.data.worlds.new('F%d    Cloud ocean    /    地球弧光'%(k+16))
    sc.world=w
    w.cycles.sampling_method='NONE'
    g=Graph(w)
    sun=air.sun(k);alt,e,az,power,seed,tint,bounce=air.STAGES[k]
    with np.load(folder/('air%d.npz'%k)) as table:
        assert np.allclose(table['settings'],[alt,e,az,power,seed,*sun,air.horizon(k)])
        d=g.n('TexCoord','World direction').outputs['Generated']
        mu=g.components(d)[2]
        haze,tr=atmosphere(g,k,d,mu,table)
    p,n,t=ground(g,k,d,mu)
    albedo,body,bank,h,macro=weather(g,k,p,n,t)
    g.tag('07   High sun   /   海面高光')
    # A wind-roughened sea reflects a narrow ribbon of light when seen
    # at grazing incidence. Clouds cast shadows across the glint.
    spec=g.pos(g.dot(g.v('REFLECT',d,n),sun))
    glitter=g.pow(spec,170)
    glitter=g.mul(glitter,g.inv(g.ramp(body,.0,.79)))
    glitter=g.mul(glitter,g.mad(bank,-.7,1))
    glitter=g.mul(glitter,g.mad(g.noise(p,1.8,3,.58),.98,.57))
    g.tag('08   Light   /   日夜分界')
    if k!=2:
        incoming=g.scale(tint,g.mad(g.pos(h),power/math.pi,.112))
        sea=g.scale(tint,g.mul(glitter,power*.38))
    else:
        night=g.ramp(h,-.125,.029)
        lit=g.scale((1,.594,.355),g.mul(g.pow(g.ramp(h,-.019,.167),1.25),.48))
        skylight=g.scale((.235,.46,1.),g.mad(night,.084,.0092))
        incoming=g.off(lit,skylight)
        sea=g.scale((1.,.421,.091),g.mul(glitter,g.mul(g.ramp(h,-.044,.076),1.04)))
    g.tag('09   Radiance   /   视线合成')
    lit=g.off(g.prod(incoming,albedo),sea)
    # Local contrast compensation for the long view through the air mass.
    haze=g.prod(haze,g.blend((.748,.902,1.17) if k!=2 else (1,1,1),(.32,.475,.69),g.ramp(mu,air.horizon(k),air.horizon(k)-.183)))
    color=g.off(haze,g.prod(tr,lit))
    # A soft glint and disc share their orientation with the physical sun.
    dot=g.dot(d,sun)
    edge=g.ramp(dot,.999972,.999984)
    glow=g.add(g.mul(g.pow(g.pos(dot),660),.173),g.mul(g.pow(g.pos(dot),15371),1.45))
    disk=g.mad(edge,48,glow)
    if k==2:
        disk=g.mul(disk,g.ramp(mu,air.horizon(k),air.horizon(k)+.069))
    color=g.off(color,g.scale(tint,disk))
    # Avoid expensive secondary evaluation deep inside the vehicle.
    path=g.n('LightPath')
    g.tag('10   Fill   /   多次反弹')
    indirect=g.blend((.0065,.0089,.0149),(.12*bounce,.196*bounce,.322*bounce),g.ramp(mu,.066,-1.))
    color=g.blend(color,indirect,g.m('GREATER_THAN',path.outputs['Ray Depth'],1.1))
    ob=g.n('Background','Earthshine    /    地照')
    g.feed(ob,'Color',color)
    g.feed(g.n('OutputWorld','World'),0,ob.outputs[0])
    g.layout()
    return w
