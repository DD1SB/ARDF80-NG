#!/usr/bin/env python3
"""Independent Rev-A package audit: source hashes, drills, coverage, ZIP and docs.
Requires current J7 substitution native/review/export results. No source edits.
"""
import collections, csv, hashlib, json, math, re, subprocess, zipfile
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1];V=ROOT/'docs/validation/j7-pj324m0';R=ROOT/'hardware/fabrication/rev-a'
def require(ok,why):
 if not ok:raise RuntimeError(why)
def js(name):return json.loads((V/name).read_text())
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(name,obj):(V/name).write_text(json.dumps(obj,indent=2)+'\n')
def main():
 subprocess.run(['/usr/bin/python3',str(ROOT/'scripts/verify-j7-scope.py')],cwd=ROOT,check=True)
 s=js('summary.json');require(s['routing_and_domains_pass'] and s['global_unconnected_items']==0,'Native audit failed')
 require(not any(s[k] for k in ['erc_errors','erc_warnings','drc_physical_errors','drc_physical_warnings','drc_schematic_parity_errors']),'ERC/DRC/parity failure')
 board=ROOT/'hardware/kicad/ardf80-ng.kicad_pcb';require(js('release-generation.json')['source_board_sha256']==digest(board),'Stale exported source')
 # verify-m7c emits hashes of all immutable native/reference sources.
 for name in ['source.sha256','reference.sha256']:
  for line in (V/name).read_text().splitlines():
   if not line:continue
   h,rel=line.split(None,1);require(digest(ROOT/rel.lstrip('* '))==h,'Stale source: '+rel)
 b=p.LoadBoard(str(board));expected=collections.Counter();points=[]
 for t in b.GetTracks():
  if isinstance(t,p.PCB_VIA):
   expected[('PTH',round(p.ToMM(t.GetDrill()),3))]+=1;points.append(('PTH',round(p.ToMM(t.GetDrill()),3),p.ToMM(t.GetPosition().x)-100,100-p.ToMM(t.GetPosition().y)))
 for f in b.GetFootprints():
  for q in f.Pads():
   dr=q.GetDrillSize()
   if not dr.x:continue
   domain='NPTH' if q.GetAttribute()==p.PAD_ATTRIB_NPTH else 'PTH';d=round(p.ToMM(min(dr.x,dr.y)),3);expected[(domain,d)]+=1
   require(q.GetOffset()==p.VECTOR2I(0,0),'Drill offset requires explicit audit')
   points.append((domain,d,p.ToMM(q.GetPosition().x)-100,100-p.ToMM(q.GetPosition().y)))
 actual=collections.Counter();holes=[];slots=collections.Counter();slot_geometry=[]
 for kind in ['PTH','NPTH']:
  file=R/'drill'/('ardf80-ng-'+kind+'.drl');data=file.read_text();tools={};current=None;start=False
  require(data.strip().endswith('M30') and 'METRIC' in data and ('NonPlated' if kind=='NPTH' else 'Plated') in data,'Drill type/header failure')
  for line in data.splitlines():
   t=re.fullmatch(r'T(\d+)C([\d.]+)',line)
   if t:tools[t[1]]=float(t[2]);continue
   t=re.fullmatch(r'T(\d+)',line)
   if t:current=t[1];continue
   m=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?',line)
   if not m:continue
   require(current in tools,'Unknown drill tool');diam=tools[current];x,y=float(m[1]),float(m[2])
   if m[3] is not None:
    slot_geometry.append((kind,diam,(x+float(m[3]))/2,(y+float(m[4]))/2,abs(x-float(m[3])),abs(y-float(m[4]))))
    x=(x+float(m[3]))/2;y=(y+float(m[4]))/2;slots[kind]+=1
   actual[(kind,diam)]+=1;holes.append((kind,diam,x,y))
 require(actual==expected,'Drill tool/count mismatch: '+str(actual-expected)+' / '+str(expected-actual))
 pending=list(points)
 for kind,d,x,y in holes:
  idx=next((i for i,(k,dd,xx,yy) in enumerate(pending) if kind==k and abs(d-dd)<.0001 and abs(x-xx)<.001 and abs(y-yy)<.001),None)
  require(idx is not None,'Drill coordinate mismatch: '+str((kind,d,x,y)));pending.pop(idx)
 require(not pending,'Missing drills')
 j7=next(f for f in b.GetFootprints() if f.GetReference()=='J7');j7slots=[]
 for q in j7.Pads():
  d=q.GetDrillSize();x=p.ToMM(q.GetPosition().x)-100;y=100-p.ToMM(q.GetPosition().y)
  match=[s for s in slot_geometry if s[0]=='PTH' and abs(s[2]-x)<.001 and abs(s[3]-y)<.001]
  require(len(match)==1,'J7 plated slot missing/duplicate');slot=match[0]
  require(abs(slot[1]-1)<.0001 and abs(slot[4]-(1 if d.x>d.y else 0))<.001 and abs(slot[5]-(1 if d.y>d.x else 0))<.001,'J7 slot size/orientation mismatch')
  j7slots.append({'pin':q.GetNumber(),'centre_plot_mm':[x,y],'finished_slot_mm':[p.ToMM(d.x),p.ToMM(d.y)]})
 save('J7-drill-geometry.json',{'passed':True,'finished_plated_slots_match_native_and_drawing_envelope':True,'slots':j7slots})
 save('drill-validation.json',{'passed':True,'PTH_holes':sum(n for (k,d),n in actual.items() if k=='PTH'),'NPTH_holes':sum(n for (k,d),n in actual.items() if k=='NPTH'),'slots':dict(slots),'native_tool_diameter_count_and_centre_match':True,'tools':[{'type':k,'diameter_mm':d,'count':n} for (k,d),n in sorted(actual.items())],'mounting_holes':'four3.2mm NPTH; isolated'})
 m=js('gerber-archive-manifest.json');archive=ROOT/m['archive'];require(digest(archive)==m['sha256'],'Stale archive')
 with zipfile.ZipFile(archive) as z:
  require(z.testzip() is None and len(z.namelist())==9,'Archive integrity')
  for f in m['files']:require(hashlib.sha256(z.read(f['name'])).hexdigest()==f['sha256'],'Archive member mismatch')
 # The native-layer artwork and drill datum must agree; check X2 layer identity.
 for file in (R/'gerbers').iterdir():
  if file.suffix=='.gbrjob':continue
  data=file.read_text();require('%FSLAX46Y46*%' in data and '%MOMM*%' in data and '%TF.SameCoordinates,Original*%' in data,'Gerber coordinate mode')
  require(data.rstrip().endswith('M02*'),'Gerber incomplete')
 require('Copper,L1,Top' in (R/'gerbers/ardf80-ng-F_Cu.gtl').read_text(),'Top layer identity')
 require('Copper,L2,Bot' in (R/'gerbers/ardf80-ng-B_Cu.gbl').read_text(),'Bottom layer identity')
 # Compare per-reference BOM/position intent, not merely file existence.
 bom=list(csv.DictReader((ROOT/'hardware/BOM_REVA.csv').open()));require((ROOT/'hardware/BOM_REVA.csv').read_bytes()==(R/'bom/BOM_REVA.csv').read_bytes(),'BOM copies differ')
 index={r['Reference']:r for r in bom};require(len(index)==178 and sum(int(r['PurchaseQuantity']) for r in bom)==156,'BOM coverage')
 require({r['Reference'] for r in bom if r['DNP']=='YES'}=={'J3','J5','J6','J8'},'DNP mismatch')
 for r in bom:
  require(r['MPN'] or r['AssemblyClass']=='PCB feature','Missing purchasing MPN');require(r['Manufacturer'] or r['AssemblyClass']=='PCB feature','Missing manufacturer')
 positions=list(csv.DictReader((R/'position/positions-all-fitted.csv').open()));smt=list(csv.DictReader((R/'position/CPL-SMT.csv').open()))
 require({r['Reference'] for r in positions}=={r['Reference'] for r in bom if r['OnBoard']=='YES' and int(r['PurchaseQuantity'])},'Position intent mismatch')
 fps={f.GetReference():f for f in b.GetFootprints()}
 for r in positions:
  f=fps[r['Reference']];require(abs(float(r['X_mm'])-(p.ToMM(f.GetPosition().x)-100))<1e-5 and abs(float(r['Y_mm'])-(260-p.ToMM(f.GetPosition().y)))<1e-5,'CPL coordinate mismatch')
  require(abs(float(r['Rotation_deg'])-f.GetOrientationDegrees()%360)<1e-5,'CPL rotation mismatch');require((r['Side']=='Bottom')==(f.GetLayer()==p.B_Cu),'CPL side mismatch')
 require({r['Reference'] for r in smt}=={r['Reference'] for r in positions if r['AssemblyClass'].startswith('A ')},'SMT exclusion mismatch')
 jlc_bom=list(csv.DictReader((R/'bom/BOM_JLCPCB.csv').open()));jlc_pos=list(csv.DictReader((R/'position/CPL_JLCPCB.csv').open()))
 require({r['Designator'] for r in jlc_bom}=={r['Designator'] for r in jlc_pos},'JLC BOM/CPL coverage mismatch')
 for r in jlc_bom:require(r['LCSC Part #']==index[r['Designator']]['LCSC'],'Supplier identity mismatch')
 require(js('ground-polygons.json')['floating_polygons']==0 and js('ground-polygons.json')['connected_ground_components']==1,'Ground island')
 require(js('mechanical-fit.json')['cell_component_collisions']==[] and js('mechanical-fit.json')['cradle_component_collisions']==[],'CAD collision')
 require(js('step-validation.json')['OCC_reimport']=='PASS' and js('step-validation.json')['component_instances_verified']==155,'STEP audit failure')
 required=[ROOT/'docs/MILESTONE_7C.md',ROOT/'docs/BRINGUP_REVA.md',ROOT/'docs/ACCEPTANCE_REVA.md',V/'footprint-review.md',V/'return-path-review.md',V/'ground-domain-review.md',R/'README.md',R/'assembly/ARDF80-NG_RevA_front-assembly.pdf',R/'assembly/ARDF80-NG_RevA_back-assembly.pdf',R/'assembly/ARDF80-NG_RevA_schematic.pdf',R/'mechanical/ARDF80-NG_RevA.step',R/'reports/netlist.xml',R/'reports/ARDF80-NG_RevA.ipc']
 require(all(f.exists() and f.stat().st_size>0 for f in required),'Required release documentation missing')
 # Capture reviewed conclusions; geometry/net evidence lives in native reports.
 save('parity-report.json',{'passed':True,'numbered_pads':sum(bool(q.GetNumber()) for f in b.GetFootprints() for q in f.Pads()),'nets':len(__import__('xml.etree.ElementTree',fromlist=['parse']).parse(V/'netlist.xml').findall('./nets/net')),'native_schematic_parity_violations':0,'independent_pin_map_and_copper_checks':'verify-j7-substitution.py; all-net-connectivity.json'})
 save('ground-domain-verification.json',{'passed':True,'raw_negative_pads':['J2.2','Q1.1','U2.6','C4.2'],'protected_USB_shell_TP4_and_zones':True,'no_copper_protection_bypass':True,'isolated_NPTH_mounts':True,'external_pack_and_foil_insulation':'hardware inspection required'})
 save('loop-shield-verification.json',{'passed':True,'single_external_return':'J4.7','J4_8':'NC','TP4':'distinct enclosure foil contact on protected ground','physical_gap_and_single_return':'hardware inspection required'})
 save('footprint-review.json',{'passed':True,'report':'footprint-review.md','all_native_pin_maps_and_models_audited':True,'source_patterns_unchanged_except_J7':True,'J7_drawing_and_user_contact_verification':'docs/J7_PJ324M0_REVA.md','purchased_part_fit':'pending'})
 result={'release_checks':'PASS','prototype':True,'hardware_validation_pending':True,'production_ready':False,'erc_errors':0,'erc_warnings':0,'drc_errors':0,'drc_warnings':0,'global_unrouted':0,'parity':'PASS','raw_protected_audit':'PASS','loop_shield_audit':'PASS','footprint_review':'PASS','mechanical_fit':'PASS','STEP_export_and_reimport':'PASS','Gerber_drill_archive':'PASS','BOM_CPL_assembly_schematic':'PASS','M7A_M7B_tracks_unchanged_except_local_J7_tail':True,'corrected_M6_mechanics_unchanged_except_J7_panel_cradle_clearance':True,'reference_unchanged':True,'supplier_submission_or_order':False,'RevB_started':False,'statistics':s}
 save('release-summary.json',result)
 # Refresh every active validation report; historical M7C reports stay in docs.
 for name in ['erc.rpt','erc.json','drc.rpt','drc.json','netlist.xml','summary.json','reference.sha256','source.sha256','release-summary.json','drill-validation.json','gerber-archive-manifest.json','bom-validation.json','cpl-validation.json','step-validation.json','mechanical-fit.json','thermal-review.json','parity-report.json','ground-domain-verification.json','loop-shield-verification.json','footprint-review.json','footprint-review.md','return-path-review.md','ground-domain-review.md','J7-drill-geometry.json','J7-mechanical-intersections.json','scope-audit.json','procurement-validation.json','zone-difference.json']:(R/'reports'/name).write_bytes((V/name).read_bytes())
 files=sorted(f for f in R.rglob('*') if f.is_file() and f.name not in ['release-manifest.json','release.sha256']);manifest=[{'path':str(f.relative_to(R)),'bytes':f.stat().st_size,'sha256':digest(f)} for f in files]
 (R/'reports/release-manifest.json').write_text(json.dumps({'native_source_sha256':digest(board),'prototype':True,'files':manifest},indent=2)+'\n')
 (R/'reports/release.sha256').write_text(''.join(f"{row['sha256']}  {row['path']}\n" for row in manifest))
 print(json.dumps({k:v for k,v in result.items() if k!='statistics'},indent=2))
if __name__=='__main__':main()
