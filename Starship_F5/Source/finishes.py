"""All shading is procedural. No external textures or fonts are required."""
from geometry import *
import geometry as g

def tone(code):
    rgb=bytes.fromhex(code)
    return tuple((v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in rgb)+(1.,)

def material(key,label,base,metal,rough,kind='',coat=.0):
    m=bpy.data.materials.new(label);M[key]=m
    m.use_nodes=True
    col=tone(base) if isinstance(base,str) else base
    m.diffuse_color=col;m.metallic=metal;m.roughness=rough
    tree=m.node_tree
    nodes=tree.nodes
    b=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    b.location=(670,240)
    b.inputs['Base Color'].default_value=col
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=.21
    if kind=='tile' or key=='nose':
        b.inputs['Specular IOR Level'].default_value=.335
    if not kind or g.WEB:return m
    out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');out.location=(1000,240)
    link=tree.links.new
    def node(t,x,y,label=''):
        l=nodes.new('ShaderNode'+t);l.location=(x,y);l.label=label
        return l
    xyz=node('TexCoord',-1700,210,'Scale in metres').outputs['Object']
    def mathop(op,a,b,x,y,label=''):
        q=node('Math',x,y,label);q.operation=op
        for i,v in enumerate([a,b]):
            if isinstance(v,(float,int)):q.inputs[i].default_value=v
            elif v is not None:link(v,q.inputs[i])
        return q.outputs[0]
    def noise(scale,x,y,detail=3,roughness=.53,label=''):
        mul=node('VectorMath',x,y,label)
        mul.operation='MULTIPLY'
        link(xyz,mul.inputs[0]);mul.inputs[1].default_value=scale
        tex=node('TexNoise',x+185,y)
        link(mul.outputs[0],tex.inputs['Vector'])
        tex.inputs['Scale'].default_value=1
        tex.inputs['Detail'].default_value=detail
        tex.inputs['Roughness'].default_value=roughness
        return tex.outputs['Fac']
    def bump(stream,strength,dist,x,y,prev=None,name=''):
        t=node('Bump',x,y,name);link(stream,t.inputs['Height'])
        t.inputs['Strength'].default_value=strength;t.inputs['Distance'].default_value=dist
        if prev:link(prev,t.inputs['Normal'])
        return t.outputs[0]
    def pick(a,l,r,x,y,label=''):
        n=node('MixRGB',x,y,label)
        link(a,n.inputs[0])
        for i,v in enumerate([l,r]):
            if hasattr(v,'node'):link(v,n.inputs[i+1])
            else:n.inputs[i+1].default_value=v
        return n.outputs[0]
    def strength(k,add=0):
        return tuple(clamp(c*k+add) for c in col[:3])+(1.,)
    if kind in ('hull','cone','alloy'):
        b.inputs['Anisotropic'].default_value=.19 if 'Anisotropic' in b.inputs else 0
        large=noise((1.44,1.44,1.88),-1420,640,3,.41,'Subtle sheet distortion')
        brush=noise((2.1,2.1,134.),-1420,300,2,.57,'Circumferential brushing')
        stains=noise((10.,10.,.72),-1420,-70,4,.55,'Draw marks')
        light=pick(stains,strength(.746),strength(1.233),-685,50,'Steel tint')
        r1=mathop('ADD',mathop('MULTIPLY',brush,.15,-804,520),rough-.108,-605,525)
        r2=mathop('ADD',mathop('MULTIPLY',stains,.16,-805,342),-.08,-605,342)
        roughmap=mathop('ADD',r1,r2,-370,440)
        n0=bump(large,.486,.015 if kind!='alloy' else .0035,-785,-318,None,'Cold rolled waves')
        n1=bump(brush,.24,.00022,-573,-317,n0,'Micro scratches')
        n2=bump(stains,.28,.00105,-351,-310,n1,'Mill finish')
        if kind=='hull':
            # Parallel rows of spot welds following the internal stringers.
            sep=node('SeparateXYZ',-1650,-715);link(xyz,sep.inputs[0])
            a=mathop('ARCTAN2',sep.outputs[0],sep.outputs[1],-1450,-550)
            a=mathop('MULTIPLY',a,96/TAU,-1260,-542)
            a=mathop('FRACT',a,None,-1060,-542)
            a=mathop('SUBTRACT',a,.5,-855,-542)
            a=mathop('ABSOLUTE',a,None,-665,-542)
            a=mathop('SUBTRACT',a,.117,-475,-542,'Pairs')
            a=mathop('MULTIPLY',a,19,-280,-542)
            z=mathop('MULTIPLY',sep.outputs[2],9.84,-1250,-780)
            z=mathop('FRACT',z,None,-1053,-780)
            z=mathop('SUBTRACT',z,.5,-850,-780)
            z=mathop('MULTIPLY',z,5.92,-663,-780)
            sq1=mathop('MULTIPLY',a,a,-88,-552)
            sq2=mathop('MULTIPLY',z,z,-89,-793)
            f=mathop('ADD',sq1,sq2,100,-695)
            # A narrow heat-affected halo and local tint break up regular
            # stamp rows in close views. The coordinates stay fixed to the shell.
            halo=mathop('SUBTRACT',1,mathop('MULTIPLY',f,.375,123,-1012),317,-1012)
            halo.node.use_clamp=True
            halo=mathop('MULTIPLY',halo,.188,507,-1012,'Annealed rim')
            mottling=pick(brush,tone('584537'),tone('a77758'),-32,841,'Oxide at the dimples')
            light=pick(halo,light,tone('a8795f'),-33,584,'Weld boundary')
            depth=mathop('ADD',mathop('MULTIPLY',brush,1.07,-84,-1277),.518,135,-1277)
            f=mathop('SUBTRACT',depth,f,295,-695,'Spot weld heat marks')
            f.node.use_clamp=True
            light=pick(f,light,mottling,320,121,'Local heat tint')
            roughmap=mathop('ADD',roughmap,mathop('MULTIPLY',halo,.49,335,-1271),490,438,'Oxide sheen')
            n2=bump(f,.48,.0020,372,-238,n2,'Spot weld relief')
        link(n2,b.inputs['Normal'])
        link(light,b.inputs['Base Color']);link(roughmap,b.inputs['Roughness'])
    elif kind in ('tile','metal','foil','bell','heat'):
        c=kind
        grain=noise((64,64,64) if c!='foil' else (57,57,17),-1020,245,3,.63,'Fine aggregate')
        cloud=noise((3.7,3.7,4.2) if c!='bell' else (22,22,2.4),-1020,-141,4,.62,'Surface bloom')
        texture=pick(cloud,strength(.64),strength(1.36),-464,300)
        if key.startswith('tile') or key=='nose':
            # Scattered darker marks on the silicate coating and light ceramic dust.
            marks=noise((19.5,17.,5.4),-1040,747,3,.485,'Faint handling streaks')
            f=mathop('SUBTRACT',marks,.627,-569,761)
            f=mathop('MULTIPLY',f,4.31,-389,761)
            f.node.use_clamp=True
            texture=pick(f,texture,strength(.209),-44,728,'Dark marks')
            t=mathop('SUBTRACT',cloud,.608,-382,1065)
            t=mathop('MULTIPLY',t,2.85,-204,1065)
            t.node.use_clamp=True
            texture=pick(t,texture,strength(1.916),225,768,'Graphite bloom')
        link(texture,b.inputs['Base Color'])
        roughmap=mathop('ADD',mathop('MULTIPLY',grain,.19,-396,65),rough-.090,-166,64)
        link(roughmap,b.inputs['Roughness'])
        grain_amp={'foil':.006,'tile':.00046,'bell':.00030,'heat':.0011,'metal':.00035}[c]
        n0=bump(cloud,.36,.002 if c!='foil' else .008,-391,-219)
        link(bump(grain,.38,grain_amp,54,-155,n0),b.inputs['Normal'])
    elif kind in ('feltmat','ceramic','char'):
        grain=noise((830.,830.,830.),-1220,155,3,.67,'Fiber grain')
        large=noise((38.,38.,62.),-1220,420,3,.54,'Surface variation')
        c=pick(large,strength(.74),strength(1.15),-622,386)
        c=pick(grain,c,strength(.824),-442,232)
        fine=bump(grain,.57,.00053,-438,16)
        if kind=='feltmat':
            sep=node('SeparateXYZ',-1370,-331);link(xyz,sep.inputs[0])
            def cross(axis,y):
                a=mathop('MULTIPLY',sep.outputs[axis],224.,-1150,y)
                b=mathop('FRACT',a,None,-958,y)
                d=mathop('SUBTRACT',b,.5,-766,y)
                d=mathop('ABSOLUTE',d,None,-582,y)
                return mathop('LESS_THAN',d,.049,-398,y)
            grid=mathop('MAXIMUM',cross(0,-371),cross(1,-641),-191,-474)
            c=pick(grid,c,strength(.36),32,250,'Retention mesh')
            fine=bump(grid,.43,.00019,47,-129,fine)
        elif kind=='ceramic':
            cell=node('TexVoronoi',-1274,-531,'Pores')
            link(xyz,cell.inputs['Vector'])
            cell.inputs['Scale'].default_value=893.
            pore=mathop('LESS_THAN',cell.outputs[0],.22,-830,-358)
            c=pick(pore,c,strength(.606),-61,315)
            fine=bump(pore,.41,.00027,87,-94,fine)
        link(fine,b.inputs['Normal']);link(c,b.inputs['Base Color'])
    return m

def make():
    # Names describe the visual finishes, not certified material compositions.
    mat=material
    mat('steel','01  /  304L • mill finish','c5c8cc',.896,.277,'hull',.08)
    mat('light','02  /  304L • brushed','d7d8d8',.88,.255,'hull',.08)
    mat('cool','03  /  304L • cool passivation','bdc3ca',.90,.291,'hull',.06)
    mat('warm','04  /  304L • warm passivation','c9c7c4',.90,.28,'hull',.065)
    mat('satin','05  /  spun alloy • ogive','bec0c4',.88,.315,'cone')
    mat('spun','06  /  spun alloy • light','d2d3d4',.90,.29,'cone')
    mat('skin','07  /  brushed flight surfaces','d7d8d9',.79,.31,'alloy')
    mat('fps','08  /  milled leading edge','96999c',.85,.325,'alloy')
    mat('rib','09  /  pressed channel','acb0b7',.84,.29,'metal')
    mat('ring','10  /  machined steel','d6d9db',.91,.227,'metal')
    mat('weld','11  /  seam fillet','888483',.84,.37,'metal')
    mat('halo','12  /  heat affected zone','978779',.82,.36,'metal')
    mat('titan','13  /  heat shield alloy','747982',.803,.34,'metal')
    mat('bright','14  /  specular trim','ece9df',.94,.185)
    mat('graph','15  /  ceramic black','292e35',.43,.486,'heat')
    mat('recess','16  /  graphite • recess','10141a',.22,.642)
    mat('black','17  /  anti-glare coating','171a1e',.14,.51,'heat')
    mat('fabric','18  /  silica fabric','c7c1b4',.13,.742,'foil')
    mat('felt','19  /  gap filler','56504d',.26,.701)
    mat('mat','20  /  ablator','242223',.17,.74,'tile')
    for i,cc in enumerate(['292b2f','242629','303236','2b2d32','25272b','2c2e31','2b2929','353639']):
        mat('tile'+str(i),'21.%s  /  HRSI • graphite %s'%(i,i+1),cc,.066,.477+i*.010,'tile')
    mat('tpsedge','22  /  ceramic edge','403f40',.1,.50,'tile')
    mat('nose','23  /  nose cap','1f2023',.14,.51,'heat')
    mat('bolt','24  /  plated fastener','d1c8b6',.85,.266)
    mat('washer','25  /  washer','605e5c',.8,.42)
    mat('foil','26  /  reflective wrap','9d9e9e',.8,.342,'foil')
    mat('copper','27  /  copper alloy','b5774b',.84,.34,'metal')
    mat('gold','28  /  amber conversion coating','b6935f',.81,.325,'metal')
    mat('bronze','29  /  oxidized Inconel','796152',.71,.343,'bell')
    mat('burn','30  /  nozzle interior • temper','966c56',.70,.435,'bell')
    mat('throat','31  /  nozzle interior • throat','383235',.75,.39,'bell')
    mat('nozzle','32  /  nozzle exterior','4c5054',.76,.36,'bell')
    mat('vac','33  /  vacuum extension','898785',.84,.343,'bell')
    mat('hose','34  /  insulated flex hose','293342',.6,.41,'heat')
    mat('blue','35  /  blue sleeve','243e85',.37,.40)
    mat('ox','36  /  violet heat tint','504654',.68,.34,'bell')
    mat('ledge','37  /  ablative engine shroud','5d5657',.54,.544,'heat')
    mat('sensor','38  /  telemetry panel','181f27',.47,.247,'metal',.22)
    mat('lens','39  /  optical glass','123141',.43,.097,'',.72)
    mat('white','40  /  registration ink','e3e0d2',.04,.47)
    mat('darkink','41  /  flight marks','171c21',.10,.51)
    mat('warning','42  /  witness paint','ad3920',.22,.48)
    mat('grid','43  /  high temperature black','373b40',.67,.385,'metal')
    mat('gridedge','44  /  exposed fin edges','777472',.76,.337,'metal')
    mat('carbon','45  /  thrust deck tiles','353437',.47,.45,'heat')
    mat('gunmetal','46  /  alloy plumbing','626975',.83,.263,'metal')
    mat('whitecer','47  /  uncoated ceramic','afa99e',.06,.670,'tile')
    mat('protect','48  /  lifting guide coating','363a41',.42,.5,'metal')
    mat('hsr','49  /  blast shield','8d8781',.797,.38,'alloy')
    mat('inner','50  /  vessel interior','92979d',.74,.379,'alloy')
    mat('lid','51  /  dull steel covers','b6b8b8',.80,.38,'alloy')
    mat('safety','53  /  red cable jacket','e24512',.091,.435,'heat')
    mat('avocado','54  /  controller finish','9caa87',.49,.39,'metal')
    mat('ceramalloy','55  /  nozzle • tempered','657573',.73,.432,'bell')
    mat('weave','56  /  woven felt','e3ded3',.0,.84,'feltmat')
    mat('porous','57  /  silica core','d5cec0',.02,.802,'ceramic')
    mat('char','58  /  black ablator','333134',.035,.746,'char')
    mat('section','59  /  section • satin interior','717f90',.669,.49,'metal')
    mat('section2','60  /  section • cool interior','76889a',.674,.48,'metal')
    mat('cavity','52  /  recessed bore','07080a',.05,.95)
    b=next(n for n in M['cavity'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Specular IOR Level'].default_value=0.0
