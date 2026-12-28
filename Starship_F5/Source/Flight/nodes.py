"""Small construction helpers shared by the sky, plumes and plasma ribbons."""
import bpy, math
from collections import defaultdict
from mathutils import Vector

class Graph:
    def __init__(self,owner):
        if owner.node_tree is None:owner.use_nodes=True
        self.nt=owner.node_tree
        self.nt.nodes.clear()
        self.desc=''
    def tag(self,s):self.desc=s
    def n(self,k,label=''):
        ob=self.nt.nodes.new('ShaderNode'+k)
        ob.label=label or self.desc
        return ob
    def feed(self,ob,i,s):
        inp=ob.inputs[i]
        if hasattr(s,'node'):self.nt.links.new(s,inp)
        elif s is not None:inp.default_value=s
        return ob
    def m(self,typ,a,b=None,c=None,clip=False):
        n=self.n('Math');n.operation=typ;n.use_clamp=clip
        for i,x in enumerate((a,b,c)):
            if x is not None:self.feed(n,i,x)
        return n.outputs[0]
    def mul(self,a,b):return self.m('MULTIPLY',a,b)
    def add(self,a,b):return self.m('ADD',a,b)
    def sub(self,a,b):return self.m('SUBTRACT',a,b)
    def inv(self,x):return self.sub(1,x)
    def mix(self,a,b,f):return self.m('MULTIPLY_ADD',self.sub(b,a),f,a)
    def pow(self,a,p):return self.m('POWER',a,p)
    def mad(self,a,x,b,clip=False):return self.m('MULTIPLY_ADD',a,x,b,clip)
    def pos(self,x):return self.m('MAXIMUM',x,0)
    def ramp(self,x,a=0.,b=1.):return self.mad(x,1./(b-a),-a/(b-a),True)
    def v(self,typ,a,b=None):
        n=self.n('VectorMath');n.operation=typ
        self.feed(n,0,a)
        if b is not None:self.feed(n,'Scale' if typ=='SCALE' else 1,b)
        return n.outputs[1 if typ in ('DOT_PRODUCT','LENGTH','DISTANCE') else 0]
    def scale(self,a,k):return self.v('SCALE',a,k)
    def off(self,a,b):return self.v('ADD',a,b)
    def dif(self,a,b):return self.v('SUBTRACT',a,b)
    def prod(self,a,b):return self.v('MULTIPLY',a,b)
    def dot(self,a,b):return self.v('DOT_PRODUCT',a,b)
    def blend(self,a,b,x):return self.off(a,self.scale(self.dif(b,a),x))
    def xyz(self,x,y,z):
        n=self.n('CombineXYZ')
        for i,v in enumerate((x,y,z)):self.feed(n,i,v)
        return n.outputs[0]
    def components(self,p):return tuple(self.feed(self.n('SeparateXYZ'),0,p).outputs)
    def noise(self,p,scale=1.,detail=3.,rough=.6,dist=0.,color=False):
        n=self.n('TexNoise');n.noise_dimensions='3D'
        self.feed(n,'Vector',p)
        for k,x in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)]:self.feed(n,k,x)
        return n.outputs[1 if color else 0]
    def fresnel(self,blend=.5):
        return self.feed(self.n('LayerWeight'),'Blend',blend).outputs['Facing']
    def texture(self,img,uv):
        ob=self.n('TexImage',img.name)
        ob.image=img;ob.extension='EXTEND';ob.interpolation='Linear'
        self.feed(ob,'Vector',uv)
        return ob.outputs[0]
    def value(self,prop,init,animate=None):
        ob=self.n('Value',prop);ob.name=prop
        val=ob.outputs[0];val.default_value=init
        if animate:
            for f,k in animate:
                val.default_value=k;val.keyframe_insert(data_path='default_value',frame=f)
        return val
    def layout(self):
        nodes=self.nt.nodes
        src=defaultdict(list);dst=defaultdict(list)
        for l in self.nt.links:
            src[l.to_node].append(l.from_node);dst[l.from_node].append(l.to_node)
        rank={}
        def r(n):
            if n not in rank:rank[n]=max((r(x)+1 for x in dst[n]),default=0)
            return rank[n]
        cols=defaultdict(list)
        for n in nodes:cols[r(n)].append(n)
        for j,group in sorted(cols.items()):
            def centre(n):
                l=dst[n]
                return sum(a.location.y for a in l)/max(1,len(l))
            group.sort(key=centre,reverse=True)
            hs=[{'ShaderNodeTexNoise':488,'ShaderNodeTexImage':365,'ShaderNodeTexCoord':275,
                 'ShaderNodeVectorMath':290,'ShaderNodeNewGeometry':368,'ShaderNodeLightPath':420,
                 'ShaderNodeTexVoronoi':550,'ShaderNodeValToRGB':318}.get(n.bl_idname,217) for n in group]
            y=.5*sum(hs)
            for n,step in zip(group,hs):
                n.width=196;n.location=(-283*j,y);y-=step
