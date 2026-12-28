"""An optional keyed display base. All lettering is shallow solid geometry."""
from common import *
SEAT=20.4
# Single-stroke geometry, built here so the model has no font dependency.
GLYPH={
'S':[[(6,9),(5,10),(1,10),(0,9),(0,6),(1,5),(5,5),(6,4),(6,1),(5,0),(1,0),(0,1)]],
'T':[[(0,10),(6,10)],[(3,10),(3,0)]],
'A':[[(0,0),(0,6),(2.5,10),(3.5,10),(6,6),(6,0)],[(0,4),(6,4)]],
'R':[[(0,0),(0,10),(5,10),(6,9),(6,6),(5,5),(0,5)],[(2,5),(6,0)]],
'H':[[(0,10),(0,0)],[(6,10),(6,0)],[(0,5),(6,5)]],
'I':[[(3,10),(3,0)]],
'P':[[(0,0),(0,10),(4.8,10),(6,8.8),(6,6.2),(4.8,5),(0,5)]],
'3':[[(0,9),(1,10),(5,10),(6,9),(6,6),(5,5),(2,5),(5,5),(6,4),(6,1),(5,0),(1,0),(0,1)]],
'0':[[(0,1),(0,9),(1,10),(5,10),(6,9),(6,1),(5,0),(1,0),(0,1)]],
'1':[[(1,8),(3,10),(3,0)],[(.8,0),(5.2,0)]],
'2':[[(0,9),(1,10),(5,10),(6,9),(6,6.5),(0,1.5),(0,0),(6,0)]],
'B':[[(0,0),(0,10),(5,10),(6,9),(6,6),(5,5),(0,5)],[(5,5),(6,4),(6,1),(5,0),(0,0)]],
'+':[[(0,5),(6,5)],[(3,8),(3,2)]],
}
def typebar(txt,x,y,scale,advance,weight):
    pieces=[]
    dot=C.circle(weight/2,14)
    for i,ch in enumerate(txt):
        for line in GLYPH[ch]:
            def endpoint(p):return dot.translate((x+advance*i+scale*p[0],y+scale*p[1]))
            for a,b in zip(line,line[1:]):
                pieces.append(C.batch_hull([endpoint(a),endpoint(b)]))
    return C.batch_boolean(pieces,ADD)

def footprint(dx=0):
    return poly([(-62+dx,-69+dx),(62-dx,-69+dx),(75-dx,-56+dx),(75-dx,34-dx),
                 (55-dx,54-dx),(-55+dx,54-dx),(-75+dx,34-dx),(-75+dx,-56+dx)])

def stand():
    # Chamfered plinth, stepped annular scale and an open-top circular seat.
    ground=footprint().extrude(3.26)
    plinth=footprint(1.13).extrude(4.18)
    groove=(footprint(3.72)-footprint(4.39)).extrude(1.22).translate((0,0,3.73))
    marks=[groove,ring(44.10,44.71,3.72,5.6,192),ring(41.2,41.67,3.75,5.8,192)]
    for i in range(72):
        a=i*5
        marks.append(pad(a,42.93,4.21,.48 if i%6 else .78,1.48 if i%6 else 2.22,.88))
    plate=cut(united(ground,plinth),marks)
    sockets=[]
    for x in [-1,1]:
        for y in [-1,1]:
            v=(63.0*x,33.5*y-6.5)
            sockets.append(ring(2.7,3.43,3.64,5.44,32).translate((*v,0)))
    plate=cut(plate,sockets)
    pad_top=shell([(33.42,3.9),(33.42,5.28),(32.52,6.18),(30.86,6.18),(30.57,6.50),
        (30.57,7.41),(29.37,8.39),(27.68,8.39),(27.27,10.43),(26.87,16.64),
        (27.96,17.71),(28.05,18.25),(28.56,18.78),(28.56,19.84),
        (28.14,20.09),(28.14,22.7),(28.43,22.99),(28.43,24.29),(28.03,24.69)],192)
    # Cylindrical bearing at the free ends of the twenty outer nozzle lips.
    seat=shell([(22.54,SEAT),(22.54,23.95),(23.77,25.18)],240)
    raised=[];vents=[]
    for i in range(12):
        a=i*30
        raised.append(rib(a,[(4.16,26,37.12,4.4),(6.71,26,37.12,4.27),
           (11.5,25.87,32.45,3.69),(17.75,25.9,28.24,3.57)]))
        raised.append(pad(a,30.97,10.,5.09,5.66,1.29))
        raised.append(hole(a,0,10.22,33.07,34.37,1.04,20))
        a+=15
        vents.append(face(a,13.,8.68,6.8,1.12,24.84,29.92,24))
        raised.append(face(a,21.53,3.82,2.03,.38,27.26,28.54,12))
    for i in range(36):
        x,y=polar(i*10,25.41)
        raised.append(cyl(.826,24.20,25.07,6,x,y))
    relief=united(axial(rounded(117.,15.04,2.,28).translate((0,-55.36)),4.05,4.88),
        axial(typebar('STARSHIP',-51.5,-58.82,.705,7.42,1.04),4.77,5.70),
        axial(typebar('S30+B12',15.33,-58.16,.542,5.52,.90),4.73,5.56),
        box((9.2,-55.36,5.08),(.88,9.14,.73)))
    return finish(united(plate,cut(united(pad_top,raised),vents,seat),relief),0,SEAT)
