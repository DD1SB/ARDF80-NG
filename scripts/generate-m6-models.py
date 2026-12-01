#!/usr/bin/env python3
"""Build simple, millimetre STEP envelopes for local footprints (stdlib only).
Faceted BREP, not cosmetic manufacturer CAD. Sources/allowances: MILESTONE_6.md.
Model +Y is footprint -Y; +Z is above F.Cu. CC0 original envelope geometry.
"""
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parents[1]
MODELS=ROOT/'hardware/kicad/ardf80-ng.3dshapes'

def box(a,b):
    x,y,z=a;X,Y,Z=b
    v=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    return v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cylinder(r,start,end,axis='z',centre=(0,0),n=48):
    points=[]
    for h in (start,end):
        for i in range(n):
            a=2*math.pi*i/n;u=centre[0]+r*math.cos(a);v=centre[1]+r*math.sin(a)
            points.append((u,v,h) if axis=='z' else (u,h,-v))
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return points,faces

def step(name,solids):
    entities=[]
    def add(s):entities.append(s);return '#'+str(len(entities))
    app=add("APPLICATION_CONTEXT('configuration controlled 3d designs of mechanical parts and assemblies')")
    add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','config_control_design',1994,{app})")
    context=add(f"PRODUCT_CONTEXT('',{app},'mechanical')")
    prod=add(f"PRODUCT('{name}','{name}','M6 conservative envelope',({context}))")
    form=add(f"PRODUCT_DEFINITION_FORMATION('1','',{prod})")
    ctx=add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')")
    definition=add(f"PRODUCT_DEFINITION('design','',{form},{ctx})")
    shape=add(f"PRODUCT_DEFINITION_SHAPE('','',{definition})")
    length=add('(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))')
    angle=add('(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))')
    solidangle=add('(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())')
    uncertainty=add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-6),{length},'distance_accuracy_value','')")
    geom=add(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({uncertainty})) GLOBAL_UNIT_ASSIGNED_CONTEXT(({length},{angle},{solidangle})) REPRESENTATION_CONTEXT('',''))")
    shapes=[]
    for vertices,faces in solids:
        pts=[add("CARTESIAN_POINT('',(%s))"%','.join(f'{a:.7f}' for a in p)) for p in vertices]
        fs=[]
        for face in faces:
            loop=add("POLY_LOOP('',(%s))"%','.join(pts[i] for i in face))
            bound=add(f"FACE_OUTER_BOUND('',{loop},.T.)")
            # A topological FACE without its plane is silently discarded by OCC.
            # Supply explicit planar surfaces for every polygon of the BREP.
            a,b,c=(vertices[i] for i in face[:3])
            u=tuple(b[i]-a[i] for i in range(3));v=tuple(c[i]-b[i] for i in range(3))
            n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            norm=math.sqrt(sum(x*x for x in n));unorm=math.sqrt(sum(x*x for x in u))
            direction=add("DIRECTION('',(%s))"%','.join(f'{x/norm:.10f}' for x in n))
            tangent=add("DIRECTION('',(%s))"%','.join(f'{x/unorm:.10f}' for x in u))
            axis=add(f"AXIS2_PLACEMENT_3D('',{pts[face[0]]},{direction},{tangent})")
            plane=add(f"PLANE('',{axis})")
            fs.append(add(f"FACE_SURFACE('',({bound}),{plane},.T.)"))
        shell=add("CLOSED_SHELL('',(%s))"%','.join(fs))
        shapes.append(add(f"FACETED_BREP('{name}',{shell})"))
    representation=add("FACETED_BREP_SHAPE_REPRESENTATION('',(%s),%s)"%(','.join(shapes),geom))
    add(f'SHAPE_DEFINITION_REPRESENTATION({shape},{representation})')
    MODELS.mkdir(exist_ok=True)
    (MODELS/(name+'.step')).write_text("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('M6 mechanical envelope, CC0'),'2;1');\nFILE_NAME('%s','2026-10-08T00:00:00',('ARDF80-NG'),(''),'stdlib envelope generator','','');\nFILE_SCHEMA(('CONFIG_CONTROL_DESIGN'));\nENDSEC;\nDATA;\n"%name+'\n'.join(f'#{i}={s};' for i,s in enumerate(entities,1))+'\nENDSEC;\nEND-ISO-10303-21;\n')

def main():
    step('Potentiometer_Bourns_PDB182_K420K',[cylinder(8.5,-7.7,3.8,'y',(0,-12.5)),cylinder(3.5,3.8,10.3,'y',(0,-12.5)),cylinder(3,10.3,23.8,'y',(0,-12.5))])
    step('Potentiometer_Bourns_PDB181_K420K',[cylinder(8.5,-5.9,3.6,'y',(0,-12.5)),cylinder(3.5,3.6,10.1,'y',(0,-12.5)),cylinder(3,10.1,23.6,'y',(0,-12.5))])
    step('SW_E-Switch_TL2230',[box((-3.5,-3.5,0),(3.5,3.5,7)),box((-1.5,-1.5,7),(1.5,1.5,11.5)),box((-2,-2,11.5),(2,2,12.5))])
    step('C_Trimmer_Vishay_BFC280832659',[cylinder(5.3,0,11)])
    step('L_Coilcraft_1008CS',[box((-1.46,-1.395,0),(1.46,1.395,2.5))])
    step('D_Texas_DPY_X1SON_2',[box((-.5,-.3,0),(.5,.3,.5))])
    step('UMW_TP4056_ESOP8',[box((-1.95,-2.45,0),(1.95,2.45,1.75))])
    step('SW_CK_JS102011SAQN',[box((-3.25,-1.25,0),(3.25,1.25,3.5)),box((-1.0,-3.25,.5),(1.0,-1.25,2.5))])
    step('Jack_SameSky_SJ1_3533NG',[box((-4.1,-12.8,0),(4.1,1.2,12.5)),cylinder(3,1.2,5.2,'y',(.9,-7))])
    for path in MODELS.glob('*.step'):
        fp=ROOT/'hardware/kicad/ardf80-ng.pretty'/(path.stem+'.kicad_mod')
        if not fp.exists(): continue
        s=fp.read_text()
        if '(model ' not in s:
            s=s.rstrip()[:-1]+'\n (model "${KIPRJMOD}/ardf80-ng.3dshapes/'+path.name+'"\n  (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
            fp.write_text(s)
if __name__=='__main__':main()
