#!/usr/bin/env python3
"""Reproduce M7B copper on the immutable committed M7A board.
Manual phasing/audio polylines and bounded ordinary-net assistance create
a review preview. No fabrication outputs and no global rerouting.
"""
import argparse
from pathlib import Path
import subprocess
import uuid
import pcbnew as p
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--output',type=Path,default=Path('build/m7b/preview.kicad_pcb'))
ap.add_argument('--search',action='store_true',help='Regenerate candidate ordinary-net paths; default replays the reviewed plan')
args=ap.parse_args()
assert not args.output.resolve().is_relative_to(Path(__file__).resolve().parents[1]/'reference'), 'Immutable reference output'
BASELINE='e094ef40b88e79c1e09c440218af19eb7e0bb917'
PROJECT=Path(__file__).resolve().parents[1]/'hardware/kicad'
source=Path('build/m7b/baseline.kicad_pcb');source.parent.mkdir(parents=True,exist_ok=True)
source.write_bytes(subprocess.check_output(['git','show',BASELINE+':hardware/kicad/ardf80-ng.kicad_pcb'],cwd=PROJECT.parents[1]))
b=p.LoadBoard(str(source));fps={f.GetReference():f for f in b.GetFootprints()}
F,B=p.F_Cu,p.B_Cu
item_sequence=0
def identify(item):
    global item_sequence
    item_sequence+=1
    item.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'ardf80-ng/m7b/'+str(item_sequence)))))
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


# M7B explicit copper follows.
# Reference divider stays beside its buffer, downstream of the clock zone.
move('R41',36,107,90)
move('R42',32,106.5,0)
move('R48',26,115,270)
move('C49',12.7,113.8,0)
move('R44',11.5,111.35,0)
move('C9',26.5,126,90)
move('C50',17.5,131,0)
move('C41',6.5,117,90)
move('C38',29.5,111,90)
move('R50',27.5,120.5,90)
move('R9',27,132,0)
move('R8',29,129,90)
move('R10',29.5,126,0)

move('R2',27,156,0)
move('R11',38.45,105,90)
move('TP2',32,129,0)
move('C10',35.6,103.4,180)


move('D1',18,143,90)

# Differential I low-pass; the upper western inputs remain frozen.
path('R43.2','R44.1')
path('R43.2',(9.7,114));via('R43.2',(9.7,114))
path((9.7,114),(9.7,121.25),layer=B,net='R43.2');via('R43.2',(9.7,121.25))
path('C40.1',(6.3,121.25),(9.7,121.25))
path('U9.2',(8.9,117.365));via('U9.2',(8.9,117.365))
path((8.9,117.365),(9.7,116.565),(9.7,114),layer=B,net='U9.2')
path('R44.2',(12.7,111.65),(12.7,115.0),(11.605,116.095),'U9.1')
path('C40.2',(4,116.1),(5.8,114.3));via('C40.2',(5.8,114.3))
path((5.8,114.3),(5.8,115.9),(8.2,115.9),layer=B,net='C40.2');via('C40.2',(8.2,115.9))
path((8.2,115.9),(9,116.095),net='C40.2')
path('U9.1',(9,116.095));via('U9.1',(9,116.095))
path((9,116.095),(7.9,117.195),(7.9,126.1875),(7.0875,127),layer=B,net='U9.1');via('R51.1',xy(pad('R51.1')))
path('R45.2','R46.1')
path('R45.2',(9.2,123.7));via('R45.2',(9.2,123.7))
path((9.2,123.7),(11.0875,121.8125),(11.0875,121.4),layer=B,net='R45.2')
path('C41.1',(6.5,119.7),(8.5,119.7),(10.1,118.1),(11.0875,118.1),(11.0875,118.635),net='C41.1')


path('R46.1',(11.0875,121.4));via('R46.1',(11.0875,121.4))
path((11.0875,121.4),(11.0875,118.635),layer=B,net='R46.1');via('U9.3',(11.0875,118.635))
path('U9.3',(11.0875,118.635))

# Differential Q high-pass with short, deliberate bottom crossovers.
path('C42.2',(21.5,118.45));via('C42.2',(21.5,118.45))
path((21.5,118.45),(23.5,116.45),'R47.1',layer=B,net='C42.2');via('R47.1',xy(pad('R47.1')))
path('R47.2',(24.5,113.0875),(25,113.0875),'R48.1')
path('R47.2',(22.4,114.0875));via('R47.2',(22.4,114.0875))
path((22.4,114.0875),(21.9,114.5875),(21.9,114.8),(20.6,116.1),(18.9,117.8),(18.9,118.635),(17.2,118.635),layer=B,net='R47.2');via('R47.2',(17.2,118.635))
path('U9.6',(17.2,118.635))
path('U9.7',(16.4,117.365));via('U9.7',(16.4,117.365))
path((16.4,117.365),(17.6,117.365),(17.6,114.5),(19.8,112.3),(23.2,112.3),(24.8,113.9),(24.8,115.6),(25.115,115.9125),'R48.2',layer=B,net='U9.7');via('R48.2',xy(pad('R48.2')))
path((16.4,117.365),(14.5,119.265),(14.5,124.5875),(11.0875,128),layer=B,net='U9.7');via('R52.1',xy(pad('R52.1')))
path('C43.2',(24.95,121.65),(24.0,121.65));via('C43.2',(24,121.65))
path((24,121.65),(22.7,122.95),(22.7,125.5),(20.5875,125.5),layer=B,net='C43.2');via('R49.1',(20.5875,125.5))
path('R49.1',(20.5875,125.5))
path('R49.2',(24.8,124),(26.2,124),(27.5,122.7),'R50.1')
path('R49.2',(20.9125,123.1));via('R49.2',(20.9125,123.1))
path((20.9125,123.1),(20.9125,124.6),(17.2,124.6),(16.0,123.4),(16.0,120.305),(16.4,119.905),layer=B,net='R49.2');via('U9.5',(16.4,119.905))
path('U9.5',(16.4,119.905))

# Equal-weight summer and its fixed feedback pole.
path('R51.2',(9.6,127.6875),(9.6,130.55),'C44.1')
path('R52.2',(13.4,128.4875),(13.4,130),(11.4,130),(11.05,130.35),'C44.1')
path('C44.1',(9.5,133.55),(9.5,135.9125),'R53.1')
path('R53.1',(12.0,135.9125),(12.5475,135.365),'U10.2',width=.20)
path('C44.2',(13.525,132.575),'U10.1')
path('U10.1',(12.5,134.095),'R53.2')
path('C44.2',(15.95,129),(20.5,129),'C45.1')
path('TP16',(5.3,126.3));via('TP16',(5.3,126.3))
path((5.3,126.3),(5.3,132),(7.5,134.2),(8.7,134.2),(9.7,133.2),(11.9,133.2),(12.95,132),layer=B,net='TP16');via('TP16',(12.95,132))

# Buffered quiet midrail and local input bypassing.
path('R41.2',(36,104.9),(32.6875,104.9),'R42.1')
path('R42.1',(29.5,106.5));via('R42.1',(29.5,106.5))
path((29.5,106.5),(29.5,111.95),layer=B,net='R42.1');via('C38.1',xy(pad('C38.1')))
path('C38.1',(30.5,112.95),'U11.3')
path('C39.1',(32.9,109.55),(32.9,112.6125),(32.5625,112.95),'U11.3',width=.20)
# Headphone output: feedback kept short; current paths stay below the receiver.
move('R54',23,134,180)
move('R55',23,138,90)
move('R56',14,146,0)
path('U10.6',(20.0,136.635));via('U10.6',(20.0,136.635))
path('R54.1',(24.8,134.0));via('R54.1',(24.8,134.0))
path((20.0,136.635),(20,138.9),(21.5,140.4),(23,140.4),(23,138.9125),'R55.1',layer=B,net='U10.6');via('R55.1',xy(pad('R55.1')))
path((24.8,134),(24.8,138.8),(23.835,139.765),(23,139.765),'R55.1',layer=B,net='R54.1')
path('R55.2',(23,137.0875))
path('R55.2',(21.05,139.0375),'C46.1')
path('U10.7',(19.5,135.365),(20.865,134),'R54.2',width=.35)
path('R54.2',(22.0875,133.0));via('R54.2',(22.0875,133.0))
path((22.0875,133),(20,130.9125),(19.3,130.5),(17.5,132.3),(17.5,138),(13.0875,142.4125),(13.0875,145),layer=B,net='R54.2',width=.4);via('R56.1',(13.0875,145))
path('R56.1',(13.0875,145),width=.4)
path('R56.2',(14.9125,147.4));via('R56.2',(14.9125,147.4))
path((14.9125,147.4),(14.425,147.8875),(14,147.8875),(11.6,145.4875),(11.6,138.5),(8.8,135.7),(5.7,135.7),layer=B,net='R56.2',width=.4);via('C47.1',(5.7,135.7))
path('C47.1',(5.7,135.7),width=.4)
path('C47.2',(4,129.3));via('C47.2',(4,129.3))
path((4,129.3),(3,129.3),(1.5,130.8),(1.5,135),(7.5,135),layer=B,net='C47.2',width=.4);via('C47.2',(7.5,135))
path((7.5,135),(8.5,136),(8.5,147.5),(5,151),'J7.T',net='C47.2',width=.4)

# LDO capacitors on B.Cu follow actual left/right SOT23 pinout.
move('C5',30.5,121.5,180)
move('C6',30.5,128.5,0)
move('C7',26,124,180)
move('C8',26,127,180)
# Extended protected return, retaining every sensitive M7A pour exclusion.
for z in b.Zones():
    if z.GetZoneName()=='M7A protected return, provisional lower boundary':
        z.SetZoneName('Protected receiver return, M7B lower-board extension')
        z.Outline().RemoveAllContours();z.Outline().NewOutline()
        for a in [(.3,.3),(39.7,.3),(39.7,159.7),(.3,159.7)]:z.Outline().Append(v(a).x,v(a).y)

z=p.ZONE(b);z.SetLayer(F);z.SetZoneName('Lower-board analogue and charger protected return')
z.SetNetCode(pad('TP12').GetNetCode());z.SetLocalClearance(p.FromMM(.25))
z.SetThermalReliefGap(p.FromMM(.3));z.SetThermalReliefSpokeWidth(p.FromMM(.3));z.SetMinThickness(p.FromMM(.2))
z.Outline().NewOutline()
for a in [(.3,104),(39.7,104),(39.7,159.7),(.3,159.7)]:z.Outline().Append(v(a).x,v(a).y)
identify(z);b.Add(z)
# Separate quiet phasing feed, with its bypass just above U9.
path('C49.1',(10.8,113.8),width=.35);via('C49.1',(10.8,113.8))
path((10.8,113.8),(12.3,115.3),(14.1,115.3),net='C49.1',layer=B,width=.35);via('C49.1',(14.1,115.3))
path((14.1,115.3),'U9.8',net='C49.1',width=.35)
path((28.5,107.75),(26.25,110),(25,110),net='C49.1',width=.35);via('C49.1',(25,110))
path((25,110),(25,111.2),(18,111.2),(16.75,109.95),(14.8,109.95),(14.8,114.6),(14.1,115.3),net='C49.1',layer=B,width=.35)
# Restore quiet local returns across the lower-board routing channels.
path((6.725,101.905),(6.725,104.5),net='TP12');via('TP12',(6.725,104.5))
path((18.75,98),(17.75,99),(17.75,100.8),(17.2,101.35),(17.2,104.5),net='TP12');via('TP12',(17.2,104.5))
path((27.2929,80.3804),(27.2929,78.5),(28.95,78.5),(29.4,78.05),'C27.2',(31,78.05),net='TP12')
# Short necks escape the fine-pitch USB lands; the charge trunk stays 0.60 mm.
path('J1.A4',(31.05,148.9),width=.25);via('J1.A4',(31.05,148.9))
path('J1.A9',(31.05,144.1),width=.25);via('J1.A9',(31.05,144.1))
path('J1.A5',(30.45,147.75),width=.2);via('J1.A5',(30.45,147.75))
path('J1.B5',(30.45,144.75),width=.2);via('J1.B5',(30.45,144.75))
# Four ordinary plated thermal vias connect the exposed pad to protected ground.
# They lie inside the heat-sink land, not in any signal/USB solder land.
for at in [(25.35,145),(26.65,145),(25.35,147),(26.65,147)]:via('U1.9',at)
# Replay the reviewed ordinary-net plan; development search is explicit.
from m7b_completion import complete
complete(b,identify,search_routes=args.search)
p.ZONE_FILLER(b).Fill(b.Zones())

args.output.parent.mkdir(parents=True,exist_ok=True)
title=b.GetTitleBlock();title.SetTitle('ARDF80-NG / M7B routing');title.SetRevision('M7B Rev-A review')
title.SetComment(0,'Complete routing review; M7C fabrication release remains pending.')
p.SaveBoard(str(args.output),b)
if args.output.resolve().parent!=PROJECT.resolve():
    args.output.with_suffix('.kicad_pro').write_bytes((PROJECT/'ardf80-ng.kicad_pro').read_bytes())
    table=args.output.parent/'fp-lib-table'
    if table.is_symlink():table.unlink()
    table.write_text((PROJECT/'fp-lib-table').read_text().replace('${KIPRJMOD}',str(PROJECT)))
print('tracks',sum(not isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'vias',sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()))
