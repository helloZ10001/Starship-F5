"""Recover normalized screen positions from the saved assembly's actual animated controls.
Use a fresh, empty, background Blender instance. The source .blend is read only.
"""
from pathlib import Path
import re,sys,bpy,json,argparse
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(src))
from bpy_extras.object_utils import world_to_camera_view
import film,thermal_sample as tps
from geometry import V,Z

def load_controls(sc):
    with bpy.data.libraries.load(str(src.parent/'Starship_F5.blend'),link=False) as (names,dest):
        dest.objects=[n for n in names.objects if n in {'Ceramic   00','S30','B12','HSR'} or
                      n.startswith('Sample  /  ') or re.fullmatch(r'B12  /  R-\d\d',n)]
    for ob in dest.objects:
        while ob and ob.name not in sc.objects:
            assert ob.type=='EMPTY',ob
            sc.collection.objects.link(ob)
            ob=ob.parent
    layers={o['layer']:o for o in sc.objects if o.get('component')=='layer'}
    engines={o['engine_index']:o for o in sc.objects if o.get('component')=='engine'}
    assert len(engines)==33 and len(layers)==4,(len(engines),list(layers))
    return layers,[engines[i+1] for i in range(33)]

def record(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.resolution_x=3840;sc.render.resolution_y=2160
    layers,engines=load_controls(sc)
    tile=sc.objects['Ceramic   00']
    data=bpy.data.cameras.new('Projection')
    data.sensor_width=36;data.sensor_fit='HORIZONTAL'
    camera=bpy.data.objects.new('Projection',data)
    sc.collection.objects.link(camera)
    sc.camera=camera
    def view(v):
        u=world_to_camera_view(sc,camera,v)
        assert u.z>0.
        return round(u.x,7),round(1.-u.y,7)
    def place(o,x=0,y=0,z=0):
        return view(o.matrix_world@V((x,y,z)))
    def edge(layer,z):
        # Keep the same front-left corner throughout the shot. A screen-space
        # extremum can jump to a different vertex and pass behind the tiles.
        x,y=tps.outline()[2]
        return place(layers[layer],x+.009,y+.007,z)
    tracks={}
    for i,cut,title,mask,u,pose in film.frames([1,3,6,7,11,16,19]):
        film.position(camera,film.follow(sc,sc,u,mask,pose))
        bpy.context.view_layer.update()
        if cut==6:
            data={id:edge(id,z) for id,z in [('felt',.004),('steel',-.004),('char',.0025),('tile',.024)]}
            data['centre']=place(tile,0,0,.022)
        elif cut==7:
            data={'slots':[view(tile.matrix_world@(pos+Z*.005)) for pos in tps.PINS]}
        elif cut==16:
            data={'jets':[place(o) for o in engines]}
        elif cut==11:
            data={n:place(sc.objects[n],0,0,z) for n,z in [('HSR',1.),('B12',67.5),('S30',1.2)]}
        elif cut==3:
            data={'nose':place(sc.objects['S30'],0,0,49.)}
        else:
            data={'heel':place(sc.objects['B12']),'nose':place(sc.objects['S30'],0,0,50.),
                  'union':place(sc.objects['HSR'],0,0,2.),'ring':place(sc.objects['HSR'])}
        tracks[i]=data
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(tracks,separators=(',',':')),encoding='utf-8')
    print('Projection records',len(tracks),out)

if __name__=='__main__':
    assert bpy.app.background
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    record(p.parse_args(sys.argv[sys.argv.index('--')+1:]).out)
