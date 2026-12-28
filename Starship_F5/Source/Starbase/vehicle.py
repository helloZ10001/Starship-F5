"""The launch/tower studies use an embedded copy of the master at its rest pose.
B12 shares actual mesh data across the two scenes. Only transforms and optional
object material overrides are local to the return scene.
"""
from yard import *

def master(scene,preview=False):
    c=collection('01   /   Flight 5    整箭',scene.collection,4)
    base=anchor('Stack   /   Datum   •   +18.729 m',c,loc=Z*GROUND,size=2.)
    if not preview:
        with bpy.data.libraries.load(str(TOP/'Starship_F5.blend'),link=False) as (source,destination):
            destination.collections=[n for n in source.collections if n.startswith(('S30  /','B12  /','HSR  /'))]
        assert len(destination.collections)==3
        for a in destination.collections:c.children.link(a)
    else:
        # Draw the same model with its lightweight tessellation in memory for drafts.
        import finishes,booster,ship,raptors,interior,interstage
        mode=g.WEB
        finishes.make()
        g.WEB=True
        poses=[]
        def stage(name,role,dz):
            cc=collection(name+'  /  Draft',c,5)
            node=anchor(name,cc,base,loc=Z*dz)
            node['component']=role
            return cc,node
        sh,s=stage('S30','ship',71);sep,h=stage('HSR','ring',69)
        bo,b=stage('B12','booster',0)
        ship.build(sh,s,poses);raptors.engines(collection('S6  /  Raptor',sh,2),s,True)
        interstage.build(sep,h)
        booster.build(bo,b,poses);raptors.engines(collection('B7  /  Raptor',bo,2),b,False)
        interior.build(sh,s,bo,b)
        g.WEB=mode
    nodes=list(c.all_objects)
    assert all(nodes), 'Failed to import source collections'
    for ob in nodes:
        if ob.animation_data:ob.animation_data_clear()
        part=ob.get('component','')
        if part in ('ship','booster','ring'):
            ob.parent=base;ob.matrix_parent_inverse.identity()
            ob.location=Z*{'ship':71,'ring':69,'booster':0}[part]
        if part=='grid':ob.rotation_euler.x=0.
        if part=='flap':ob.rotation_euler.z=0.
        if ob.get('interior'):ob.hide_render=True
    assert len(base.children)==3,[o.name for o in base.children]
    bc=next(q for q in c.children if q.name.startswith('B12  /'))
    assert len([o for o in bc.all_objects if o.get('bell')=='Sea level'])==33
    mark('S30, HSR and B12 in launch pose')
    return bc

def streaks(origin):
    """A single field shared by the brushed metal, welds and pipe skins."""
    nt=bpy.data.node_groups.new('Flight 5   /   B12   •   Return stains','ShaderNodeTree')
    nt.interface.new_socket(name='Amount',in_out='OUTPUT',socket_type='NodeSocketFloat')
    link=nt.links.new
    def node(kind,pos):
        v=nt.nodes.new('ShaderNode'+kind);v.location=pos;return v
    def op(kind,a,b,x,y,t=False):
        n=node('Math',(x,y));n.operation=kind;n.use_clamp=t
        for i,value in enumerate([a,b]):
            if isinstance(value,(int,float)):n.inputs[i].default_value=value
            else:link(value,n.inputs[i])
        return n.outputs[0]
    v=node('TexCoord',(-1820,90));v.object=origin
    v.label='Metres from booster engine datum'
    pt=v.outputs['Object']
    def noise(a,q,r,y):
        w=node('VectorMath',(-1570,y));w.operation='MULTIPLY'
        w.inputs[1].default_value=(a,q,r);link(pt,w.inputs[0])
        n=node('TexNoise',(-1360,y));n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=4.8;n.inputs['Roughness'].default_value=.665
        link(w.outputs[0],n.inputs['Vector']);return n.outputs[0]
    broad=noise(.416,.416,.211,400)
    streak=noise(2.01,2.01,.152,-54)
    scratches=noise(12.35,12.35,.56,-507)
    s=node('SeparateXYZ',(-1530,683));link(pt,s.inputs[0])
    z=op('MULTIPLY',s.outputs['Z'],1/69.,-1330,674)
    field=op('ADD',z,op('MULTIPLY',op('SUBTRACT',broad,.47,-1072,454),.093,-861,452),-633,674)
    ramp=node('ValToRGB',(-371,689));ramp.width=336
    link(field,ramp.inputs['Fac'])
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for j,(h,f) in enumerate([(0,.83),(2.6,.71),(5.46,.47),(8.2,.31),(10.1,.38),(16.,.166),
             (26.,.076),(37.4,.147),(44.2,.089),(58.3,.085),(62.8,.165),(67.33,.246),(69.,.23)]):
        e=ramp.color_ramp.elements.new(h/69) if j else ramp.color_ramp.elements[0]
        e.color=(f,f,f,1.)
    scar=op('ADD',op('MULTIPLY',broad,1.26,-1057,269),op('MULTIPLY',streak,1.78,-836,78),-614,187)
    wear=op('ADD',scar,op('MULTIPLY',scratches,.64,-1032,-275),-399,80)
    amt=op('MULTIPLY',ramp.outputs['Color'],op('SUBTRACT',wear,.829,-153,41),103,397)
    hard=op('SUBTRACT',op('MULTIPLY',wear,1.813,78,-181),3.928,321,-158,True)
    final=op('ADD',amt,op('MULTIPLY',hard,.457,522,-138),729,359,True)
    output=nt.nodes.new('NodeGroupOutput');output.location=(977,352)
    link(final,output.inputs['Amount'])
    return nt

def burn(original,group):
    m=original.copy();m.name='Return   /   '+original.name
    m.diffuse_color=tuple(float(x*.79) for x in original.diffuse_color[:3])+(1.,)
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    n=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
    x,y=n.location
    layer=nodes.new('ShaderNodeGroup');layer.node_tree=group
    layer.location=(x-253,y+414);layer.width=236;layer.label='B12   /   Return stains'
    n.location=(x+567,y)
    for m1 in [b for b in nodes if b.type=='OUTPUT_MATERIAL']:m1.location.x+=587
    def socket(name,target):
        source=n.inputs[name]
        if source.is_linked:link(source.links[0].from_socket,target)
        else:target.default_value=source.default_value
    fac=layer.outputs[0]
    mix=nodes.new('ShaderNodeMixRGB');mix.location=(x+268,y+144)
    link(fac,mix.inputs[0]);socket('Base Color',mix.inputs[1])
    mix.inputs[2].default_value=tone('251f1d')
    link(mix.outputs[0],n.inputs['Base Color'])
    for i,(name,impact) in enumerate((('Roughness',.387),('Metallic',-.577))):
        adj=nodes.new('ShaderNodeMath');adj.operation='MULTIPLY_ADD';adj.use_clamp=True
        adj.location=(x+283,y-164-i*216)
        link(fac,adj.inputs[0]);adj.inputs[1].default_value=impact;socket(name,adj.inputs[2])
        link(adj.outputs[0],n.inputs[name])
    return m

def separate(scene,bc,stains=True):
    c=collection('01   /   Super Heavy    返场',scene.collection,4)
    origin=anchor('B12   /   Approach datum',c,size=1.566)
    mirror={}
    def duplicate(old,cc):
        for ob in list(old.objects):
            cp=ob.copy();cp.name='R • '+ob.name
            cc.objects.link(cp);mirror[ob]=cp
        for q in list(old.children):
            sub=collection('R • '+q.name,cc)
            sub.color_tag=q.color_tag
            duplicate(q,sub)
    duplicate(bc,c)
    root=next(ob for ob in mirror if ob.get('component')=='booster')
    for a,b in mirror.items():b.parent=mirror[a.parent] if a!=root else origin
    if stains:
        field=streaks(origin);coatings={}
        for a,b in mirror.items():
            if b.type!='MESH' or not a.name.startswith(('B01','B02','B2','B3','B4','B5','B6','B7','B8','B9','BF')):continue
            for slot in b.material_slots:
                m=slot.material
                if not m or m.name[:2] not in '01 02 03 04 05 06 07 08 09 10 11 12 13 14'.split():continue
                if m not in coatings:coatings[m]=burn(m,field)
                slot.link='OBJECT';slot.material=coatings[m]
        mark('Flight patina   /   %d local shader overrides'%len(coatings))
    assert len([o for o in c.all_objects if o.get('bell')=='Sea level'])==33
    mark('Linked B12 for catch   /   %d objects'%len(mirror))
    return origin
