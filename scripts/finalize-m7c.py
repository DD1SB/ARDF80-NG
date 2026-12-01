#!/usr/bin/env python3
"""Apply reviewed ground stitches and release legends to committed M7B.
No signal routing, placements, pads or keepouts change. Preview by default.
"""
import argparse, json, subprocess, uuid
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]; PROJECT=ROOT/'hardware/kicad'
BASELINE='44170f92d046bfc0ff0544e20b0cedc441654da7'
def point(x,y):return p.VECTOR2I(p.FromMM(100+x),p.FromMM(100+y))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,default=ROOT/'build/m7c/preview.kicad_pcb');a=ap.parse_args()
 out=a.output.resolve();assert not out.is_relative_to(ROOT/'reference');out.parent.mkdir(parents=True,exist_ok=True)
 source=ROOT/'build/m7c/baseline.kicad_pcb';source.parent.mkdir(parents=True,exist_ok=True)
 source.write_bytes(subprocess.check_output(['git','show',BASELINE+':hardware/kicad/ardf80-ng.kicad_pcb'],cwd=ROOT))
 source.with_suffix('.kicad_pro').write_bytes((PROJECT/'ardf80-ng.kicad_pro').read_bytes())
 b=p.LoadBoard(str(source));fps={f.GetReference():f for f in b.GetFootprints()};ground=next(q.GetNetCode() for q in fps['U3'].Pads() if q.GetNumber()=='2')
 count=0
 def identify(item):
  nonlocal count
  count+=1;item.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'ardf80-ng/m7c/'+str(count)))))
 stitches=[(24.25,124.8),(34.4,126.4)]
 for x,y in stitches:
  v=p.PCB_VIA(b);v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNetCode(ground);v.SetPosition(point(x,y));v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));identify(v);b.Add(v)
 # The defaults already remove unconnected islands and tent through vias.
 for z in b.Zones():
  if not z.GetIsRuleArea():
   assert z.GetIslandRemovalMode()==p.ISLAND_REMOVAL_MODE_ALWAYS
   if z.GetLayer()==p.B_Cu:z.SetZoneName('Rev A protected receiver ground')
   elif 'Lower-board' in z.GetZoneName():z.SetZoneName('Rev A lower analogue and charger return')
 # Keep manufacturer body/polarity graphics. Add legible service labels clear
 # of pad openings, existing silk and panel-bearing pot/connector bodies.
 obstacles={layer:[] for layer in [p.F_SilkS,p.B_SilkS]}
 for f in b.GetFootprints():
  for layer,mask in [(p.F_SilkS,p.F_Mask),(p.B_SilkS,p.B_Mask)]:
   for q in f.Pads():
    if q.IsOnLayer(mask):r=q.GetBoundingBox();r.Inflate(p.FromMM(.25));obstacles[layer].append(r)
   for g in f.GraphicalItems():
    if g.IsOnLayer(layer):r=g.GetBoundingBox();r.Inflate(p.FromMM(.12));obstacles[layer].append(r)
   if f.GetReference() in ('RV1','RV3','J1','J7') and layer==p.F_SilkS:
    rs=[g.GetBoundingBox() for g in f.GraphicalItems() if g.IsOnLayer(p.F_CrtYd)]
    obstacles[layer].extend(rs)
 labels=[]
 def text(message,x,y,layer=p.F_SilkS,size=.8,angle=0,search=True):
  t=p.PCB_TEXT(b);t.SetText(message);t.SetLayer(layer);t.SetTextSize(p.VECTOR2I(p.FromMM(size),p.FromMM(size)));t.SetTextThickness(p.FromMM(.12));t.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T));t.SetMirrored(layer==p.B_SilkS)
  candidates=[(x,y)]
  if search:
   candidates += sorted([(x+dx*.5,y+dy*.5) for dx in range(-20,21) for dy in range(-20,21)],key=lambda q:(q[0]-x)**2+(q[1]-y)**2)
  for xx,yy in candidates:
   t.SetPosition(point(xx,yy));box=t.GetBoundingBox()
   if p.ToMM(box.GetLeft())<100.6 or p.ToMM(box.GetRight())>139.4 or p.ToMM(box.GetTop())<100.6 or p.ToMM(box.GetBottom())>259.4:continue
   if any(box.Intersects(r) for r in obstacles[layer]):continue
   identify(t);b.Add(t);box.Inflate(p.FromMM(.2));obstacles[layer].append(box)
   labels.append({'text':message,'layer':b.GetLayerName(layer),'xy_mm':[xx,yy],'height_mm':size});return
  raise RuntimeError('No clear legend position: '+message)
 text('ARDF80-NG',20,86,p.B_SilkS,1.2);text('Rev A',20,89,p.B_SilkS,1.0);text('PROTOTYPE',20,92,p.B_SilkS,1.0)
 text('HW VALIDATION REQUIRED',20,95,p.B_SilkS,.8)
 for msg,x,y in [('LOOP J4',19.5,3),('W1 1/2',8.5,5),('RX 3/4',8.5,7.54),('VR 5*/6',21.5,10.08),('SH 7 ONLY',21.5,13.5),('E-ANT J9',32,4),('J10 V/R',7,45),('CELL +1 -2',30,133),('USB CHARGE',33,151),('HEADPHONES',9,155),('TP4 SHIELD',29,151)]:text(msg,x,y,p.B_SilkS)
 for ref in ['CT1','CT2','RV2','RV4']:
  f=fps[ref];x=p.ToMM(f.GetPosition().x)-100;y=p.ToMM(f.GetPosition().y)-100;text(ref,x,y-5.5,p.F_SilkS)
 for ref,label in [('TP1','TP1 USB5V'),('TP12','TP12 GND'),('TP2','TP2 BAT'),('TP3','TP3 3V0'),('TP5','TP5 S0'),('TP6','TP6 S1'),('TP13','TP13 14M'),('TP14','TP14 TUNE'),('TP15','TP15 REF'),('TP17','TP17 VR'),('TP18','TP18 JFET')]:
  f=fps[ref];x=p.ToMM(f.GetPosition().x)-100;y=p.ToMM(f.GetPosition().y)-100;text(label,x,y+2.5,p.B_SilkS)
 # Clear obsolete unrouted status without changing outline/floorplan guides.
 for d in b.GetDrawings():
  if hasattr(d,'GetText') and d.GetText().startswith('M6 CORRECTION /'):d.SetText('Rev A PROTOTYPE / M6 GEOMETRY / FULLY ROUTED')
 title=b.GetTitleBlock();title.SetTitle('ARDF80-NG Rev A PROTOTYPE');title.SetRevision('Rev A');title.SetComment(0,'Hardware validation required; M7C prototype fabrication release.')
 p.ZONE_FILLER(b).Fill(b.Zones())
 generated=ROOT/'build/m7c/generated.kicad_pcb';p.SaveBoard(str(generated),b)
 out.write_bytes(generated.read_bytes())
 if out.parent!=PROJECT:
  out.with_suffix('.kicad_pro').write_bytes((PROJECT/'ardf80-ng.kicad_pro').read_bytes());(out.parent/'fp-lib-table').write_text((PROJECT/'fp-lib-table').read_text().replace('${KIPRJMOD}',str(PROJECT)))
 (ROOT/'build/m7c/finalization.json').write_text(json.dumps({'baseline':BASELINE,'tracks_changed':0,'vias_added':stitches,'reason':'LDO/input-cap return crossovers: tie local front/back ground closer to the regulator without changing routed tracks.','silkscreen':labels},indent=2)+'\n')
 print('Finalized preview:',out,'; two protected-ground stitches; no track/pad/placement changes.')
if __name__=='__main__':main()
