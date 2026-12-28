"""Derive a printable set of closed miniatures from this Flight 5 project.
Run with CPython, numpy and manifold3d. The GLB beside the main scene supplies
actual tile boundaries. No launcher hardware or printing code is generated.
"""
from common import *
import superheavy as booster
import joints,starship as ship,stand
from meshes import translation as T, rotation as Q, coordinates, apply, save_stl, read_stl, solids_out
from itertools import combinations
import argparse,csv,json

NAME={
  1:'01_B12_lower', 2:'02_B12_upper', 3:'03_Interstage',
  4:'04_S30_aft', 5:'05_S30_nose', 6:'06_Grid_fin',
  7:'07_Aft_L',8:'08_Aft_R',9:'09_Fore_L',10:'10_Fore_R',11:'11_Display_base',
  12:'Test_A_Pegs',13:'Test_B_Sockets',14:'Test_C_Flap'}
LABEL=['','助推器下段','助推器上段','热分离环','飞船下段','飞船上段','栅格舵',
       '左后襟翼','右后襟翼','左前襟翼','右前襟翼','底座','试配插销','试配插座','试配翼根']
BED={
    'Plates/A_Booster.3mf':[(1,47,52),(2,131,52),(3,46,129),
                            (6,103,116),(6,140,116),(6,103,145),(6,140,145)],
    'Plates/B_Ship.3mf':[(4,47,51),(5,132,51),(7,32,128),(8,70,128),(9,110,128),(10,148,128)],
    'Plates/C_Base.3mf':[(11,90,90)],
    'Test_fit/Test_fit.3mf':[(12,65,90),(13,85,90),(6,112,80),(14,112,101)]
}
def models():
    # Local geometry is in print orientation. Poses map STL to the finished
    # stack, before accounting for elevation above the display base.
    yield 1,booster.lower(),[T()]
    yield 2,booster.upper().translate((0,0,-B_SPLIT)),[T(z=float(np.float32(B_SPLIT)))]
    yield 3,joints.interstage(),[T(z=B_HEIGHT)]
    yield 4,ship.aft(),[T(z=S_BASE)]
    yield 5,ship.nose().translate((0,0,-S_SPLIT)),[T(z=S_BASE+float(np.float32(S_SPLIT)))]
    base=booster.fin().translate((0,0,booster.FIN_DEPTH*.5))
    yield 6,base,[Q((a-90)*D,2)@T(booster.SHOULDER,0,PIVOT-booster.FIN_DEPTH*.5) for a in FIN_ANGLES]
    for forward in [False,True]:
        r,z,theta,h,other=ship.station(forward)
        for right in [False,True]:
            sg=1 if right else -1
            m=ship.wing(forward,right)
            if not forward and right:sample=m^box((0,0,6.8),(25,5,9.30))
            if not right:m=m.mirror((1,0,0))
            bed=m.rotate((-90,0,0)).translate((0,0,1.25))
            pose=T(sg*r,0,z+S_BASE)@Q(sg*theta,1)@Q(np.pi/2,0)@T(z=-1.25)
            yield 7+2*forward+right,bed,[pose]
    yield 11,stand.stand(),[T(z=-float(np.float32(stand.SEAT)))]
    yield 12,joints.test_keys(),[T()]
    height=float(np.float32(2.8))
    yield 13,joints.test_coupon(),[T(z=height)]
    yield 14,sample.rotate((-90,0,0)).translate((0,0,1.25)),[
        T(7.29,4.36-.125,height+5.2-6.8)@Q(np.pi/2,0)@T(z=-1.25)]

def path_for(i):
    return ('STL/' if i<12 else 'Test_fit/')+NAME[i]+'.stl'

def output_plate(file,out,geometry,parts):
    placements=[];bounds=[]
    for i,x,y in parts:
        p=geometry[NAME[i]][0].astype(float)
        lo=p.min(axis=0);hi=p.max(axis=0);span=hi-lo
        dx,dy=[x,y]-(lo[:2]+hi[:2])*.5
        pose=T(dx,dy)
        v=(apply(pose,lo),apply(pose,hi))
        assert abs(v[0][2])<1e-5 and min(v[0][:2])>=3 and max(v[1])<=180,(NAME[i],v)
        for a,b in bounds:
            assert np.max(np.maximum(v[0][:2]-b[:2],a[:2]-v[1][:2]))>=4.,file
        bounds.append(v)
        placements.append((NAME[i],pose))
    solids_out(out/file,'Flight 5 | '+Path(file).stem,geometry,placements)
    return placements

def test_world(solids,layout):
    dims=[]
    for key in ('Assembly_1-200.3mf','Fit'):
        world=[]
        for name,pose in layout[key]:
            m=solids[name].transform(np.ascontiguousarray(pose[:3]))
            a=np.array(m.bounding_box()).reshape(2,3)
            if key!='Fit':dims.append(a)
            world.append((name,m,a))
        for (k1,a,bb1),(k2,b,bb2) in combinations(world,2):
            if np.any(bb1[0]>bb2[1]+.001) or np.any(bb1[1]<bb2[0]-.001):continue
            common=a^b
            assert common.status()==mf.Error.NoError
            vol=abs(common.volume())
            gap=a.min_gap(b,.5)
            say('Fit',k1,'/',k2,'overlap %.6f  gap %.6f'%(vol,gap))
            assert vol<.00001,(k1,k2,vol)
            if k1=='Test_B_Sockets' and k2 in ('Test_C_Flap','06_Grid_fin'):
                assert .218<=gap<=.222,(k1,k2,gap)
            if k2[:2] in ('06','07','08','09','10') and k1[:2] in ('02','04','05'):
                assert .218<=gap<=.222,(k1,k2,gap)
        if key!='Fit':
            assert len(world)==14
            bb=np.array(dims)
            say('Final envelope',np.round(bb[:,1].max(axis=0)-bb[:,0].min(axis=0),4))
            assert abs(bb[:,1,2].max()-(605.+stand.SEAT))<.0002
            assert abs(bb[:,0,2].min())<.0002

def recover(p,f):
    return M(mf.Mesh64(np.ascontiguousarray(p,dtype='d'),np.ascontiguousarray(f,dtype='u8')))

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--out',type=Path,default=TOP/'Desktop_1-200')
    args.add_argument('--stl-only',action='store_true')
    opt=args.parse_args()
    out=opt.out.resolve()
    stack='Assembly_1-200.3mf'
    geometry={};solids={};layout={stack:[],'Fit':[]}
    labels=[['零件','名称','用量','X / mm','Y / mm','Z / mm','实体体积 / cm³','三角面','通孔数','打印板']]
    for i,part,poses in models():
        name=NAME[i]
        part=assert_solid(part,name)
        # Quantization can make a thin, positive-area steel triangle collinear.
        # Allow the kernel to flip its diagonal in the actual output precision.
        def stored(points):
            p=points.astype('<f4')
            p[np.abs(p[:,2])<1.e-5,2]=0.
            return p.astype('d')
        stream=part.warp_batch(stored).remove_degenerates()
        p,f=coordinates(stream)
        assert p[:,2].min()==0.,(name,p[:,2].min())
        vol,area=save_stl(out/path_for(i),p,f)
        # Repeat all topology checks on the serialized float32 file.
        p,f=read_stl(out/path_for(i))
        m=assert_solid(recover(p,f),'STL '+name)
        assert abs(part.volume()-m.volume())<1.e-5*m.volume()
        assert m.genus()==part.genus()=={6:84,3:144}.get(i,0),(name,m.genus(),part.genus())
        dims=p.max(axis=0)-p.min(axis=0)
        board=next(k for k,parts in BED.items() if any(t[0]==i for t in parts))
        labels.append([name,LABEL[i],len(poses),*('%.3f'%v for v in dims),'%.3f'%(vol*.001),len(f),m.genus(),Path(board).stem])
        geometry[name]=(p,f)
        solids[name]=m
        for pose in poses:
            if i<12:layout[stack].append((name,T(z=float(np.float32(stand.SEAT)))@pose))
            else:layout['Fit'].append((name,pose))
    layout['Fit'].append((NAME[6],T(6.12,-3.7,float(np.float32(2.8))+5.2-booster.FIN_DEPTH/2)))
    test_world(solids,layout)
    if opt.stl_only:return
    solids_out(out/stack,'Flight 5 | Assembly reference only',geometry,layout[stack])
    for file,parts in BED.items():layout[file]=output_plate(file,out,geometry,parts)
    with (out/'Parts.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp).writerows(labels)
    data={'scale':200,'unit':'mm','parts':{NAME[i]:path_for(i) for i in NAME},
        'positions':{key:[[name,pose.tolist()] for name,pose in values] for key,values in layout.items()}}
    (out/'Layout.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    say('Done',out)
if __name__=='__main__':main()
