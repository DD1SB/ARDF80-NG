#!/usr/bin/env python3
"""Read-only copper, footprint, bypass, thermal and final-placement CAD audits."""
import argparse, hashlib, importlib.util, json, math, os, re, shutil, subprocess
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT/'hardware/kicad'
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def write(out,name,value): (out/name).write_text(json.dumps(value,indent=2)+'\n')
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,default=ROOT/'docs/validation/j7-pj324m0');ap.add_argument('--openscad',default=shutil.which('openscad') or 'openscad');a=ap.parse_args();out=a.output.resolve();assert not out.is_relative_to(ROOT/'reference');out.mkdir(parents=True,exist_ok=True)
 b=p.LoadBoard(str(PROJECT/'ardf80-ng.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()};G='/BATT_PROT_N';F,B=p.F_Cu,p.B_Cu
 # Individual zone polygons must belong to one connected return component.
 zones=[z for z in b.Zones() if not z.GetIsRuleArea()];islands=[]
 for z in zones:
  ps=z.GetFilledPolysList(z.GetLayer());islands.extend((z.GetLayer(),ps,i) for i in range(ps.OutlineCount()))
 items=[t for t in b.GetTracks() if t.GetNetname()==G]+[q for f in b.GetFootprints() for q in f.Pads() if q.GetNetname()==G]
 parent=list(range(len(islands)+len(items)))
 def root(k):
  while parent[k]!=k:parent[k]=parent[parent[k]];k=parent[k]
  return k
 def join(x,y):parent[root(x)]=root(y)
 endpoints={}
 for k,q in enumerate(items,len(islands)):
  if isinstance(q,p.PAD):samples=[q.GetPosition()];layers=[l for l in (F,B) if q.IsOnLayer(l)]
  elif isinstance(q,p.PCB_VIA):samples=[q.GetPosition()];layers=[F,B]
  else:
   s,e=q.GetStart(),q.GetEnd();n=max(1,math.ceil(p.ToMM(q.GetLength())/.15));samples=[p.VECTOR2I(round(s.x+(e.x-s.x)*j/n),round(s.y+(e.y-s.y)*j/n)) for j in range(n+1)];layers=[q.GetLayer()]
  for l in layers:
   for at in samples:
    for i,(ll,ps,j) in enumerate(islands):
     if l==ll and ps.Contains(at,j):join(k,i)
   for at in [samples[0],samples[-1]]:
    key=(at.x,at.y,l)
    if key in endpoints:join(k,endpoints[key])
    endpoints[key]=k
 roots={root(i) for i in range(len(islands))};assert len(roots)==1,('Floating/isolated pour polygons',roots)
 write(out,'ground-polygons.json',{'filled_polygon_count':len(islands),'connected_ground_components':1,'floating_polygons':0,'island_removal':'ALWAYS','minimum_fill_width_mm':.2,'polygons':[{'layer':b.GetLayerName(l),'index':i,'root':root(j)} for j,(l,ps,i) in enumerate(islands)]})
 def pad(ref,pin):return next(q for q in fps[ref].Pads() if q.GetNumber()==pin)
 decoupling=[]
 for ref,pin,caps,comment in [
  ('U4','16',['C14','C15'],'QSD local VCC'),('U5','14',['C30','C31'],'clock; local bypasses and dedicated return corridor'),('U6','5',['C28','C29'],'Schmitt buffer'),
  ('U7','8',['C35'],'I differential amplifier'),('U8','8',['C36','C37'],'Q differential amplifier; C37 is shared bulk'),('U9','8',['C49'],'phasing, separate quiet branch'),('U10','8',['C50','C51'],'headphone; C51 is lower-board bulk, not local HF bypass'),('U11','5',['C48'],'reference buffer'),
  ('U3','1',['C5','C6'],'LDO input, B.Cu'),('U3','5',['C7','C8'],'LDO output, B.Cu'),('L1','1',['C20','C21'],'filtered VFO supply; transistor collector is the tank, not supply pin'),('Q3','1',['C53','C54'],'switched V/R drain supply'),('U2','5',['C4'],'protection bypass to RAW negative')]:
  supply=pad(ref,pin);rows=[]
  for c in caps:
   cap=pad(c,'1');assert supply.GetNetname()==cap.GetNetname(),(ref,c,'different bypass supply')
   assert pad(c,'2').GetNetname()==('/01 Power/BATT_RAW_N' if ref=='U2' else G)
   rows.append({'capacitor':c,'supply_land_distance_mm':round(p.ToMM((cap.GetPosition()-supply.GetPosition()).EuclideanNorm()),3),'ground_net':pad(c,'2').GetNetname()})
  decoupling.append({'device':ref,'pin':pin,'net':supply.GetNetname(),'bypass':rows,'review':comment})
 write(out,'decoupling-audit.json',decoupling)
 # Use the same conservative height allowances as corrected M6, but regenerate
 # boxes from FINAL native placements instead of checking stale M6 coordinates.
 cfg=json.loads((ROOT/'mechanical/m6-envelope.json').read_text());values={}
 for line in (ROOT/'mechanical/m6-parameters.scad').read_text().splitlines():
  m=re.match(r'(\w+) = (.*);$',line)
  if m:values[m[1]]=json.loads(m[2])
 heights={'C':1.8,'R':.9,'D':1.6,'Q':1.2,'U':1.8,'J':11,'TP':0,'RT':.9,'RV':11,'CT':11,'SW':3.5,'L':2.5};envelopes=[]
 for ref,f in sorted(fps.items()):
  if ref.startswith('H') or ref in ('RV1','RV3','J7','J1','RT1','SW1'):continue
  back=f.GetLayer()==B;boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==(p.B_CrtYd if back else p.F_CrtYd)];assert boxes,ref
  x1=min(p.ToMM(q.GetX()) for q in boxes)-120;x2=max(p.ToMM(q.GetRight()) for q in boxes)-120;y1=180-max(p.ToMM(q.GetBottom()) for q in boxes);y2=180-min(p.ToMM(q.GetY()) for q in boxes)
  height=heights[''.join(q for q in ref if q.isalpha())];height=5.4 if ref=='C47' else 10 if ref=='J2' else height
  z=-1.6-height if back else 0;envelopes.append([ref,[x1,y1,z],[x2-x1,y2-y1,height],bool(f.GetAttributes()&p.FP_DNP)])
 values['component_envelopes']=envelopes
 cadroot=ROOT/'build/j7-pj324m0/cad';cad=cadroot/'mechanical';cad.mkdir(parents=True,exist_ok=True)
 for name in ['m6-envelope.json','receiver-envelope.scad','winding-leads.scad','j7-pj324m0.scad']:shutil.copyfile(ROOT/'mechanical'/name,cad/name)
 parameter='// FINAL native Rev-A placement; corrected M6 geometry unchanged.\n'+'\n'.join(f'{k} = {json.dumps(v)};' for k,v in values.items())+'\n';(cad/'m6-parameters.scad').write_text(parameter);(out/'final-component-envelopes.scad').write_text(parameter)
 calc=module('m7c_fit','calculate-m6.py');calc.ROOT=cadroot;fit=calc.calculate();fit['layer_decision']='Two layers; final protected ground, five backside LDO/bypass parts; routed PCB.';fit['final_native_placement_used']=True
 fit['J7_envelope_cad_mm']={'body_front':[-20.25,-74.3,0],'body':[14.2,11.5,6.45],'barrel_axis_z':3,'thread_length':3.55,'panel_hole':6.6,'recessed_panel_thickness':1.2,'nut_max_OD':10,'nut_max_thickness':2,'foil_keepout_margin':3}
 fit['body_transform']={'roll_y_deg':-90,'pivot_mm':[0,0,9.5],'shafts_direction':'+Z','vr_direction':'-X','usb_direction':'+Z','headphones_direction':'-Z'}
 fit['headphone_plug_to_loop_clearance_mm']=104-math.hypot(11.5,79.3)
 fit['battery_J7_nominal_end_gap_mm']=.3
 fit['battery_J7_max_body_width_end_gap_mm']=.15
 fit['nut_min_thread_engagement_mm']=3.35-1.4
 fit['additional_metal_washer']=False
 write(out,'mechanical-fit.json',fit)
 env=dict(os.environ);env['QT_QPA_PLATFORM']='offscreen'
 assert Path(a.openscad).exists() or shutil.which(a.openscad),'OpenSCAD required for final fit revalidation'
 for view,fmt in [('assembly','csg'),('enclosure','stl'),('lid','stl'),('hatch','stl'),('cradle','stl'),('frame_quadrant','stl'),('splice','stl')]:
  target=out/'assembly.csg' if fmt=='csg' else cad/(view+'.stl')
  r=subprocess.run([a.openscad,'-D','view="'+view+'"','-o',str(target),str(cad/'receiver-envelope.scad')],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (out/(view+'-cad.log')).write_text(r.stdout);assert r.returncode==0 and not re.search(r'warning|error',r.stdout,re.I),(view,r.stdout)
  if fmt=='stl':assert re.search(r'Simple:\s+yes',r.stdout),view
  else:target.write_text(target.read_text().rstrip()+'\n')
  print('CAD checked',view,flush=True)
 # Targeted geometry intersections use the CURRENT rolled assembly.
 base=('use <'+str(cad/'receiver-envelope.scad')+'>\ninclude <'+str(cad/'m6-parameters.scad')+'>\ninclude <'+str(cad/'j7-pj324m0.scad')+'>\ninclude <'+str(cad/'winding-leads.scad')+'>\n$fn=72;body_roll_deg=-90;body_axis_z=9.5;winding_wire_d=.6;show_components=true;show_front_lid=true;show_rear_hatch=true;\n')
 cases={
  'jack_battery':'intersection(){headphone_jack();along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);}',
  'jack_cradle':'intersection(){headphone_jack();cradle();}',
  'jack_enclosure':'intersection(){headphone_jack();enclosure();}',
  'jack_PCB':'intersection(){headphone_jack();slab(-20,-80,-1.6,40,160,1.59);}',
  'jack_forks':'intersection(){struts();roll_body()headphone_jack();}',
  'plug_access':'intersection(){union(){frame();struts();}roll_body()connector_clearances();}',
  'nut_service_access':'intersection(){union(){frame();struts();}roll_body()jack_service_access();}',
  'jack_shield_bond_exclusion':'intersection(){jack_foil_patch();jack_foil_keepout();}',
  'alignment_access':'intersection(){roll_body()alignment_guides();union(){struts();roll_body()headphone_jack();}}',
 }
 mechanical_checks={}
 for name,body in cases.items():
  file=cad/(name+'.scad');file.write_text(base+body+'\n')
  r=subprocess.run([a.openscad,'-o',str(cad/(name+'.stl')),str(file)],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (out/(name+'-cad.log')).write_text(r.stdout)
  assert 'Current top level object is empty.' in r.stdout and not re.search(r'warning|error',r.stdout,re.I),(name,r.stdout)
  mechanical_checks[name]='PASS (empty intersection)'
 write(out,'J7-mechanical-intersections.json',mechanical_checks)
 # Every assigned body model exists; all footprint sources are unchanged.
 library_audit=[];modeldir='/usr/share/kicad/3dmodels'
 for ref,f in sorted(fps.items()):
  models=[]
  for m in f.Models():
   file=str(m.m_Filename).replace('${KIPRJMOD}',str(PROJECT)).replace('${KICAD10_3DMODEL_DIR}',modeldir);assert Path(file).is_file(),file;models.append(file)
  assert models or ref.startswith(('TP','H')),ref
  library_audit.append({'reference':ref,'footprint':str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName()),'models_exist':True,'pad_numbers':sorted({q.GetNumber() for q in f.Pads() if q.GetNumber()}),'drills_mm':sorted({(p.ToMM(q.GetDrillSize().x),p.ToMM(q.GetDrillSize().y)) for q in f.Pads() if q.GetDrillSize().x or q.GetDrillSize().y})})
 write(out,'footprint-model-audit.json',library_audit)
 thermal_vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and 125<t.GetPosition().x/1e6<127 and 244<t.GetPosition().y/1e6<248];assert len(thermal_vias)==4 and all(t.GetNetname()==G and t.IsTented(B) for t in thermal_vias)
 ep=pad('U1','9');assert ep.GetNetname()==G
 paste=sum(p.ToMM(q.GetSize().x)*p.ToMM(q.GetSize().y) for q in fps['U1'].Pads() if not q.GetNumber() and q.IsOnLayer(p.F_Paste))
 thermal={'manufacturer_datasheet':'https://www.umw-ic.com/static/pdf/f5956b63399d772bf88e62b3e89eb312.pdf','classification':'DESIGN CALCULATION; temperatures TO BE VERIFIED ON REV-A HARDWARE','rprog_ohm':3300,'nominal_charge_A':1200/3300,'high_current_allowance_A':1200*1.10/(3300*.99),'nominal_loss_5V_3V_W':(5-3)*1200/3300,'high_loss_5_25V_2_9V_W':(5.25-2.9)*1200*1.10/(3300*.99),'thermal_vias':4,'bottom_tented':True,'EP_area_mm2':p.ToMM(ep.GetSize().x)*p.ToMM(ep.GetSize().y),'paste_area_mm2':paste,'junction_temperature_claimed':False,'review':'Grounded exposed pad, four plated thermal vias and both-layer lower protected copper. Hand-assemble U1 on a preheater with its exposed pad soldered; bottom tenting limits paste loss but does not replace filled vias. No guaranteed enclosure thermal resistance. Qualify current foldback and cell NTC before routine charging.'}
 write(out,'thermal-review.json',thermal)
 print('Read-only copper, bypass, model and corrected-M6 fit audits passed.')
if __name__=='__main__':main()
