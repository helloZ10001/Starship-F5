"""Independent longitudinal exhibit. Clipped copies never edit the flight scene."""
import bpy,bmesh
from geometry import *
import studio,shell,tiles

SCENE='08   •   Section   /   纵向剖视'
SHOTS=[
 ('37_Section',(0,0,60.5),(179,0),140,5480,2450,73,0,1),
 ('38_Nose_section',(0,0,113.31),(174,5),26.85,4440,2880,63,0,1),
 ('39_Tank_section',(0,0,43.7),(164,12),19.75,4024,2856,22,33,1),
 ('40_Aft_section',(0,0,5.43),(165,-14),19.4,4240,3168,12,34,1)
]
def half_skin(c,p,ship):
    z0=0
    k='S30' if ship else 'B12'
    courses=shell.SHIP_BREAKS if ship else shell.BOOST_BREAKS
    dims=((5.52,-2.01),(16.46,2.37),(25.62,2.24)) if ship else ((5.53,-2.10),(41.55,2.55),(65.34,2.34))
    skin=Mesh();leading=Mesh();detail=Mesh('titan')
    pi2=pi*.50
    # Display the cut lip in a warm metal finish to distinguish it from a weld.
    def lining(prof,mat,trim='gold',th=.063,n=96):
        loops=[]
        for i,(r,z) in enumerate(prof):
            loops.append([C(pi2-2*pi2*j/n,r,z) for j in range(n+1)])
        skin.loft(loops,mat,True,caps=False,closed=False)
        for s in [-1,1]:
            for (r,a),(r1,b) in zip(prof,prof[1:]):
                p1=V((r*s,0,a));p2=V((r1*s,0,b))
                if (p1-p2).length<.0001:continue
                leading.beam(p1,p2,th,th*.72,Y,trim)
    for i,(a,b) in enumerate(zip(courses,courses[1:])):
        lining([(4.46,a),(4.46,b)],'section' if i%3 else 'section2')
        skin.arc(-pi2,pi2,4.382,4.467,a-.022,a+.022,'rib',104)
        skin.arc(-pi2,pi2,4.425,4.513,b-.015,b+.014,'weld',104)
    top=courses[-1]
    for i in range(48):
        a=(i+.5)*pi/48-pi2
        detail.rbox(a,4.435,.5*(top+courses[0]),(.081,.045,top-courses[0]),'rib')
    if ship:
        pts=[tiles.surf(tiles.START+u*(tiles.LIMIT-.01-tiles.START)/92)[:2] for u in range(93)]
        lining(pts,'section','gold',.059)
        for h in [36.61,38.27,40.73,42.1,44.24,46.08,47.70]:
            r=tiles.radius(h)
            detail.arc(-pi2,pi2,r-.17,r-.02,h-.04,h+.04,'ring',96)
        for j in range(20):
            a=pi*((j+.5)/20-.5)
            detail.bent([C(a,max(.02,r-.077),z) for r,z in pts[:80]],.024,'rib',8)
    else:
        # Keep the two narrow sections of the casing that carry the exposed racks.
        for sign in (-1,1):
            lo,hi=sorted([sign*pi2,sign*D*143.5])
            skin.arc(lo,hi,4.457,4.50,3.009,24.923,'section2',66)
            for z in [h for h in courses if 3.01<h<24.92]:
                detail.arc(lo,hi,4.481,4.525,z-.031,z+.031,'ring',64)
                detail.arc(lo,hi,4.413,4.467,z-.029,z+.029,'rib',64)
            leading.arc(lo,hi,4.432,4.503,24.90,24.953,'gold',56)
            leading.rbox(sign*D*143.5,4.469,13.984,(.101,.065,21.91),'gold')
            for i in range(12):
                z=4.47+i*1.76
                a=sign*D*135
                detail.arc(a-.101,a+.101,4.48,4.653,z-.061,z+.061,'rib',16)
            for j in range(10):
                a=sign*D*(92.45+3.36*j)
                detail.rbox(a,4.506,13.98,(.021,.031,21.93),'titan')
    for i,(z,d) in enumerate(dims):
        t=pi*.5-asin(.50/4.47)
        prof=[(4.47*cos(a*t/33),z+d*sin(a*t/33)) for a in range(34)]
        if d>0:prof.reverse()
        lining(prof,'titan' if i==1 else 'inner','gold',.091)
        h=z+d*sqrt(1-(.5/4.47)**2)
        detail.ring(.18,.584,h-.062,h+.062,'ring',72)
        for j in range(11):
            a=(j/10-.5)*pi
            detail.bent([C(a,r,b-.019) for r,b in prof],.014,'weld',8)
        for j in (11,23):
            r,b=prof[j]
            detail.arc(-pi2,pi2,r-.033,r+.031,b-.024,b+.023,'ring',96)
    skin.finish(k+'  /  Cut shell & bulkheads',c,p)
    leading.finish(k+'  /  Section edges • contrast finish',c,p)
    detail.finish(k+'  /  Inner hoops, gaskets & stiffening',c,p)

def copy_part(ob,c,parent,cut=False):
    mx=ob.matrix_world.copy()
    if cut:
        yy=[(mx@V(pt)).y for pt in ob.bound_box]
        if min(yy)>.004:return
        cut=max(yy)>.004
    new=ob.copy()
    new.name='CUT   '+ob.name
    if cut:
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                dist=.00001,plane_co=mx.inverted()@(Y*.004),plane_no=mx.to_3x3().transposed()@Y,
                clear_inner=False,clear_outer=True)
            if not bm.faces:
                bpy.data.objects.remove(new,do_unlink=True);return
            mesh=bpy.data.meshes.new(new.name)
            for mat in ob.data.materials:mesh.materials.append(mat)
            bm.to_mesh(mesh);mesh.update()
            new.data=mesh
            assert not mesh.validate(verbose=False),mesh.name
        finally:bm.free()
    c.objects.link(new)
    new.parent=parent
    new.matrix_basis=parent.matrix_world.inverted_safe()@mx
    new.matrix_parent_inverse=Matrix.Identity(4)
    new.animation_data_clear()

def section(src):
    src.frame_set(1)
    bpy.context.view_layer.update()
    sc=bpy.data.scenes.new(SCENE)
    studio.configure(sc);sc.world=src.world
    sc.render.filepath='//Views/Section.png'
    sc.frame_end=1;sc.cycles.device=src.cycles.device
    sc.view_settings.exposure=-.28
    sc['Display purpose']='Illustrative cutaway. 暖色剖切边缘和内部结构用于说明空间关系。'
    sc['Source scene']=src.name
    for name in ['S30','HSR','B12']:
        stage=src.objects[name];top=collection('SECTION   '+name,sc.collection,4 if name=='S30' else 3)
        root=anchor('Cut   '+name,top,loc=(0,0,0))
        # Keep cut copy locations in world coordinates. Geometry remains linked
        # to originals where an assembly does not intersect the section plane.
        local=anchor('Profile   '+name,top,root,stage.location)
        if name!='HSR':half_skin(top,local,name=='S30')
        rows={}
        for ob in stage.children_recursive:
            if ob.type!='MESH':continue
            cut=False
            if name=='HSR':group='Interstage'
            elif ob.get('interior'):
                group='Equipment'
                cut=not ob.get('keep_in_section',False)
            elif ob.parent.get('component')=='engine' or ob.name[:2] in ('S6','B6'):
                group='Propulsion'
            elif ob.name.startswith(('B2','B30   Dome','G1','G2','G3','G4')) or ob.parent.get('component')=='grid':
                group='Recovery'
            elif ob.name.startswith('B4'):
                group='Thrust skirt'
                cut=ob.name.startswith(('B40','B41'))
            elif ob.name.startswith(('C1  /','C4  /')):group='Chines'
            elif ob.name.startswith(('C2  /','C3  /')) and ('rack' in ob.name or 'vessels' in ob.name):group='Equipment'
            elif ob.parent.name.startswith(('Flap  /','Bearing  /')):group='Flaps'
            elif ob.name.startswith('S13'):continue
            else:continue
            if group not in rows:rows[group]=collection('CUT '+name+'   '+group,top)
            copy_part(ob,rows[group],root,cut)
    lights=collection('SECTION    /    Cameras & lighting',sc.collection,6)
    studio.lights(sc,lights)
    for ob in tuple(lights.objects):
        ob.name='CUT   '+ob.name;ob.hide_viewport=True
    for i,row in enumerate(SHOTS):
        cam=studio.camera(lights,*row);cam.hide_viewport=True
        if not i:sc.camera=cam;sc.render.resolution_x=row[4];sc.render.resolution_y=row[5]
    mark('Independent cutaway ready')
    return sc
