#!/usr/bin/env python3
"""Add verified Rev-A service text only; never save/rewrite copper or footprints."""
import argparse, importlib.util, json, math, re, subprocess, uuid
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1];BASE='bdd2a7eab5948d796d7e3a108d026ca0f8690a13';PCB=ROOT/'hardware/kicad/ardf80-ng.kicad_pcb';V=ROOT/'docs/validation/service-patch'

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 V.mkdir(parents=True,exist_ok=True)
 subprocess.run(['kicad-cli','sch','export','netlist',str(PCB.with_suffix('.kicad_sch')),'--format','kicadxml','--output',str(ROOT/'build/service-patch/netlist.xml')],check=True,capture_output=True)
 tree=ET.parse(ROOT/'build/service-patch/netlist.xml');pins={(n.get('ref'),n.get('pin')):net.get('name').replace(' / ',' {slash} ') for net in tree.findall('./nets/net') for n in net.findall('node')}
 original=subprocess.check_output(['git','show',BASE+':hardware/kicad/ardf80-ng.kicad_pcb'],cwd=ROOT).decode()
 temp=ROOT/'build/service-patch/baseline.kicad_pcb';temp.write_text(original);b=p.LoadBoard(str(temp));fps={f.GetReference():f for f in b.GetFootprints()}
 G='/BATT_PROT_N';P='/01 Power/';L='/02 Loop {slash} momentary V-R sense/';Q='/04 QSD {slash} attenuation {slash} I-Q preamp/';F='/03 Analog VFO {slash} quadrature clock/';A='/05 Fixed phasing {slash} audio {slash} headphone/'
 maps={'J2':[('1','CELL+',P+'BATT_PROT_P','Positive cell terminal'),('2','CELL-RAW',P+'BATT_RAW_N','Raw cell negative; NOT GND')],
 'J4':[('1','W1•',L+'LOOP_W1_P','W1 dotted end'),('2','W1',G,'W1 other end'),('3','WRX1','/RF_P','W_RX end 1 (no dot assigned)'),('4','WRX2','/RF_N','W_RX end 2 (no dot assigned)'),('5','WVR•',L+'VR_WIND_HI','W_VR dotted end'),('6','WVR',L+'VR_WIND_LO','W_VR other end'),('7','SHLD',G,'Only loop shield return'),('8','NC','unconnected-(J4-Pin_8-Pad8)','Spare; leave unwired')],
 'J9':[('1','E-ANT',L+'E_ANT','Electric antenna input'),('2','GND',G,'Protected receiver ground')],
 'J10':[('1','3V_A','/3V0_A','Analog 3.0 V to switch'),('2','VR_F',L+'VR_FEED','Switched V/R feed'),('3','VR_W',L+'VR_WIND_HI','Injection high to switch'),('4','VR_3V',L+'VR_3V','V/R switched supply return')],
 'J7':[('1','RING/GND',G,'Ring and threaded bushing: GND'),('2','SLEEVE-NC','unconnected-(J7-SLEEVE-Pad2)','Floating sleeve'),('3','SW-NC','unconnected-(J7-SLEEVE_NC-Pad3)','Sleeve NC switch unused'),('4','SW-NC','unconnected-(J7-TIP_NC-Pad4)','Tip NC switch unused'),('5','TIP/HP',A+'HP_AC','Tip: headphone AC output')]}
 tp_names=['USB5V','BATT+','3V0','GND/SHIELD','S0','S1','VCM','I+','I-','Q+','Q-','GND','CLK4X','TUNE','AVREF','SUM','VR_V','JFET_S']
 tp_nets=[P+'USB_5V',P+'BATT_PROT_P',P+'3V0_RX',G,'/QSD_S0','/QSD_S1',Q+'QSD_VCM',Q+'I_BB_P',Q+'I_BB_N',Q+'Q_BB_P',Q+'Q_BB_N',G,F+'VFO_MASTER',F+'TUNE_V',A+'VREF_AUDIO',A+'AUDIO_SUM',L+'VR_3V',L+'E_BUFFER']
 for i,(name,net) in enumerate(zip(tp_names,tp_nets),1):maps['TP'+str(i)]=[('1',name,net,'Test node '+name)]
 # All mappings must agree with independent native schematic export AND PCB pads.
 for ref,rows in maps.items():
  for pin,label,net,description in rows:
   assert pins[ref,pin]==net,(ref,pin,pins[ref,pin],net)
   assert {q.GetNetname() for q in fps[ref].Pads() if q.GetNumber()==pin}=={net}
 assert pins['TP18','1']==pins['Q3','2'],'JFET source semantic label'
 assert 'Define W1 dot at **J4.1**, W_VR dot at **J4.5**' in (ROOT/'docs/MILESTONE_5.md').read_text()
 controls={'RV1':'TUNE','RV3':'ATTEN','CT1':'LOOP','CT2':'FREQ HI','RV2':'SPAN','RV4':'V/R'}
 # Remove only old standalone service labels. Brand/prototype and all footprint
 # graphics remain intact. New texts are on the unpopulated rear service face,
 # legible after rear-cover removal, rather than under the front battery/pots.
 delete=[]
 keep={'ARDF80-NG','Rev A','PROTOTYPE','HW VALIDATION REQUIRED'}
 for d in list(b.GetDrawings()):
  if d.GetClass()=='PCB_TEXT' and d.GetLayer() in (p.F_SilkS,p.B_SilkS) and d.GetText() not in keep:
   delete.append(d.m_Uuid.AsString())
 obstacles={p.B_SilkS:[],p.B_Fab:[]};placed={p.B_SilkS:[],p.B_Fab:[]}
 for f in b.GetFootprints():
  # PTH lands/holes and actually fitted B-side bodies constrain the rear face.
  for q in f.Pads():
   if q.IsOnLayer(p.B_Cu) or q.GetDrillSize().x:
    obstacles[p.B_SilkS].append(q.GetBoundingBox());obstacles[p.B_Fab].append(q.GetBoundingBox())
  for g in f.GraphicalItems():
   if g.GetLayer()==p.B_CrtYd:obstacles[p.B_SilkS].append(g.GetBoundingBox());obstacles[p.B_Fab].append(g.GetBoundingBox())
  for t in [f.Reference(),f.Value()]:
   if t.GetLayer()==p.B_SilkS and t.IsVisible():obstacles[p.B_SilkS].append(t.GetBoundingBox())
 for d in b.GetDrawings():
  if d.GetClass()=='PCB_TEXT' and d.GetLayer() in placed and d.m_Uuid.AsString() not in delete:obstacles[d.GetLayer()].append(d.GetBoundingBox())
 # NPTH and connector courtyards must remain clear, including on Fab.
 for f in b.GetFootprints():
  if f.GetReference().startswith('H'):
   for g in f.GraphicalItems():
    if g.GetLayer()==p.F_CrtYd:
     for layer in obstacles:obstacles[layer].append(g.GetBoundingBox())
  if f.GetReference().startswith('J'):
   for g in f.GraphicalItems():
    if g.GetLayer()==p.F_CrtYd:
     for layer in obstacles:obstacles[layer].append(g.GetBoundingBox())
 def free(box,layer):
  pad=p.FromMM(.25);r=p.BOX2I(box.GetOrigin(),box.GetSize());r.Inflate(pad)
  if r.GetX()<p.FromMM(100.8) or r.GetRight()>p.FromMM(139.2) or r.GetY()<p.FromMM(100.8) or r.GetBottom()>p.FromMM(259.2):return False
  return not any(r.Intersects(k) for k in obstacles[layer]+placed[layer])
 added=[]
 def label(text,x,y,layer=p.B_SilkS,size=1.0,radius=5):
  t=p.PCB_TEXT(b);t.SetText(text);t.SetLayer(layer);t.SetTextSize(p.VECTOR2I(p.FromMM(size),p.FromMM(size)));t.SetTextThickness(p.FromMM(.15));t.SetMirrored(True)
  # This is only collision-checked TEXT placement, never a routing algorithm.
  candidates=[(0,0)]
  for dy in range(-int(radius*2),int(radius*2)+1):
   for dx in range(-int(radius*2),int(radius*2)+1):
    if dx or dy:candidates.append((dx*.5,dy*.5))
  candidates.sort(key=lambda q:(q[0]**2+q[1]**2,abs(q[0]),q[1],q[0]))
  for dx,dy in candidates:
   t.SetPosition(p.VECTOR2I(p.FromMM(x+dx),p.FromMM(y+dy)))
   if free(t.GetBoundingBox(),layer):break
  else:raise RuntimeError('No clear service text space: '+text)
  placed[layer].append(t.GetBoundingBox());uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'ardf80-ng/service-label/'+b.GetLayerName(layer)+'/'+text+'/'+str(x+dx)+'/'+str(y+dy)))
  added.append({'text':text,'layer':('B.SilkS' if layer==p.B_SilkS else 'B.Fab'),'x':x+dx,'y':y+dy,'size_mm':size,'uuid':uid,'requested_xy':[x,y]})
  b.Add(t)
 # J4 table has explicit pin numbers; its pad1 marker is immediately above land1.
 label('1',113,102.1,size=.9,radius=1)
 label('J4 LOOP',121,102.5,radius=1.5)
 for i,(pin,short,net,desc) in enumerate(maps['J4']):label(pin+' '+short,121,105+2*i,radius=1)
 label('1',129,104.3,size=1,radius=1)
 label('J9',134,112.3,radius=2)
 for i,(pin,short,net,desc) in enumerate(maps['J9']):label(pin+' '+short,134,114.5+2*i,radius=2)
 label('J10 V/R',108.5,145,radius=2)
 label('1',104,148,radius=1)
 for i,(pin,short,net,desc) in enumerate(maps['J10']):label(pin+' '+short,116,148+2.54*i,radius=1)
 label('J2',136,231.5,radius=2)
 label('1',135,232.8,radius=1.5)
 for i,(pin,short,net,desc) in enumerate(maps['J2']):label(pin+' '+short,125.5,237.5+2.3*i,radius=3)
 label('J7 HEADPHONES',117,243.5,radius=3)
 label('USB CHARGE',124.5,251,radius=4)
 label('A1',127,248,radius=3) # rear service marker beside the native A1 end
 # J3 is a documented DNP debug connector; still show its pin1 and net identities.
 label('J3 DNP',109,174,radius=2)
 label('1',111,173,size=1,radius=2)
 for i,(pin,net) in enumerate(sorted((pin,net) for (ref,pin),net in pins.items() if ref=='J3')):
  label('J3 '+pin+' '+net.rsplit('/',1)[-1],118,176+2*i,p.B_Fab,size=1,radius=3)
 for ref,name in controls.items():
  q=fps[ref].GetPosition();label(ref+' '+name,p.ToMM(q.x)- (8 if ref.startswith('RV') and ref in ('RV1','RV3') else 0),p.ToMM(q.y)-7,radius=5)
 for i,(name,net) in enumerate(zip(tp_names,tp_nets),1):
  ref='TP'+str(i);q=fps[ref].GetPosition();label(ref+' '+name,p.ToMM(q.x),p.ToMM(q.y)+3,radius=6)
 # Fuller Fab descriptions form rear-face service tables, without obstructing
 # mounted rear-side components. Separate Fab-only pages avoid Silk/Fab clutter.
 regions={'J2':(113,231),'J4':(119.5,184),'J9':(119.5,141),'J10':(119.5,151),'J7':(119.5,240)}
 for ref,(x,y) in regions.items():
  label(ref+' PIN FUNCTIONS',x,y,p.B_Fab,1.1,radius=3)
  for i,(pin,short,net,desc) in enumerate(maps[ref]):
   text=ref+' '+pin+' '+({'J4':{'1':'W1 dotted','2':'W1 other','3':'W_RX end 1','4':'W_RX end 2','5':'W_VR dotted','6':'W_VR other','7':'LOOP SHIELD ONLY','8':'NC / UNWIRED'},'J10':{'1':'3V0_A','2':'VR_FEED','3':'VR_WIND_HI','4':'VR_3V'}}.get(ref,{}).get(pin,short))
   label(text,x,y+2.8*(i+1),p.B_Fab,1,radius=7)
 label('J1 CHARGING ONLY',119.5,211,p.B_Fab,1.1,radius=2)
 for i,text in enumerate(['A1/A12/B1/B12/SH GND','A4/A9/B4/B9 USB5V','A5 CC1 / B5 CC2','DATA/SBU PINS NC']):label(text,119.5,213.3+2.3*i,p.B_Fab,1,radius=2)
 label('SW1 1 BATT_SW',119.5,116,p.B_Fab,1,radius=2)
 label('SW1 2 CELL+ / 3 NC',119.5,118.5,p.B_Fab,1,radius=2)
 assert pins['SW1','1']==P+'BATT_SW' and pins['SW1','2']==P+'BATT_PROT_P' and pins['SW1','3'].startswith('unconnected-')
 # Operate on the original text, keeping every non-text AST and native zone fill
 # byte-for-byte. The parser locates standalone gr_text blocks, not nested pads.
 spec=importlib.util.spec_from_file_location('r',ROOT/'scripts/verify-m1.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
 # Locate gr_text with balanced parenthesis scanning (strings correctly skipped).
 def spans(s):
  for m in re.finditer(r'\n\t\(gr_text\s',s):
   start=m.start();depth=0;quoted=False;escaped=False
   for i in range(m.start()+2,len(s)):
    c=s[i]
    if quoted:
     if escaped:escaped=False
     elif c=='\\':escaped=True
     elif c=='"':quoted=False
    elif c=='"':quoted=True
    elif c=='(':depth+=1
    elif c==')':
     depth-=1
     if depth==0:yield start,i+1;break
 for lo,hi in reversed(list(spans(original))):
  if any(uid in original[lo:hi] for uid in delete):original=original[:lo]+original[hi:]
 snippets=[]
 for q in added:
  snippets.append('\n\t(gr_text '+json.dumps(q['text'],ensure_ascii=False)+' (at '+str(q['x'])+' '+str(q['y'])+') (layer "'+q['layer']+'") (uuid "'+q['uuid']+'")\n\t\t(effects (font (size '+str(q['size_mm'])+' '+str(q['size_mm'])+') (thickness 0.15)) (justify mirror))\n\t)')
 new=original.rstrip()[:-1]+''.join(snippets)+'\n)\n'
 candidate=ROOT/'build/service-patch/labelled.kicad_pcb';candidate.write_text(new)
 reread=p.LoadBoard(str(candidate));assert len(reread.GetTracks())==len(b.GetTracks())
 # Include USB, DNP debug header and existing power-switch identities in the machine audit.
 maps['J3']=[(pin,net.rsplit('/',1)[-1],net,'DNP debug interface') for (ref,pin),net in sorted(pins.items()) if ref=='J3']
 maps['J1']=[(pin,'GND' if net==G else 'USB5V' if net==P+'USB_5V' else 'CC1' if pin=='A5' else 'CC2' if pin=='B5' else 'NC',net,'USB charging-only contact') for (ref,pin),net in sorted(pins.items()) if ref=='J1']
 maps['SW1']=[('1','BATT_SW',P+'BATT_SW','Receiver switched positive'),('2','CELL+',P+'BATT_PROT_P','Cell positive common'),('3','NC',pins['SW1','3'],'Unused switch throw')]
 rows=[{'reference':ref,'pin':pin,'label':name,'net':net,'description':desc} for ref,rs in maps.items() for pin,name,net,desc in rs]
 (V/'label-mapping.json').write_text(json.dumps({'source_commit':BASE,'verified_against':'fresh schematic XML and native PCB pads','mappings':rows,'control_labels':controls,'silk_service_face':'B.SilkS; rear cover removed, PCB/battery/controls remain installed','new_texts':added,'pin1':'existing rectangular lands plus rear-side numeral 1 for J2/J3/J4/J9/J10; J7 Fab pad identities; USB native A1 land and legend','M5_dot_rule':'J4.1 W1 and J4.5 W_VR dots, same winding circulation; W_RX has no invented dot','J7':'1 RING/bushing GND; 2 floating SLEEVE, 3/4 unused NC switches, 5 TIP HP_AC','same_side_bodies_pads_edges_text_checked':True},indent=2,ensure_ascii=False)+'\n')
 if a.apply:
  critical=lambda board:[n for n in board if not (isinstance(n,list) and n[0]=='gr_text' and r.children(n,'layer')[0][1] in ['F.SilkS','B.SilkS','F.Fab','B.Fab'])]
  assert critical(r.sexpr(PCB))==critical(r.sexpr(temp)), 'Refuse to overwrite changed non-service board design'
  PCB.write_text(new)
 print('Verified mappings; placed',len(added),'service texts;', 'applied' if a.apply else 'preview only')
if __name__=='__main__':main()
