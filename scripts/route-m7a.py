#!/usr/bin/env python3
"""Explicitly hand-planned M7A copper, relative to corrected-M6 board origin.

No signal search/autorouter: every signal polyline and crossover is specified
below. Work on an M6 input copy; output a preview until validation passes.
"""
import argparse
from pathlib import Path
import subprocess
import uuid
import pcbnew as p

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--input',type=Path,default=Path('build/m7a/baseline.kicad_pcb'))
ap.add_argument('--output',type=Path,default=Path('build/m7a/preview.kicad_pcb'))
args=ap.parse_args()
BASELINE='c52de85667cf312ceba230919261e161faacf84b'
PROJECT=Path(__file__).resolve().parents[1]/'hardware/kicad'
if not args.input.exists():
    args.input.parent.mkdir(parents=True,exist_ok=True)
    args.input.write_bytes(subprocess.check_output(['git','show',BASELINE+':hardware/kicad/ardf80-ng.kicad_pcb'],cwd=PROJECT.parents[1]))
b=p.LoadBoard(str(args.input));fps={f.GetReference():f for f in b.GetFootprints()}
assert not list(b.GetTracks()),'Input must be the unrouted corrected-M6 board'
F,B=p.F_Cu,p.B_Cu
item_sequence=0
def identify(item):
    global item_sequence
    item_sequence+=1
    item.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'ardf80-ng/m7a/'+str(item_sequence)))))
def v(a):return p.VECTOR2I(p.FromMM(100+a[0]),p.FromMM(100+a[1]))
def xy(a):return (round(p.ToMM(a.GetPosition().x)-100,6),round(p.ToMM(a.GetPosition().y)-100,6))
def pad(s):
    ref,num=s.split('.') if '.' in s else (s,'1');q=[q for q in fps[ref].Pads() if q.GetNumber()==num]
    assert len(q)==1,s
    return q[0]
def move(ref,x,y,angle=None):
    f=fps[ref];assert not f.IsLocked(),ref
    if angle is not None:f.SetOrientationDegrees(angle)
    f.SetPosition(v((x,y)))
def path(*points,width=.25,layer=F,net=None):
    net=pad(net).GetNetCode() if net else None;coords=[]
    for a in points:
        if isinstance(a,str):
            q=pad(a)
            if net is None:net=q.GetNetCode()
            assert net==q.GetNetCode(),(a,net,q.GetNetCode())
            a=xy(q)
        coords.append(a)
    assert net
    for a,z in zip(coords,coords[1:]):
        if a==z:continue
        t=p.PCB_TRACK(b);t.SetLayer(layer);t.SetNetCode(net)
        t.SetStart(v(a));t.SetEnd(v(z));t.SetWidth(p.FromMM(width));identify(t);b.Add(t)
def via(ref,at):
    q=p.PCB_VIA(b);q.SetViaType(p.VIATYPE_THROUGH);q.SetLayerPair(F,B)
    q.SetPosition(v(at));q.SetWidth(p.FromMM(.6));q.SetDrill(p.FromMM(.3))
    q.SetNetCode(pad(ref).GetNetCode());identify(q);b.Add(q)

# Local unlocked placements make cap pinout, bias and source damping paths
# compact within their corrected-M6 zones. All mechanical anchors stay fixed.
LOCAL_PLACEMENTS = [
    ('C14', 13, 46, 90),
    ('C15', 13, 50, 90),
    ('C16', 14, 41, 90),
    ('C17', 26, 41, 90),
    ('C18', 18, 41, 90),
    ('C19', 22, 41, 90),
    ('C23', 24, 74.8, 0),
    ('C27', 30, 79, 90),
    ('C28', 35, 76, 0),
    ('C29', 38, 74, 90),
    ('C30', 34, 84, 0),
    ('C31', 25, 90, 90),
    ('C35', 17, 98, 0),
    ('C37', 16, 100.8, 0),
    ('C52', 24.5, 18, 0),
    ('R13', 11.5, 54.5, 0),
    ('R14', 11.5, 57, 0),
    ('R15', 26, 56, 0),
    ('R16', 26, 59, 0),
    ('R17', 17, 56.5, 0),
    ('R18', 11, 51, 90),
    ('R19', 16.2, 59.5, 0),
    ('R20', 19.5, 82, 90),
    ('R21', 23, 82, 0),
    ('R22', 28, 82, 90),
    ('R23', 15, 79, 0),
    ('R25', 21.5, 86, 0),
    ('R26', 31, 75, 90),
    ('R27', 31, 83, 90),
    ('R28', 37.8, 79, 0),
    ('R29', 35.5, 96, 0),
    ('R30', 38.8, 86, 90),
    ('R57', 30, 15.8, 0),
    ('R60', 24.5, 22.3, 0),
    ('R63', 7, 42, 0),
    ('R64', 21, 14, 0),
    ('TP10', 5, 109, 0),
    ('TP11', 16, 113, 0),
    ('TP12', 20.5, 57.5, 0),
    ('TP13', 37.5, 82.5, 0),
    ('TP17', 31, 40.5, 0),
    ('TP18', 33, 12, 0),
    ('TP5', 33.5, 68.3, 0),
    ('TP6', 37, 69, 0),
    ('TP8', 4.5, 95, 0),
    ('TP9', 15.5, 106, 0),
]
for ref,x,y,angle in LOCAL_PLACEMENTS:move(ref,x,y,angle)

# A: W1 resonator, all F.Cu, zero vias. W1 ground is the shield return domain.
path('J4.1',(9,5),'CT1.1')
path('CT1.1','R12.1')
path('CT1.1',(4.05,27),'C11.1')

# B: four phase storage paths. Reversed physical bank order requires two
# short B.Cu crossover bridges; no clock occupies this interior.
path('U4.13',(19.365,44.9),(16.415,41.95),'C16.1',width=.20)
path('U4.12',(20.635,44),(18,41.365),'C18.1',width=.20)
path('U4.11',(22,45.43),'C19.1',width=.20)
path('U4.10',(23.175,44),(26,41.175),'C17.1',width=.20)
path('U4.12','U4.5',width=.20)
path('U4.11',(21.905,46.8),width=.20);via('U4.11',(21.905,46.8))
path('U4.4',(19.365,49.2),width=.20);via('U4.4',(19.365,49.2))
path((21.905,46.8),(19.365,49.2),width=.20,layer=B,net='U4.11')
path('U4.13',(19.365,47),(18.7,47.5),width=.20);via('U4.13',(18.7,47.5))
path('U4.6',(22.3,49.2),width=.20);via('U4.6',(22.3,49.2))
path((18.7,47.5),(18.7,46.05),(22.65,46.05),(22.65,48.85),(22.3,49.2),width=.20,layer=B,net='U4.13')
path('U4.10',(23.175,43.7),(24.8,43.7),(27.5,43.7),(27.5,52),(18.095,52),'U4.3',width=.20)

# C: high-Z E input. Parts remain in their upper-right zone.
path('J9.1',(25.15,7),'D4.1',width=.20)
path('D4.1','R58.1',width=.20)
path('R58.2',(27.5,11),(27.5,14.4375),'Q3.3',width=.20)
path('Q3.3',(27.7,15.8),'R57.1',width=.20)
path('J4.6',(18,10.08),(18,13.5),(16.5,15),(16.5,25),'Q5.3')
path('Q5.2',(17.5625,28),(23.9375,28),'Q4.3',width=.20)

# W_RX pair uses a controlled diagonal B.Cu corridor between W1/E-input,
# then reaches the frozen pot. It does not detour around the board perimeter.
path('J4.3',(11,7.54),(11,27),(22,38),(24,38),(32,46),'RV3.3',layer=B)
path('J4.4',(17.5,7.54),(17.5,13),(24.8,20.3),(24.8,34),(38.5,47.7),(38.5,59),'RV3.1',layer=B)
path('U4.9',(24.445,46.8),width=.20);via('U4.9',(24.445,46.8))
path((24.445,46.8),(29,51.355),(29,56.5),(34,56.5),(36.2,58.7),'RV3.1',layer=B,net='U4.9')
path('R16.1',(24.2,59),width=.20);via('R16.1',(24.2,59))
path((24.2,59),(26.7,56.5),(29,56.5),layer=B,net='R16.1')
path('U4.7',(23.175,51.3),width=.20);via('U4.7',(23.175,51.3))
path((23.175,51.3),(24.3,52.425),(26,52.425),(26,53),layer=B,net='U4.7');via('U4.7',(26,53))
path('RV3.2',(36.2,53.2),(34,51),(31,51),(29,53),(26,53))
via('R15.1',xy(pad('R15.1')))
path('R15.1',(26,55.0875),(26,53),width=.20,layer=B)
# Passive QSD common-mode infrastructure, local western bypass cluster.
path('R15.2','R16.2',width=.20)
path('R16.2',(28,59),(28,60.4),width=.20);via('R16.2',(28,60.4))
path((28,60.4),(10,60.4),layer=B,net='R16.2');via('R16.2',(10,60.4))
path('C12.1',(7.45,60.4),(10,60.4),width=.20)
path('R14.1',(9.5,57),(9,57.5),(7.45,57.5),'C12.1',width=.20)
path('R14.1',(9,57.5),(4,57.5),'C13.1',width=.20)
path('R13.2',(13.8,55.8875),(13.8,58.7),(10.5875,58.7),'R14.1',width=.20)
path('TP7',(3,57.8),'C13.1',width=.20)

# V/R follower, coupling and cascode driver: short RF paths, bias feeds local.
path('Q3.2',(23.55,17.4625),'C52.1',width=.20)
path('C52.1',(23.55,19),(24.55,20),'R59.1',width=.20)
path('Q3.2',(25.0625,16.8),(33,16.8),'TP18',width=.20)
path('C52.2',(26.3,18),width=.20);via('C52.2',(26.3,18))
path('R60.2',(26.3,22),width=.20);via('R60.2',(26.3,22))
path((26.3,18),(26.3,22),layer=B,net='C52.2')
path('R60.2',(25.4125,23),(26.0875,23.675),'R61.1',width=.20)
path('R60.2',(24,23.4125),(22.7,23.4125),'Q4.1',width=.20)
path('R64.2',(21.9125,18),'R65.1',width=.20)
path('R65.1',(17.5625,22.35),'Q5.1',width=.20)
path('Q5.1',(17.5625,20.3),width=.20);via('Q5.1',(17.5625,20.3))
via('Q5.1',(15.5,20.0))
path((17.5625,20.3),(15.5,20.0),layer=B,net='Q5.1')
path('C55.1',(17.45,30.95),(15.5,29),(15.5,20.0),width=.20)
path('Q4.2',(21.2,26.8125),width=.20);via('Q4.2',(21.2,26.8125))
path('R62.1',(21.2,29.1125),width=.20);via('R62.1',(21.2,29.1125))
path((21.2,26.8125),(21.2,29.1125),layer=B,net='Q4.2')
path('R62.2',(20,33.9125),(17.0875,33.9125),'RV4.1',width=.20)
path('J4.5',(11.5,11.58),(11.5,32))
via('J4.5',(11.5,32))
path('J10.3',(3.2,53.08),(3.2,32),(11.5,32),layer=B)
path('J10.2',(4.8,50.54),(4.8,42.7375),(5.5375,42),layer=B)
via('R63.1',xy(pad('R63.1')))
path('R63.2',(8.8,41.6625),(8.8,38),(22,38),'C53.1')
path('C53.1','C54.1')
path('C54.1',(31,38.95),'TP17')
path('J10.4',(8.8,55.62),(8.8,38),layer=B)
via('J10.4',(8.8,38))
# Local switched power fanout on B.Cu, not a whole-board supply route.
path('Q3.1',(25.0625,12.7));via('Q3.1',(25.0625,12.7))
path('R64.1',(20.0875,12.8));via('R64.1',(20.0875,12.8))
path('R60.1',(23.5875,21.15),(31,21.15),(31,21))
path('C54.1',(31,32.95),(31,21));via('C54.1',(31,21))
path((31,21),(31,14),(29.7,12.7),(25.0625,12.7),layer=B,net='Q3.1')
path((20.0875,12.8),(24.9625,12.8),(25.0625,12.7),layer=B,net='R64.1')

# D: Colpitts resonator. One top-layer tree and no tank vias.
path('CT2.1',(9.7,72.7),(22,72.7),'L1.2',width=.20)
path('L1.2',(21.145,69.1),(25.9375,69.1),'Q2.3',width=.20)
path('L1.2',(22,72.7),(22,73.75),'C23.1',width=.20)
path('C23.1',(23.05,79),'C26.1',width=.20)
path('C25.1',(19.05,72.7),(22,72.7),width=.20)
path('C25.2',(20.95,75.1625),'D3.1',width=.20)
path('D3.1',(14.0875,77.05),'R23.1',width=.20)
path('D3.3',(21.8,78.8625),width=.20);via('D3.3',(21.8,78.8625))
path('R24.1',(20,65.8),width=.20);via('R24.1',(20,65.8))
path((21.8,78.8625),(18,75.0625),(18,64.9125),(20,64.9125),(20,65.8),layer=B,net='D3.3')
path('Q2.2',(24.0625,73.9125),'C23.2',width=.20)
path('C23.2',(28.35,74.8),'C24.1',width=.20)
path('C24.1',(28,75.45),width=.20);via('C24.1',(28,75.45))
path('R22.1',(28,83.8),width=.20);via('R22.1',(28,83.8))
path((28,75.45),(28,83.8),layer=B,net='R22.1')
path('Q2.1',(24.0625,70.05),width=.20);via('Q2.1',(24.0625,70.05))
path((24.0625,70.05),(27,70.05),layer=B,net='Q2.1');via('Q2.1',(27,70.05))
path('C22.1',(27.9,70.95),(27,70.05),width=.20)
path('R21.1',(22.0875,82));via('R21.1',(22.0875,82))
path((27,70.05),(25.8,71.25),(25.8,82),(22.0875,82),layer=B,net='R21.1')
path('R20.2',(19.5,81.0875));via('R20.2',(19.5,81.0875))
path((19.5,81.0875),(20.4125,82),(22.0875,82),layer=B,net='R20.2')
path('C26.2',(26.8,80.85),(26.8,84.5),width=.20);via('C26.2',(26.8,84.5))
path((26.8,84.5),(22.1,84.5),(21,85.6),layer=B,net='C26.2');via('C26.2',(21,85.6))
path('R25.1',(21,85.6),width=.20)

# Quiet oscillator supply and DC front-panel tuning; not the global CLK rail.
path('R19.2','C20.1')
path('C20.1',(17.8,61),(16.2,61.5),(16.2,61.3));via('R19.2',(16.2,61.3))
path((16.2,61.3),(16.2,71.5),layer=B,net='R19.2');via('R19.2',(16.2,71.5))
path('C21.1',(18,70.95),'L1.1')
path('C21.1',(16.2,71.5))
via('R20.1',xy(pad('R20.1')))
path((16.2,71.5),(16.2,82.9125),'R20.1',layer=B)
path('RV1.3',(39.15,23),(39.15,61.3))
via('RV1.3',(39.15,61.3))
path((39.15,61.3),(16.2,61.3),layer=B,net='RV1.3')
path('RV1.2',(38.45,28),(38.45,63.5),(25,63.5),(22.5,66),(22.5,67.9125),'R34.1',width=.20)
path('RV1.1',(37.8,33),(37.8,62.5),width=.20);via('RV1.1',(37.8,62.5))
via('RV1.1',(37.8,64.5));path((37.8,62.5),(37.8,64.5),layer=B,net='RV1.1',width=.20)
path((37.8,64.5),(30,64.5),net='RV1.1',width=.20);via('RV1.1',(30,64.5))
path((30,64.5),(29.3,65.2),(29.3,86.5),(11.0875,86.5),(11.0875,85),layer=B,net='RV1.1')
via('RV1.1',(11.0875,85));path('R33.1',(11.0875,85),width=.20)
path('R33.2',(12.9125,82.5),(8,77.5),'RV2.1',width=.20)
path('R34.2','TP14',width=.20)
path('R34.2',(25.4,66.0875),width=.20);via('R34.2',(25.4,66.0875))
path('R24.2',(20,62.2),width=.20);via('R24.2',(20,62.2))
path((25.4,66.0875),(25.4,62.2),(20,62.2),layer=B,net='R34.2')
path('C34.1',(18.85,66.8),(18.85,63.2),width=.20);via('C34.1',(18.85,63.2))
path((18.85,63.2),(20,62.2),layer=B,net='C34.1')

# E: analogue VFO pickoff into Schmitt buffer; local crossed paths on B.Cu.
path('R25.2',(23,86.5875),(23,87.5));via('R25.2',(23,87.5))
path('C27.1',(30,80));via('C27.1',(30,80))
path((23,87.5),(30,87.5),(30,80),layer=B,net='R25.2')
path('R26.2',(30,74.0875));via('R26.2',(30,74.0875))
path((30,74.0875),(30,80),layer=B,net='R26.2')
path('R27.1',(31,84.9),(29.8,84.9),(29.8,80.15),'C27.1',width=.20)
path('U6.2',(32.15,80),width=.20);via('U6.2',(32.15,80))
path((30,80),(32.15,80),layer=B,net='U6.2')
path('U6.4',(36.8875,79.2),'R28.1',width=.20)
# Master clock: predominantly F.Cu, short crossover north of divider pins.
path('R28.2',(39.1,79.8875),(39.1,82.5),(33,82.5),(33,82.6),width=.20)
via('R28.2',(33,82.6))
path((33,82.6),(33,86),(32,86.3),layer=B,net='R28.2',width=.20)
via('R28.2',(32,86.3));path('U5.11',(32,86.3),width=.20)
path('U5.11',(32,90.5),(30.73,91.77),'U5.3',width=.20)
# TP13 lands on the existing short master trace at (37.5,82.5).
# No north-going test-point stub beside the S1 corridor is required.
# Exact Johnson feedback and its existing RC hold-margin networks.
path('U5.5',(33.27,94.0),(31.27,96),'R32.1',width=.20)
path('U5.5',(33.27,94.6825),'R29.1',width=.20)
path('U5.9',(34.54,86.2),(38.0875,86.2),'R30.1',width=.20)
path('U5.8',(35.81,88.8),width=.20);via('U5.8',(35.81,88.8))
path('R31.1',(28,97),width=.20);via('R31.1',(28,97))
path((35.81,88.8),(35.81,98.5),(28,98.5),(28,97),layer=B,net='U5.8',width=.20)
path('R31.2',(29.46,93.6275),'U5.2',width=.20)
path('R31.2',(26.5,96.5875),(26.5,100.95),'C32.1',width=.20)
path('U5.12',(30.73,88.8),width=.20);via('U5.12',(30.73,88.8))
path('R32.2',(32.9125,97.5),width=.20);via('R32.2',(32.9125,97.5))
path((30.73,88.8),(32.9125,90.9825),(32.9125,97.5),layer=B,net='R32.2',width=.20)
path('R32.2',(32.9125,98.1375),'C33.1',width=.20)
# Damped selects, separate from the west-side raw I/Q corridor. B.Cu
# crossings stay in the clock column and at the QSD pin fanout only.
path('R29.2',(37,96.5875),width=.20);via('R29.2',(37,96.5875))
path((37,96.5875),(37,70),(29.5,62.5),layer=B,net='R29.2',width=.20)
via('R29.2',(29.5,62.5))
path('R30.2',(38.8,83.8),width=.20);via('R30.2',(38.8,83.8))
path((38.8,83.8),(38.8,66.95),(33.8,61.95),layer=B,net='R30.2',width=.20)
via('R30.2',(33.8,61.95));via('R30.2',(33.8,60.5))
path((33.8,61.95),(33.8,60.5),net='R30.2',width=.20)
path((33.8,60.5),(33.6,60.7),(29.8,60.7),(28.85,59.75),(28.85,57.8),layer=B,net='R30.2',width=.20)
via('R30.2',(28.85,57.8))
path('TP6',(37,67.2),width=.20);via('TP6',(37,67.2))
path((37,67.2),(37,65.15),layer=B,net='TP6',width=.20)
path('TP5',(34,67.8),(34,67),width=.20);via('TP5',(34,67))
path((28.85,57.8),(29,57.65),(29,55.2),(28.7,54.9),(14.9,54.9),net='TP6',width=.20)
via('TP6',(14.9,54.9))
path('U4.2',(16.825,51.7),width=.20);via('U4.2',(16.825,51.7))
path((14.9,54.9),(16.825,52.975),(16.825,51.7),layer=B,net='U4.2',width=.20)
path('R18.1',(11,53),width=.20);via('R18.1',(11,53))
path((11,53),(11,55.8),(13,55.8),(14.9,54.9),layer=B,net='R18.1',width=.20)
path((29.5,62.5),(29.5,54.6),(29.2,54.3),(14.2,54.3),net='TP5',width=.20)
via('TP5',(14.2,54.3))
path('U4.14',(18.095,46.8),width=.20);via('U4.14',(18.095,46.8))
path((14.2,54.3),(14.2,47.8),(15.2,46.8),(18.095,46.8),layer=B,net='U4.14',width=.20)
path('R17.1',(14.2,56.5),(14.2,54.3),width=.20)

# F: four quiet raw nodes fan out west of the QSD. Short local crossings
# are explicit; no clock occupies the longitudinal west-side corridor.
path('C16.1',(12,43.45),width=.20);via('C16.1',(12,43.45))
path((12,43.45),(10,43.45),layer=B,net='C16.1',width=.20);via('C16.1',(10,43.45))
path((10,43.45),(1,43.45),(1,91.3),(.8,91.5),net='C16.1',width=.20)
via('C16.1',(.8,91.5));via('TP8',xy(pad('TP8')))
path((.8,91.5),'TP8',layer=B,net='C16.1',width=.20)
path('C18.1',(18,41.95),width=.20);via('C18.1',(18,41.95))
path((18,41.95),(16.9,43.05),(16.9,44.8),(11.2,44.8),layer=B,net='C18.1',width=.20)
via('C18.1',(11.2,44.8))
path((11.2,44.8),(1.5,44.8),(1.5,105.3),(.8,106),net='C18.1',width=.20);via('C18.1',(.8,106))
path((.8,106),(3.6,108.8),(4,108.8),layer=B,net='C18.1',width=.20);via('C18.1',(4,108.8))
path((4,108.8),(15.8,108.8),(18,106.6),'U8.3',net='C18.1',width=.20)
path('TP10',(5,108.8),width=.20)
via('C19.1',xy(pad('C19.1')))
path('C19.1',(22,40.8),(14.2,40.8),(14.2,44.1),layer=B,width=.20)
via('C19.1',(14.2,44.1));via('C19.1',(14.4,46.7))
path((14.2,44.1),(14.4,44.3),(14.4,46.7),net='C19.1',width=.20)
path((14.4,46.7),(11.0,46.7),layer=B,net='C19.1',width=.20);via('C19.1',(11.0,46.7))
path((11.0,46.7),(2.2,46.7),(2.2,54),net='C19.1',width=.20);via('C19.1',(2.2,54))
path((2.2,54),(2.2,62),layer=B,net='C19.1',width=.20);via('C19.1',(2.2,62))
path((2.2,62),(2.2,63),net='C19.1',width=.20);via('C19.1',(2.2,63))
path((2.2,63),(.9,64.3),(.9,80.7),(2.2,82),layer=B,net='C19.1',width=.20);via('C19.1',(2.2,82))
path((2.2,82),(2.2,110.3),(16,110.3),(17.5,111.8),net='C19.1',width=.20)
via('C19.1',(17.5,111.8))
path((17.5,111.8),(26,111.8),(26,108.6),layer=B,net='C19.1',width=.20);via('C19.1',(26,108.6))
path('U8.5',(25.17,108.6),(26,108.6),width=.20)
path('TP11',(16,110.3),width=.20)
via('C17.1',xy(pad('C17.1')))
path('C17.1',(26,43.5),(24.1,45.4),(12.5,45.4),(11.7,45.6),layer=B,width=.20);via('C17.1',(11.7,45.6))
path((11.7,45.6),(11.6,45.7),(11.6,48.5),net='C17.1',width=.20);via('C17.1',(11.6,48.5))
path((11.6,48.5),(10,49.15),layer=B,net='C17.1',width=.20);via('C17.1',(10,49.15))
path((10,49.15),(2.8,49.15),(2.8,55),net='C17.1',width=.20);via('C17.1',(2.8,55))
path((2.8,55),(2.8,61.3),layer=B,net='C17.1',width=.20);via('C17.1',(2.8,61.3))
path((2.8,61.3),(2.8,64),net='C17.1',width=.20);via('C17.1',(2.8,64))
path((2.8,64),(1.5,65.3),(1.5,80),(2.8,81.3),layer=B,net='C17.1',width=.20);via('C17.1',(2.8,81.3))
path((2.8,81.3),(2.8,96),(3.9,97.1),net='C17.1',width=.20);via('C17.1',(3.9,97.1))
path((3.9,97.1),(10.8,97.1),(13.3,99.6),(13.3,103.1),layer=B,net='C17.1',width=.20);via('C17.1',(13.3,103.1))
path('U7.5',(13.3,102.73),(13.3,103.1),'TP9',width=.20)
path('TP8',(5.8,96.3),(5.8,100.635),'U7.3',width=.20)
# Symmetrical first-stage gain bridges and local feedback. The four raw
# nodes see MOS inputs only, as in the frozen schematic.
path('U7.1',(7.525,96.3875),'R35.2',width=.20)
path('U7.2',(6.2,99.365),(6.2,95.8875),'R35.1',width=.20)
path('U7.7',(14,99.365),(14,96.0875),'R36.2',width=.20)
path('R36.1',(11.0,95.0875),(11.0,100.635),'U7.6',width=.20)
for a,z in [('U7.2','R37.1'),('U7.6','R37.2')]:
    via(a,xy(pad(a)));via(z,xy(pad(z)));path(a,z,layer=B,width=.20)
path('U8.1',(20.9125,102.7075),'R38.2',width=.20)
path('U8.2',(18.2,105.365),(18.2,101.8875),'R38.1',width=.20)
path('U8.7',(25.85,105.365),(25.85,101.9375),'R39.2',width=.20)
path('R39.1',(23,101.0875),(23,106.635),'U8.6',width=.20)
for a,z,x in [('U8.2','R40.1',21.0875),('U8.6','R40.2',22.9125)]:
    via(a,xy(pad(a)));via(a,(x,108.3));path(a,(x,107.3),(x,108.3),layer=B,width=.20)
    path(z,(x,108.3),width=.20)
# First-stage outputs end at the four existing passive inputs to M7B.
# None of the phasing/summing/audio circuits is routed beyond those pads.
path('U7.1',(8.8,98.095),width=.20);via('U7.1',(8.8,98.095))
path((8.8,98.095),(5,98.095),(5,120.9125),'R45.1',layer=B,net='U7.1',width=.20);via('R45.1',xy(pad('R45.1')))
via('U7.7',(14,99.365))
path((14,99.365),(14,112),(7.0875,113),'R43.1',layer=B,net='U7.7',width=.20);via('R43.1',xy(pad('R43.1')))
path('U8.1',(20.8,104.095),width=.20);via('U8.1',(20.8,104.095))
path((20.8,104.095),(18.3,104.095),(18.3,110.5),layer=B,net='U8.1',width=.20);via('U8.1',(18.3,110.5))
path('C43.1',(23.05,117.3),(17.7,117.3),(17.7,113.6),(18.3,113),(18.3,110.5),width=.20)
via('U8.7',(25.85,103.5))
path((25.85,103.5),(26.8,104.45),(26.8,121),(19,121),(17,123),layer=B,net='U8.7',width=.20)
via('U8.7',(17,123));path('C42.1',(18,119),(17,120),(17,123),width=.20)

# Only local rail branches for the M7A ICs. Lower R10/R11/LDO, charging
# and audio rail consumers remain visibly pending for M7B.
path('U6.5',(34.05,77.96),'C28.1',width=.25)
path('C29.1',(38,76.19),'U6.5',width=.25)
path('R26.1',(33.9625,75.9125),'C28.1',width=.25)
path('C30.1',(32,84.5),(32,85.2));via('C30.1',(32,85.2))
via('U6.5',xy(pad('U6.5')))
path((32,85.2),(31.7,84.9),(31.7,81.7),(35.1375,78.2625),'U6.5',layer=B)
path('C30.1',(33.27,84.22),'U5.10')
path('C30.1',(31.5,85.2),(31,85.7),(29,85.7),(28.19,86.51),'U5.14',width=.20)
path('U5.14','U5.13')
path('U5.14',(27,87.525),(27,88.2));via('U5.14',(27,88.2))
path((27,88.2),(25,90.2),'C31.1',layer=B,net='U5.14')
path('C31.1',(26.525,92.475),'U5.1')
path('U5.4',(32,93.5));via('U5.4',(32,93.5))
via('C31.1',xy(pad('C31.1')))
path((32,93.5),(31.5,94),(29,94),(27.5,92.5),'C31.1',layer=B,net='U5.4')
path('R19.1',(15.2875,61.8),(15.8,62.3125),(17.5,62.3125),(17.5,62.6),width=.20);via('R19.1',(17.5,62.6))
path((17.5,62.6),(17.5,81.9),layer=B,net='R19.1');via('R19.1',(17.5,81.9))
path((17.5,81.9),(17.5,87.3),net='R19.1');via('R19.1',(17.5,87.3))
path((17.5,87.3),(17.5,90.95),'C31.1',layer=B,net='R19.1')
path((17.5,90.95),'J3.3',layer=B,net='R19.1')

# Local analogue power tree, ending at J10/R13/QSD/U7/U8 only.
path('U4.16',(15.555,48),(13,48),'C14.1')
path('C15.1',(13,50.95));via('C15.1',xy(pad('C15.1')))
via('C14.1',(13,48));path((13,50.95),(13,48),layer=B,net='C14.1')
path('J10.1',(5.5,46.5),(5.5,45.6),layer=B);via('J10.1',(5.5,45.6))
path((5.5,45.6),(9.6,45.6),net='J10.1');via('J10.1',(9.6,45.6))
path((9.6,45.6),(9.6,47.5),(13,47.5),(13,48),layer=B,net='J10.1')
path('R13.1',(9.8,54.5));via('R13.1',(9.8,54.5))
path((13,50.95),(13,52.9),layer=B,net='J10.1');via('J10.1',(13,52.9))
path((13,52.9),(11.9,52.9),(11.9,53.0),(10.4,54.5),(9.8,54.5),net='J10.1')
path((9.8,54.5),(9.8,59),(6.5,59),(6.5,74),(10,77.5),(10,85.5),(8,87.5),(8,91),(16.05,97.05),layer=B,net='J10.1')
via('C35.1',(16.05,97.05));path('C35.1',(16.05,97.05))
path('U7.8',(12.475,97.3));via('U7.8',(12.475,97.3))
path((12.475,97.3),(16.05,97.05),layer=B,net='U7.8')
path('C35.1',(15.05,98),'C37.1')
via('U8.8',xy(pad('U8.8')))
path((16.05,97.05),'U8.8',layer=B,net='C35.1')
path('C36.1',(27.8,107.75),(28.5,107.75));via('C36.1',(28.5,107.75))
path('U8.8',(24.475,102.3),(28.5,102.3),(28.5,107.75),layer=B)

# Protected-ground drops, explicitly reviewed landing coordinates. These are
# the local returns of M7A only; no charger/audio ground stubs are generated.
GROUND_DROPS = [
    ('C11.2', (6.75, 31.0)),
    ('C12.2', (4.75, 59.0)),
    ('C13.2', (4.8, 54.05)),
    ('C14.2', (13.0, 44.05)),
    ('C15.2', (12.2, 49.05)),
    ('C16.2', (14.0, 39.25)),
    ('C17.2', (25.4343, 40.6157)),
    ('C18.2', (18.0, 39.25)),
    ('C19.2', (22.0, 39.25)),
    ('C20.2', (20.95, 59.75)),
    ('C21.2', (15.5, 69.05)),
    ('C22.2', (28.5, 68.25)),
    ('C24.2', (28.5, 72.25)),
    ('C27.2', (30.8, 78.05)),
    ('C28.2', (35.95, 76.8)),
    ('C29.2', (38.0, 72.25)),
    ('C30.2', (35.75, 84.0)),
    ('C31.2', (28.0, 89.05)),
    ('C32.2', (27.7, 99.05)),
    ('C33.2', (33.75, 100.0)),
    ('C34.2', (21.75, 67.0)),
    ('C35.2', (18.75, 98.0)),
    ('C36.2', (27.8, 105.05)),
    ('C37.2', (17.75, 100.8)),
    ('C53.2', (24.0, 33.25)),
    ('C54.2', (28.0, 33.25)),
    ('C55.2', (17.7, 29.05)),
    ('D3.2', (19.0625, 79.75)),
    ('D4.2', (26.65, 9.0)),
    ('R12.2', (10.7125, 31.0)),
    ('R14.2', (12.4125, 57.8)),
    ('R17.2', (18.7125, 56.5)),
    ('R18.2', (10.2, 50.0875)),
    ('R21.2', (23.9125, 82.8)),
    ('R22.2', (27.2929, 80.3804)),
    ('R23.2', (15.3468, 79.5657)),
    ('R27.2', (31.0, 81.2875)),
    ('R57.2', (31.7125, 15.8)),
    ('R59.2', (28.7125, 20.0)),
    ('R61.2', (28.7125, 27.0)),
    ('R65.2', (19.0, 18.2875)),
    ('TP12.1', (20.5, 58.3)),
    ('U4.1', (15.555, 49.675)),
    ('U4.8', (25.245, 50.475)),
    ('U4.15', (16.825, 47.525)),
    ('U5.7', (37.81, 92.475)),
    ('U6.3', (32.8625, 81.75)),
    ('U7.4', (6.725, 101.905)),
    ('U8.4', (19.525, 108.705)),
]
for ref,point in GROUND_DROPS:
    via(ref,point);path(ref,point)

# A short top return joins both sides of the localized W1 pour exclusion.
path((6.75,31),(6.75,33),(10.7125,33),(10.7125,31),net='R12.2')

# A provisional upper-board protected plane. B.Cu below y=124 is unfinished
# M7B territory, so battery/charger/protection domains are not poured here.
def zone(name,layer,outline,keepout=False):
    z=p.ZONE(b);z.SetLayer(layer);z.SetZoneName(name)
    z.SetLocalClearance(p.FromMM(.25));z.SetThermalReliefGap(p.FromMM(.3))
    z.SetThermalReliefSpokeWidth(p.FromMM(.3));z.SetMinThickness(p.FromMM(.2))
    if keepout:
        z.SetIsRuleArea(True);z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False)
        z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False);z.SetDoNotAllowZoneFills(True)
    else:z.SetNetCode(pad('TP12').GetNetCode())
    z.Outline().NewOutline()
    for point in outline:z.Outline().Append(v(point).x,v(point).y)
    identify(z);b.Add(z)

def rectangle(x1,y1,x2,y2):return [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
zone('M7A protected return, provisional lower boundary',B,rectangle(.3,.3,39.7,124))
# Pour-only exclusions limit capacitance under the top W1 conductor and
# the Colpitts tank, leaving adjacent returns and analogue crossovers intact.
zone('W1 spine capacitance keepout',B,rectangle(8.5,4.7,9.5,31.7),True)
zone('W1 capacitor branch capacitance keepout',B,rectangle(3.55,26.5,9.5,27.5),True)
zone('W1 capacitor drop capacitance keepout',B,rectangle(3.55,26.5,4.55,31.7),True)
zone('VFO CT2 tank branch capacitance keepout',B,rectangle(9.5,72.3,22.0,73.1),True)
zone('VFO local tank capacitance keepout',B,rectangle(20.6,68.7,26.4,75.3),True)
# The select lines need a nearby opposite-layer return over their B.Cu
# clock corridor. This top fill is confined to the downstream clock zone.
zone('Clock corridor opposite-layer return',F,rectangle(30.5,66,39.7,101.8))
for point in [(35.5,66.4),(38.2,97.8),(35.5,101.0)]:via('TP12',point)
p.ZONE_FILLER(b).Fill(b.Zones())

args.output.parent.mkdir(parents=True,exist_ok=True)
title=b.GetTitleBlock();title.SetTitle('ARDF80-NG / M7A critical routing');title.SetRevision('M7A partial Rev-A layout')
title.SetComment(0,'M7A critical paths complete; M7B audio/power pending. Not a fabrication release.')
p.SaveBoard(str(args.output),b)
# Restore the reviewed design-rule settings for a preview outside KIPRJMOD.
if args.output.resolve().parent!=PROJECT.resolve():
    args.output.with_suffix('.kicad_pro').write_bytes((PROJECT/'ardf80-ng.kicad_pro').read_bytes())
    preview_table=args.output.parent/'fp-lib-table'
    if preview_table.is_symlink():preview_table.unlink()
    preview_table.write_text((PROJECT/'fp-lib-table').read_text().replace('${KIPRJMOD}',str(PROJECT)))
print('tracks',sum(not isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'vias',sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()))
