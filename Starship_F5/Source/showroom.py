"""Secondary Blender scene. These two display engines share the ship's real mesh data."""
import bpy
from geometry import *
import studio

SCENE='06   •   Raptor   /   两型发动机展示'
SHOTS=[
 ('25_Raptor_pair',(0,0,1.731),(4,-5),5.28,4352,3584,0,12.8,1),
 ('26_Raptor_SL',(-1.304,0,1.276),(27,-8),2.66,3192,4224,21,5.7,1),
 ('27_Raptor_Vacuum',(.916,0,1.528),(-32,-16),4.04,3648,4304,-13,6.8,1),
 ('28_Powerhead',(-1.304,-.04,1.982),(-12,14),2.31,3984,2856,11,3.4,1),
 ('46_Raptor_rear',(-1.304,0,1.955),(147,16),2.395,3896,2936,-16,3.66,1),
 ('47_Harness',(-1.39,-.268,2.063),(20,-6),1.067,4040,3040,2,2.03,1)
]
def showroom(src):
    sc=bpy.data.scenes.new(SCENE)
    studio.configure(sc);sc.world=src.world
    sc.render.filepath='//Views/Engines.png'
    sc['About / 说明']='Visual study • 上部机械与管路为展示性推测。与 S30 发动机共享网格，已隐藏隔热裙。'
    sc.frame_end=1
    sc.view_settings.exposure=-.57
    items=[('SL  /  海平面型','R-01',-1.304,8),('RV  /  真空型','RV-04',.773,13)]
    for label,tag,x,a in items:
        c=collection(label,sc.collection,4 if x<0 else 3)
        root=anchor(label,c,loc=(x,0,0),rot=(0,0,a*D),size=.26)
        source=src.objects['S30  /  '+tag]
        root['linked_to']=source.name
        for ob in source.children:
            if 'apron' in ob.name:continue
            instance(ob,label[:2]+'   '+ob.name.split('  /  ')[-1],c,root)
    lights=collection('STUDIO  /  发动机棚灯与相机',sc.collection,6)
    def area(key,loc,w,h,power,tint):
        t=bpy.data.lights.new(key,'AREA')
        t.shape='RECTANGLE';t.size=w;t.size_y=h;t.energy=power;t.color=tint
        lamp=object_at(key,t,lights,loc=loc)
        lamp.rotation_euler=(V(loc)-Z*1.56).to_track_quat('Z','Y').to_euler()
        lamp.hide_viewport=True
    area('RA  /  Soft key',(-3.67,-3.2,4.85),2.42,5.10,483,(1,.935,.82))
    area('RB  /  Cool strip',(4.7,-1.,1.83),1.02,5.54,395,(.63,.80,1.))
    area('RC  /  Upper rim',(1.7,3.61,5.5),2.16,4.36,592,(.83,.93,1.))
    area('RD  /  Lip light',(-1.26,.42,-2.67),3.31,1.64,132,(1.,.79,.61))
    area('RE  /  Fill',(-1.26,-5.37,1.45),.52,4.61,123,(.697,.811,1.))
    cams=[]
    for row in SHOTS:
        cam=studio.camera(lights,*row)
        cam.hide_viewport=True
        cams.append(cam)
    sc.camera=cams[0];sc.render.resolution_x=SHOTS[0][4];sc.render.resolution_y=SHOTS[0][5]
    sc.cycles.device=src.cycles.device
    return sc

def isolate(sc,num):
    for c in sc.collection.children:
        if c.name[:2]=='SL':c.hide_render=num==27
        if c.name[:2]=='RV':c.hide_render=num in [26,28,46,47]
