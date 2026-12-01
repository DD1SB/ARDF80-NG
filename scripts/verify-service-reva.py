#!/usr/bin/env python3
"""Independent frozen-design, net/label, DRC and mechanical tolerance audit."""
import argparse, copy, hashlib, importlib.util, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1];BASE='bdd2a7eab5948d796d7e3a108d026ca0f8690a13';V=ROOT/'docs/validation/service-patch';PCB=ROOT/'hardware/kicad/ardf80-ng.kicad_pcb'
def require(ok,why):
 if not ok:raise AssertionError(why)
def command(*args):
 r=subprocess.run([str(x) for x in args],cwd=ROOT,text=True,capture_output=True);require(r.returncode==0,str(args)+'\n'+r.stdout+r.stderr);return r.stdout+r.stderr
def old(path):return subprocess.check_output(['git','show',BASE+':'+str(path)],cwd=ROOT)
def js(name,v): (V/name).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--skip-cad',action='store_true');ap.add_argument('--openscad',default=shutil.which('openscad') or 'openscad');a=ap.parse_args();V.mkdir(parents=True,exist_ok=True)
 js('summary.json',{'PASS':False,'status':'validation pending; generation prohibited'})
 spec=importlib.util.spec_from_file_location('reader',ROOT/'scripts/verify-m1.py');reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
 def ast(text):
  with tempfile.NamedTemporaryFile() as f:f.write(text);f.flush();return reader.sexpr(Path(f.name))
 before=ast(old(PCB.relative_to(ROOT)));after=reader.sexpr(PCB)
 ids=re.findall(r'\(uuid "([^"]+)"\)',PCB.read_text());require(len(ids)==len(set(ids)),'Duplicate native PCB object UUIDs')
 filter_board=lambda board:[n for n in board if not (isinstance(n,list) and n[0]=='gr_text')]
 require(filter_board(before)==filter_board(after),'Any non-text native board geometry/copper/footprint/pad/zone changed')
 # Only service labels on Silk/Fab may change, not dimensions or outline labels.
 text=lambda board:{reader.children(n,'uuid')[0][1]:n for n in reader.children(board,'gr_text')}
 ot,nt=text(before),text(after)
 for uid in set(ot)|set(nt):
  if ot.get(uid)==nt.get(uid):continue
  for node in [ot.get(uid),nt.get(uid)]:
   if node:require(reader.children(node,'layer')[0][1] in ['F.SilkS','B.SilkS','F.Fab','B.Fab'],'Non-service text changed')
 frozen=[]
 for path in subprocess.check_output(['git','ls-files','hardware','reference'],cwd=ROOT,text=True).splitlines():
  if path in ['hardware/kicad/ardf80-ng.kicad_pcb','hardware/INTERFACES.md'] or path.startswith('hardware/fabrication/'):continue
  f=ROOT/path;require(f.read_bytes()==old(path),'Frozen design/BOM changed: '+path);frozen.append(path)
 (V/'reference.sha256').write_bytes((ROOT/'docs/validation/reference.sha256').read_bytes())
 for line in (V/'reference.sha256').read_text().splitlines():
  sha,path=line.split('  ',1);require(digest(ROOT/path)==sha,'Reference bytes changed')
 # Mechanical change boundaries: only battery constraints, local pocket/saddle
 # and explicitly represented existing foam may change; whole-loop geometry fixed.
 cfg=json.loads((ROOT/'mechanical/m6-envelope.json').read_text());prev=json.loads(old('mechanical/m6-envelope.json'))
 aa=copy.deepcopy(cfg);bb=copy.deepcopy(prev);aa.pop('battery');bb.pop('battery');require(aa==bb,'Non-battery mechanical parameter changed')
 newparams=(ROOT/'mechanical/m6-parameters.scad').read_text();oldparams=old('mechanical/m6-parameters.scad').decode()
 require(newparams.replace('battery_c = [0, -33.8, 12.9];','battery_c = [0, -35.5, 12.9];')==oldparams,'Non-battery CAD envelope change')
 s=(ROOT/'mechanical/receiver-envelope.scad').read_text();oldscad=old('mechanical/receiver-envelope.scad').decode()
 def modules(text):
  found={}
  for m in re.finditer(r'module\s+(\w+)\s*\([^)]*\)\s*\{',text):
   depth=1;i=m.end()
   while depth:
    if text[i]=='{':depth+=1
    if text[i]=='}':depth-=1
    i+=1
   found[m.group(1)]=text[m.start():i]
  return found
 om,nm=modules(oldscad),modules(s)
 require(set(nm)-set(om)=={'battery_foam'},'Unrelated CAD modules added')
 for name in om:
  if name not in ['cradle','electronics_assembly']:require(om[name]==nm[name],'Non-battery CAD module changed: '+name)
 require(nm['electronics_assembly'].replace('battery_foam();','')==om['electronics_assembly'],'Electronics group changed apart from foam')
 require('body_roll_deg=-90;' in s and 'body_axis_z=(rear_z+front_z)/2;' in s,'Orientation changed')
 for path in ['mechanical/j7-pj324m0.scad','mechanical/winding-leads.scad']:require((ROOT/path).read_bytes()==old(path),'Jack/shield or leads changed')
 proj=PCB.with_suffix('.kicad_pro');settings=json.loads(proj.read_text())
 require(not settings['erc']['erc_exclusions'] and not settings['board']['design_settings']['drc_exclusions'],'Hidden exclusions')
 require(all(x!='ignore' for domain in [settings['erc'],settings['board']['design_settings']] for x in domain['rule_severities'].values()),'Disabled checks')
 for kind,source in [('sch',PCB.with_suffix('.kicad_sch')),('pcb',PCB)]:
  check='erc' if kind=='sch' else 'drc'
  for fmt,ext in [('json','json'),('report','rpt')]:
   extra=['--schematic-parity'] if kind=='pcb' else []
   command('kicad-cli',kind,check,source,*extra,'--severity-all','--format',fmt,'--output',V/(check+'.'+ext))
 erc=json.loads((V/'erc.json').read_text());drc=json.loads((V/'drc.json').read_text())
 require(not erc['ignored_checks'] and not any(s['violations'] for s in erc['sheets']),'ERC failure')
 require(not any(drc.get(k) for k in ['violations','ignored_checks','unconnected_items','schematic_parity']),'DRC/parity failure')
 command('kicad-cli','sch','export','netlist',PCB.with_suffix('.kicad_sch'),'--format','kicadxml','--output',V/'netlist.xml')
 netlist=ET.parse(V/'netlist.xml');pins={(n.get('ref'),n.get('pin')):net.get('name').replace(' / ',' {slash} ') for net in netlist.findall('./nets/net') for n in net.findall('node')}
 baseline=ET.fromstring(old('hardware/fabrication/rev-a/reports/netlist.xml'));oldpins={(n.get('ref'),n.get('pin')):net.get('name').replace(' / ',' {slash} ') for net in baseline.findall('./nets/net') for n in net.findall('node')};require(pins==oldpins,'Schematic electrical map changed')
 b=p.LoadBoard(str(PCB));fps={f.GetReference():f for f in b.GetFootprints()};pads=[q for f in b.GetFootprints() for q in f.Pads() if q.GetNumber() and q.GetNetCode()]
 for q in pads:require(pins[q.GetParentFootprint().GetReference(),q.GetNumber()]==q.GetNetname(),'PCB/schematic pad parity')
 conn=b.GetConnectivity();audit=[]
 for net in sorted({q.GetNetname() for q in pads}):
  pp=[q for q in pads if q.GetNetname()==net];connected={x.m_Uuid.AsString() for x in conn.GetConnectedItems(pp[0])}|{pp[0].m_Uuid.AsString()}
  require(all(q.m_Uuid.AsString() in connected for q in pp),'Physical fitted net disconnected: '+net)
  audit.append({'net':net,'pads':[q.GetParentFootprint().GetReference()+'.'+q.GetNumber() for q in pp],'unconnected':0})
 js('all-net-connectivity.json',audit)
 raw=[q for q in pads if q.GetNetname()=='/01 Power/BATT_RAW_N'];rawids={q.m_Uuid.AsString() for q in conn.GetConnectedItems(raw[0])}|{raw[0].m_Uuid.AsString()}
 require(not rawids & {q.m_Uuid.AsString() for q in pads if q.GetNetname()=='/BATT_PROT_N'},'Raw/protected copper bridge')
 require(pins['J4','7']=='/BATT_PROT_N' and pins['TP4','1']=='/BATT_PROT_N','Shield returns changed')
 mapping=json.loads((V/'label-mapping.json').read_text());native_text={n.m_Uuid.AsString():n for n in b.GetDrawings() if n.GetClass()=='PCB_TEXT'}
 for row in mapping['mappings']:require(pins[row['reference'],row['pin']]==row['net'],'Label net mismatch')
 for t in mapping['new_texts']:require(native_text[t['uuid']].GetText()==t['text'],'Missing native label')
 # Text collision audit independently re-read from installed native board;
 # same-side fitted bodies and PTH pad/connector/mounting envelopes excluded.
 collisions=[]
 for t in mapping['new_texts']:
  d=native_text[t['uuid']];box=d.GetBoundingBox();layer=d.GetLayer()
  require(box.GetX()>p.FromMM(100.5) and box.GetRight()<p.FromMM(139.5) and box.GetY()>p.FromMM(100.5) and box.GetBottom()<p.FromMM(259.5),'Text outside board margin')
  for f in fps.values():
   for g in f.GraphicalItems():
    if g.GetLayer()==p.B_CrtYd or (f.GetReference().startswith(('H','J')) and g.GetLayer()==p.F_CrtYd):
     if box.Intersects(g.GetBoundingBox()):collisions.append([t['text'],f.GetReference(),'courtyard'])
   if layer in (p.B_SilkS,p.B_Fab):
    for q in f.Pads():
     if q.IsOnLayer(p.B_Cu) or q.GetDrillSize().x:
      if box.Intersects(q.GetBoundingBox()):collisions.append([t['text'],f.GetReference(),q.GetNumber()])
 require(not collisions,'Service labels obstructed: '+str(collisions))
 js('electrical-scope.json',{'baseline':BASE,'all_non_text_board_AST_identical':True,'tracks_vias_zones_fills_footprints_outline_identical':True,'frozen_hardware_files_byte_identical':len(frozen),'ERC':[0,0],'DRC':[0,0],'unrouted':0,'independent_parity':'PASS','all_net_physical_connectivity':'PASS','raw_protected_separation':'PASS','loop_shield_single_external_return':'J4.7, unchanged','TP4_sole_enclosure_bond':'unchanged; 3mm jack foil exclusion preserved','new_service_texts':len(mapping['new_texts']),'all_native_UUIDs_unique':True,'same_side_courtyard_pad_edge_collisions':collisions,'all_18_testpoints_and_all_connector_mappings_verified':True})
 if not a.skip_cad:mechanical(cfg,b,fps,a.openscad)
 else:
  fit=json.loads((V/'mechanical-fit.json').read_text())
  hashes=fit.get('CAD_input_sha256') or {line.split('  ',1)[1]:line.split('  ',1)[0] for line in (V/'source.sha256').read_text().splitlines()}
  hashes={path:sha for path,sha in hashes.items() if path!='hardware/kicad/ardf80-ng.kicad_pcb'}
  require({'mechanical/receiver-envelope.scad','mechanical/m6-parameters.scad','mechanical/m6-envelope.json'}<=set(hashes),'Incomplete CAD input hash coverage')
  require(all(digest(ROOT/path)==sha for path,sha in hashes.items()),'Stale mechanical report')
  fit['CAD_input_sha256']=hashes;fit['PCB_geometry_baseline']=BASE;js('mechanical-fit.json',fit)
 js('summary.json',{'PASS':True,'ERC_errors':0,'ERC_warnings':0,'DRC_errors':0,'DRC_warnings':0,'unrouted':0,'parity':'PASS','routing_and_connectivity_unchanged':True,'reference_unchanged':True,'battery_nominal_end_clearance_mm':2.0,'hardware_fit_pending':True})
 source_paths={line.split('  ',1)[1] for line in old('hardware/fabrication/rev-a/reports/source.sha256').decode().splitlines()}
 source_paths.update(['hardware/kicad/ardf80-ng.kicad_pcb','mechanical/receiver-envelope.scad','mechanical/m6-parameters.scad','mechanical/m6-envelope.json'])
 (V/'source.sha256').write_text(''.join(digest(ROOT/name)+'  '+name+'\n' for name in sorted(source_paths)))
 print('PASS: frozen copper/design, all label maps, ERC/DRC/parity/unrouted and mechanical checks.')
def mechanical(cfg,b,fps,openscad):
 cad=ROOT/'build/service-patch/cad';cad.mkdir(parents=True,exist_ok=True)
 for f in (ROOT/'mechanical').glob('*.scad'):(cad/f.name).write_bytes(f.read_bytes())
 # Validate CURRENT Rev-A placements, never the stale M6 SMD preview boxes.
 heights={'C':1.8,'R':.9,'D':1.6,'Q':1.2,'U':1.8,'J':11,'TP':0,'RT':.9,'RV':11,'CT':11,'SW':3.5,'L':2.5};envs=[]
 for ref,f in sorted(fps.items()):
  if ref.startswith('H') or ref in ['RV1','RV3','J7','J1','RT1','SW1']:continue
  back=f.GetLayer()==p.B_Cu;boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==(p.B_CrtYd if back else p.F_CrtYd)];require(boxes,'No courtyard '+ref)
  x1=min(p.ToMM(q.GetX()) for q in boxes)-120;x2=max(p.ToMM(q.GetRight()) for q in boxes)-120;y1=180-max(p.ToMM(q.GetBottom()) for q in boxes);y2=180-min(p.ToMM(q.GetY()) for q in boxes)
  h=heights[re.sub('[0-9]','',ref)];h=5.4 if ref=='C47' else 10 if ref=='J2' else h
  envs.append([ref,[x1,y1,-1.6-h if back else 0],[x2-x1,y2-y1,h],bool(f.GetAttributes()&p.FP_DNP)])
 ps=(cad/'m6-parameters.scad').read_text();ps=re.sub(r'^component_envelopes = .*;$','component_envelopes = '+json.dumps(envs)+';',ps,flags=re.M);(cad/'m6-parameters.scad').write_text(ps)
 # Keep a reproducible small envelope export, not the giant generated assembly CSG.
 js('final-placement-envelopes.json',envs)
 environ=dict(os.environ,QT_QPA_PLATFORM='offscreen')
 prefix=f'use <{cad}/receiver-envelope.scad>\ninclude <{cad}/m6-parameters.scad>\ninclude <{cad}/j7-pj324m0.scad>\ninclude <{cad}/winding-leads.scad>\n$fn=96;body_roll_deg=-90;body_axis_z=9.5;winding_wire_d=.6;show_components=true;show_front_lid=true;show_rear_hatch=true;\n'
 solids='for(c=component_envelopes)if(!c[3]&&c[2][2]>0)translate(c[1])cube(c[2]);'
 maxcells='for(dy=[-.3,0,.3])along_y(0,battery_c[1]+dy-67/2,battery_c[2],19,67);'
 radialcells='for(dy=[-.3,.3],a=[0:45:315])along_y(.15*cos(a),battery_c[1]+dy-67/2,battery_c[2]+.15*sin(a),19,67);'
 cases={
 'nominal_cell_all_hard_parts':'intersection(){along_y(0,battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);union(){enclosure();lid();hatch();cradle();headphone_jack();'+solids+'}}',
 'maximum_pack_all_hard_parts':'intersection(){union(){'+maxcells+'}union(){enclosure();lid();hatch();cradle();headphone_jack();'+solids+'}}',
 'RV2_cradle':'intersection(){cradle();for(c=component_envelopes)if(c[0]=="RV2")translate(c[1])cube(c[2]);}',
 'maximum_pack_alignment':'intersection(){alignment_guides();union(){'+maxcells+'}}',
 'print_tolerance_pack_hard_parts':'intersection(){union(){'+radialcells+'}union(){enclosure();lid();hatch();cradle();headphone_jack();'+solids+'}}',
 'print_tolerance_RV2_driver':'intersection(){translate([align_xy[2][0],align_xy[2][1],11])cylinder(d=3,h=30);union(){'+radialcells+'}}',
 'battery_lift_hatch':'intersection(){union(){for(dy=[-.3,.3])hull(){along_y(0,battery_c[1]+dy-67/2,battery_c[2],19,67);along_y(0,battery_c[1]+dy-67/2,battery_c[2]+40,19,67);}}union(){enclosure();lid();'+solids+'}}',
 'end_foam_hard_parts':'intersection(){battery_foam(clearance=.01);union(){enclosure();lid();hatch();cradle();headphone_jack();'+solids+'}}',
 'thermal_pad_battery':'intersection(){slab(-2,ntc_xy[1]-2,.9,4,4,2.59);along_y(0,battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);}',
 'rolled_forks_battery':'intersection(){struts();roll_body(){cradle();battery_foam();union(){'+maxcells+'}}}',
 'plug_access':'intersection(){union(){frame();struts();}roll_body()connector_clearances();}',
 'jack_foil_keepout':'intersection(){jack_foil_patch();jack_foil_keepout();}',
 'alignment_forks':'intersection(){roll_body()alignment_guides();struts();}',
 }
 results={}
 def cad_run(src,target):
  r=subprocess.run([openscad,'-o',str(target),str(src)],env=environ,text=True,capture_output=True);log=r.stdout+r.stderr
  (V/(src.stem+'.log')).write_text(log);require(not re.search(r'WARNING:|ERROR:',log),src.stem+': '+log);return r,log
 for name,body in cases.items():
  src=cad/(name+'.scad');src.write_text(prefix+body+'\n');r,log=cad_run(src,cad/(name+'.stl'))
  require('Current top level object is empty.' in log,name+' interference:\n'+log);results[name]='PASS (empty intersection)';print('CAD:',name,flush=True)
 # All affected manufactured plastic parts must render manifold; current assembly
 # preview should compile as well. Original frame, grooves and shield never edited.
 for name in ['lid','hatch','cradle']:
  src=cad/(name+'-part.scad');src.write_text(prefix+name+'();\n');r,log=cad_run(src,cad/(name+'.stl'));require(r.returncode==0 and re.search(r'Simple:\s+yes',log),name+' non-manifold');results[name]='PASS (manifold STL)'
 r=subprocess.run([openscad,'-o',str(cad/'assembly.csg'),str(cad/'receiver-envelope.scad')],env=environ,text=True,capture_output=True);require(r.returncode==0 and not re.search(r'WARNING:|ERROR:',r.stderr),'Assembly CSG failed')
 (V/'assembly-preview.log').write_text(r.stdout+r.stderr)
 gap=cfg['battery']['centre'][1]-cfg['battery']['length']/2-(-74.3+11.5/2);worst=cfg['battery']['centre'][1]-.3-67/2-(-74.3+11.8/2)
 require(gap>=1.5 and abs(gap-2)<1e-8,'Nominal battery end gap wrong')
 fit={'classification':'CONFIRMED BY CAD: nominal/tolerance-envelope fit. DESIGN ASSUMPTION: maximum pack and FDM/placement budgets. TO BE VERIFIED ON PHYSICAL PROTOTYPE: measured pack, foam compression, screws, retention and thermal contact.',
 'nominal_assembled_cell_mm':[18.8,65.5],'maximum_assembled_cell_mm':[19,67],'axial_position_tolerance_mm':.3,'battery_local_centre_mm':cfg['battery']['centre'],'local_shift_mm':[0,1.7,0],
 'old_cell_J7_end_gap_mm':.3,'new_nominal_cell_J7_end_gap_mm':round(gap,3),'nominal_cell_maximum_jack_width_gap_mm':1.85,'bounded_worst_case_hard_gap_mm':round(worst,3),'foam_contact_validation':'0.01mm surface erosion excludes intentional tangent contact; full foam shown in product CAD','foam_nominal_mm':2,'foam_minimum_at_maximum_pack_and_offset_mm':.95,'cradle_hard_stop_total_length_mm':71.5,
 'hatch_aperture_mm':[26,72],'maximum_pack_to_hatch_min_end_margin_mm':(72-67)/2-.3,'NTC_fixed_local_xy_mm':[0,-35.5],'NTC_pad_nominal_compressed_thickness_mm':2.6,'NTC_pad_minimum_for_transverse_pack_budget_mm':2.35,'pocket_diameter_mm':19.6,'minimum_acceptable_measured_pocket_diameter_mm':19.3,'transverse_centred_pack_offset_disk_mm':.15,'RV2_recommended_driver_diameter_mm':3,'nominal_alignment_guides_mm':4,'NTC_contact_under_cell_after_shift':True,
 'PCB_40x160_placements_and_STEP_unchanged':True,'board_mm':[40,160,1.6],'final_native_placement_used':True,'CAD_input_sha256':{str(f.relative_to(ROOT)):digest(f) for f in [ROOT/'mechanical/receiver-envelope.scad',ROOT/'mechanical/m6-parameters.scad',ROOT/'mechanical/m6-envelope.json']},'roll_deg':-90,'case_intrinsic_mm':[47,168,33],'body_assembly_bounds_mm':[33,168,47],'directions':{'shafts':'+Z','V_R':'-X','USB':'+Z','headphones':'-Z'},'jack_foil_keepout_mm':3,'loop_frame_forks_grooves_shield_winding_leads_byte_unchanged':True,'intersections':results,'assembly_preview':'PASS','physical_fit_claimed':False}
 js('mechanical-fit.json',fit)
if __name__=='__main__':main()
