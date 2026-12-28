"""Shared procedural optics for the shore, water and sky. No image textures."""
from yard import *

class Graph:
    def __init__(self,tree):
        self.t=tree
        self.link=tree.links.new
    def n(self,kind,x,y,label=None):
        ob=self.t.nodes.new('ShaderNode'+kind)
        ob.location=(x,y)
        if label:ob.label=label
        return ob
    def put(self,val,inp):
        if isinstance(val,bpy.types.NodeSocket):self.link(val,inp)
        elif isinstance(val,str):inp.default_value=tone(val)
        elif hasattr(inp.default_value,'__len__') and len(inp.default_value)==4:
            inp.default_value=tuple(val)+(1.,) if len(val)==3 else val
        else:inp.default_value=val
    def math(self,mode,a,b,x,y,clip=False):
        q=self.n('Math',x,y)
        q.operation=mode;q.use_clamp=clip
        self.put(a,q.inputs[0])
        if b is not None:self.put(b,q.inputs[1])
        return q.outputs[0]
    def mul(self,a,b,x,y,clip=False):return self.math('MULTIPLY',a,b,x,y,clip)
    def add(self,a,b,x,y,clip=False):return self.math('ADD',a,b,x,y,clip)
    def sub(self,a,b,x,y,clip=False):return self.math('SUBTRACT',a,b,x,y,clip)
    def vec(self,a,b,x,y,mode='MULTIPLY'):
        n=self.n('VectorMath',x,y);n.operation=mode
        self.put(a,n.inputs[0]);self.put(b,n.inputs[1])
        return n.outputs[1 if mode in ('DOT_PRODUCT','DISTANCE') else 0]
    def ramp(self,a,colors,x,y,label=None,mode='LINEAR'):
        p=self.n('ValToRGB',x,y,label)
        ramp=p.color_ramp;ramp.interpolation=mode
        keys=ramp.elements;keys.remove(keys[1])
        for j,(pos,h) in enumerate(colors):
            e=keys.new(pos) if j else keys[0];e.position=pos
            if isinstance(h,str):e.color=tone(h)
            elif isinstance(h,(float,int)):e.color=(h,h,h,1.)
            else:e.color=tuple(h)+(1.,)
        self.put(a,p.inputs[0])
        return p.outputs[0]
    def noise(self,vector,scale,detail,rough,x,y,label=None,d=0.):
        n=self.n('TexNoise',x,y,label)
        self.put(vector,n.inputs['Vector'])
        self.put(scale,n.inputs['Scale'])
        self.put(detail,n.inputs['Detail']);self.put(rough,n.inputs['Roughness'])
        self.put(d,n.inputs['Distortion'])
        return n.outputs['Fac']
    def mix(self,a,b,t,x,y,mode='MIX',label=None):
        n=self.n('MixRGB',x,y,label);n.blend_type=mode
        for v,k in ((t,0),(a,1),(b,2)):self.put(v,n.inputs[k])
        return n.outputs[0]
    def sep(self,vec,x,y):
        n=self.n('SeparateXYZ',x,y);self.put(vec,n.inputs[0]);return n.outputs
    def rng(self,a,lo,hi,from_,to_,x,y):
        n=self.n('MapRange',x,y)
        for j,v in enumerate((a,lo,hi,from_,to_)):self.put(v,n.inputs[j])
        return n.outputs[0]
    def normal(self,a,amount,dist,x,y):
        n=self.n('Bump',x,y)
        for v,i in [(amount,'Strength'),(dist,'Distance'),(a,'Height')]:self.put(v,n.inputs[i])
        return n.outputs[0]

def base(key,col,r,m=0.):
    a=mat(key,col,r,m,0.)
    g=Graph(a.node_tree)
    p=a.node_tree.nodes['Principled BSDF'];p.location=(630,123)
    out=next(n for n in a.node_tree.nodes if n.type=='OUTPUT_MATERIAL');out.location=(1420,91)
    coord=g.n('NewGeometry',-1760,231).outputs['Position']
    return g,p,out,coord

def fade(g,bsdf,end,near,far,strength):
    # Thin out very distant terrain into the same world shader that lights it.
    path=g.n('LightPath',437,-656)
    haze=g.rng(path.outputs['Ray Length'],near,far,0.,strength,678,-632)
    clear=g.n('BsdfTransparent',931,-332)
    blend=g.n('MixShader',1131,-38,'Sea haze')
    g.put(haze,blend.inputs[0]);g.put(bsdf.outputs[0],blend.inputs[1])
    g.put(clear.outputs[0],blend.inputs[2]);g.put(blend.outputs[0],end.inputs[0])

def ground_palette():
    g1,p,out,v=base('flats','6a6f52',.843)
    z=g1.sep(v,-1410,518)[2]
    u=g1.vec(v,(1.,1.,.26),-1517,225)
    large=g1.noise(u,.086,7,.621,-1256,182,'Beds of marsh grass',.358)
    small=g1.noise(u,1.02,5,.663,-1238,-212,'Saline crust',.29)
    plant=g1.noise(u,4.11,3,.614,-1238,-639,'Tussocks')
    height=g1.rng(z,-3.37,.38,0.,1.,-1007,532)
    grain=g1.mul(g1.sub(small,.508,-965,-197),.335,-754,-176)
    soil=g1.mul(g1.sub(large,.516,-944,78),.54,-743,82)
    mix=g1.add(g1.add(height,soil,-534,302),grain,-313,254,True)
    t=g1.ramp(mix,[(0.,'343735'),(.069,'4e5147'),(.107,'9a8565'),(.14,'aea080'),(.219,'797258'),(.284,'646649'),
        (.392,'595f3a'),(.561,'454c31'),(.671,'585c37'),(.771,'80804b'),(1.,'90835e')],-67,224,'Salt flats, silt and scrub')
    inp=g1.ramp(plant,[(0,'40382d'),(.44,'797763'),(.613,'c1b998'),(1.,'e7dcc5')],-682,-429)
    t=g1.mix(t,inp,.396,346,195,'MULTIPLY')
    g1.put(t,p.inputs['Base Color'])
    g1.put(g1.rng(height,0.,.23,.31,.87,31,-81),p.inputs['Roughness'])
    g1.put(g1.normal(g1.mix(small,plant,.493,-375,-570),.59,.228,91,-381),p.inputs['Normal'])
    fade(g1,p,out,249.,2880.,.95)

    h,p,out,v=base('swell','314a51',.239,.136)
    horiz=h.vec(v,(.382,1.083,.11),-1443,44)
    upper=h.noise(horiz,.71,5,.64,-1180,29,'Wind chop',.628)
    longwave=h.noise(h.vec(v,(.12,.62,.18),-1448,405),.16,5,.658,-1162,411,'Cross swell',.37)
    short=h.noise(h.vec(v,(.985,1.667,.3),-1447,-382),2.316,3,.553,-1193,-386,None,.072)
    t=h.mix(h.mix(upper,longwave,.291,-921,164),short,.283,-651,97)
    color=h.ramp(longwave,[(.12,'182b36'),(.47,'304a50'),(.813,'456168')],-547,441,'Water depth')
    h.put(color,p.inputs['Base Color'])
    # Two wave lengths survive foreshortening. Facets are split by wind shear.
    broad=h.vec(v,(.239,.711,.01),-1457,-902)
    a=h.noise(broad,.522,3.482,.53,-1245,-869,'Wave direction',.173)
    b=h.noise(h.vec(v,(.082,1.,.42),-1429,-1370),.237,4.,.615,-1132,-1326,'Long swell',.134)
    nz=h.n('CombineXYZ',-483,-799,'Facet normal')
    h.put(h.rng(a,.24,.766,-.186,.186,-859,-866),nz.inputs[0])
    h.put(h.rng(b,.23,.77,-.127,.127,-811,-1217),nz.inputs[1])
    nz.inputs[2].default_value=1.
    normal=h.normal(t,.303,.097,-131,-19)
    h.put(nz.outputs[0],normal.node.inputs['Normal'])
    h.put(normal,p.inputs['Normal'])
    h.put(h.rng(upper,.2,.75,.133,.241,-219,-268),p.inputs['Roughness'])
    depth=h.n('BsdfDiffuse',623,519,'Depth and haze')
    h.put(h.ramp(longwave,[(.153,'365059'),(.838,'546870')],-264,671),depth.inputs['Color'])
    glare=h.n('MixShader',890,219)
    h.put(h.rng(t,.33,.619,.237,.48,174,416),glare.inputs[0])
    h.put(depth.outputs[0],glare.inputs[1]);h.put(p.outputs[0],glare.inputs[2])
    fade(h,glare,out,1647.,14723.,1.)

    o,p,out,v=base('apron','98958f',.761,.019)
    broad=o.noise(v,.178,7,.662,-1417,397,'Patches',.42)
    fine=o.noise(v,1.72,6,.751,-1417,7,'Cracks and aggregate',.581)
    speck=o.noise(v,13.12,4,.71,-1417,-423,'Grain')
    n=o.add(o.mul(broad,.38,-1187,478),o.mul(fine,.46,-1187,252),-959,394)
    t=o.add(n,o.mul(speck,.16,-969,72),-746,349)
    concrete=o.ramp(t,[(.213,'56524d'),(.326,'817b72'),(.492,'a4a299'),(.585,'b1afa3'),(.74,'bebdb1')],-473,512)
    dist=o.vec(v,(0.,0.,.04),-1163,-442,'DISTANCE')
    edge=o.rng(dist,10.68,25.81,1.,0.,-894,-407)
    near=o.add(edge,o.mul(o.sub(broad,.532,-879,-195),1.551,-689,-196),-490,-397,True)
    dirt=o.mul(near,.762,-283,-372)
    colored=o.mix(concrete,'524c42',dirt,6,367)
    o.put(colored,p.inputs['Base Color'])
    o.put(o.normal(o.mix(speck,fine,.395,-221,-35),.473,.032,243,-95),p.inputs['Normal'])
    o.put(o.rng(fine,.23,.712,.418,.812,33,-391),p.inputs['Roughness'])
    for k,s in [('dust','ab9880'),('stone','8a8070'),('asphalt','5c5954'),
                 ('green','767e52'),('dry','958566'),('olive','626348'),('bush','555e40')]:
        mat(k,s,.867,.029,.51,.852,.718)
    mat('enamel','d1d1c9',.491,.265,.163,.911,.351)
    mat('vessel','e1e0d9',.392,.331,.167,.847,.316,.0,.37)
    mat('insulation','b5bbb6',.581,.256,.164,1.43,.47)
    mat('teal','275769',.417,.283,.216)
    mat('cond','a9aaad',.357,.573,.157)
    mat('lens','1a3240',.157,.75,.008)
