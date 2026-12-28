"""Optional articulated alignment lines for the exploded scenes.
Both ends have relative shape keys and follow the two actual display motions.
The dashes are curves in space, not picture overlays or rocket hardware.
"""
from math import cos,sin,radians
import bpy
from mathutils import Vector
from geometry import collection,object_at
from plan import amount,interval,END

def instructions(d):
    gs=d['groups']
    k=d['n']
    links=[]
    def vector(j):
        if isinstance(j,tuple):
            i,n=j
            g=gs[i-1]
            return [*g['carriers'][n]['delta'],g['delay']]
        if j==0:return [0.,0.,0.,0]
        g=gs[j-1]
        return [*g['move'],g['delay']]
    def link(p,a,b):
        links.append([list(p),vector(a),vector(b)])
    def chain(p,indices):
        for a,b in zip(indices,indices[1:]):link(p,a,b)
    if k in (1,2):
        chain((0,0,1.26 if k==2 else .99),[3,1,2])
        chain((0,0,2.77 if k==2 else 1.97),[5,6,4,7,8])
        link((0,0,2.37 if k==2 else 1.58),1,4)
    elif k in (3,4):
        r=4.24 if k==3 else 4.44
        q=radians(d['angle'][0])
        z=1.67 if k==3 else 1.31
        tier=3 if k==3 else 4
        for j in range(1,tier):link((0,0,z),j,j+1)
        for sign in (-1,1):
            chain((sign*cos(q)*r,sign*sin(q)*r,z),range(tier,tier+4))
        for n,carrier in enumerate(gs[tier-2]['carriers']):
            if k==4 and n%5!=0:continue
            x,y,_=carrier['pivot']
            link((x,y,z),(tier-1,n),tier)
    elif k in (5,6):
        aft=k==6
        h=12.1 if aft else 6.24
        for x,t in ((-1.28,.22),(-1.05,.76)):
            chain((x if aft else x+.16*t*h,0,h*t),[1,2,3,4])
        for t in (.28,.81):
            chain((0 if aft else .16*t*h,0,h*t),[3,5,6,7])
        link((0 if aft else .16*h,0,h),5,8)
    elif k==7:
        for i,carrier in enumerate(gs[0]['carriers']):
            x,y,z=carrier['pivot']
            link((x,y,z),(1,i),(2,i))
            link((x,y,z),(2,i),3)
        chain((0,0,.45),[4,5,6,8])
        for sign in (-1,1):
            link((sign*3.,0,.49),5,6)
            link((sign*3.,0,.49),6,7)
            link((sign*3.,0,.49),7,8)
    elif k==8:
        for az in (-33,88,207):
            q=radians(az)
            p=(sin(q)*3.95,-cos(q)*3.95,.57)
            chain(p,[1,2,3,4,5,6,7])
    return links

def cubic(keys):
    a=keys.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    pts=c.keyframe_points
                    for i,k in enumerate(pts):
                        x,y=k.co
                        dx=x-pts[i-1].co.x if i else 3.
                        dy=pts[i+1].co.x-x if i+1<len(pts) else 3.
                        k.interpolation='BEZIER'
                        k.handle_left_type=k.handle_right_type='FREE'
                        k.handle_left=(x-dx/3.,y)
                        k.handle_right=(x+dy/3.,y)
                    c.update()

def ink():
    name='Guides   /   amber'
    if name in bpy.data.materials:return bpy.data.materials[name]
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(.76,.355,.103,1.)
    tree=mat.node_tree
    tree.nodes.clear()
    src=tree.nodes.new('ShaderNodeEmission')
    src.inputs['Color'].default_value=(.79,.418,.159,1.)
    src.inputs['Strength'].default_value=1.21
    dst=tree.nodes.new('ShaderNodeOutputMaterial')
    dst.location.x=270
    tree.links.new(src.outputs[0],dst.inputs[0])
    return mat

def draw(sc,d):
    links=d['guides']=instructions(d)
    c=collection(d['code']+'  /  81  对位虚线',sc.collection,2)
    c['guides']=True
    span=d['framing'][-1][3]
    for j,(contact,a,b) in enumerate(links):
        u,v=Vector(a[:3]),Vector(b[:3])
        length=(v-u).length
        if length<.0001:continue
        name=d['code']+'  /  Guide  %02d'%(j+1)
        data=bpy.data.curves.new(name,'CURVE')
        data.dimensions='3D'
        data.bevel_depth=span*.00050
        data.bevel_resolution=1
        data.use_fill_caps=True
        data.materials.append(ink())
        steps=max(4,round(length/(.0127*span)))
        fractions=[]
        for i in range(steps):
            line=data.splines.new('POLY')
            line.points.add(1)
            for m,t in enumerate((.22,.78)):
                f=(i+t)/steps
                line.points[m].co=(0.,0.,0.,1.)
                fractions.append(f)
        obj=object_at(name,data,c,loc=Vector(contact))
        obj.hide_select=True
        obj.visible_glossy=False
        obj.visible_diffuse=False
        obj.visible_shadow=False
        obj['link_no']=j+1
        obj.shape_key_add(name='Rest',from_mix=False)
        for is_end,side in enumerate((a,b)):
            delta=Vector(side[:3])
            if delta.length<.00001:continue
            key=obj.shape_key_add(name='End' if is_end else 'Start',from_mix=False)
            assert len(key.data)==len(fractions)
            for k,f in enumerate(fractions):
                key.data[k].co=delta*(f if is_end else 1.-f)
            delay=side[3]
            lo,hi=interval(delay)
            for frame in (1,lo,hi,301-hi,301-lo,END):
                key.value=amount(frame,delay)
                key.keyframe_insert('value',frame=frame,group='Alignment')
        cubic(data.shape_keys)
        assert all(abs(v)<100 for v in obj.location)
