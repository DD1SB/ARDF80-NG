#!/usr/bin/env python3
"""Generate and check the Rev-A PROTOTYPE package from audited native sources.
No purchases, source mutation or supplier submission. Requires KiCad/Pillow.
"""
import argparse, collections, csv, hashlib, json, math, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT/'hardware/kicad';VALID=ROOT/'docs/validation/m7c'
BOARD=PROJECT/'ardf80-ng.kicad_pcb';SCHEMATIC=PROJECT/'ardf80-ng.kicad_sch'
def require(ok,why):
 if not ok:raise RuntimeError(why)
def command(*args):
 r=subprocess.run([str(a) for a in args],cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);require(r.returncode==0,str(args)+'\n'+r.stdout);return r.stdout
def write_json(file,value):file.write_text(json.dumps(value,indent=2)+'\n')
def write_csv(file,fields,rows):
 with file.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def natural(ref):return (re.sub(r'\d','',ref),int(re.search(r'\d+',ref).group(0)))
def fields(c):return {q.get('name'):q.text or '' for q in c.findall('./fields/field')}
def assembly_pdf(board,side,file):
 # Enlarged native pad/courtyard maps, with non-overlapping leader labels.
 # Back is viewed from its component side (X mirrored), top end remains up.
 front=side=='F';layer=p.F_Cu if front else p.B_Cu;cy=p.F_CrtYd if front else p.B_CrtYd
 pieces=4 if front else 1;pages=[];font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
 for piece in range(pieces):
  im=Image.new('RGB',(1600,2200),'white');d=ImageDraw.Draw(im);y0=piece*40 if front else 0;y1=y0+40 if front else 160;scale=35 if front else 11;left=600;top=180
  def xy(v):
   x=p.ToMM(v.x)-100;y=p.ToMM(v.y)-100
   return (left+(x if front else 40-x)*scale,top+(y-y0)*scale)
  # use more compact board width to leave both leader columns readable
  scale=21 if front else 11;left=380 if front else 580
  d.text((45,30),f'ARDF80-NG Rev A / PROTOTYPE / {side} component-side assembly view',font=font,fill='black')
  d.text((45,70),f'Board-relative Y {y0}..{y1} mm; native lands; pin 1/LED cathode in red; DNP dashed red.',font=small,fill='black')
  d.rectangle((left,top,left+40*scale,top+(y1-y0)*scale),outline='#285829',width=3)
  entries=[[],[]]
  for f in board.GetFootprints():
   x,y=xy(f.GetPosition());by=p.ToMM(f.GetPosition().y)-100
   if f.GetLayer()!=layer or not y0<=by<y1 or f.GetReference().startswith('H'):continue
   boxes=[g.GetBoundingBox() for g in f.GraphicalItems() if g.GetLayer()==cy]
   if boxes:
    r=boxes[0]
    for rr in boxes[1:]:r.Merge(rr)
    aa=xy(r.GetOrigin());zz=xy(p.VECTOR2I(r.GetRight(),r.GetBottom()));bounds=(min(aa[0],zz[0]),min(aa[1],zz[1]),max(aa[0],zz[0]),max(aa[1],zz[1]));d.rectangle(bounds,outline='#8b1818' if f.GetAttributes()&p.FP_DNP else '#777777',width=2)
   for q in f.Pads():
    if not q.IsOnLayer(layer):continue
    r=q.GetBoundingBox();aa=xy(r.GetOrigin());zz=xy(p.VECTOR2I(r.GetRight(),r.GetBottom()));bounds=(min(aa[0],zz[0]),min(aa[1],zz[1]),max(aa[0],zz[0]),max(aa[1],zz[1]));d.rectangle(bounds,fill='#b94130' if q.GetNumber()=='1' else '#cbb16d',outline='black',width=1)
    if q.GetNumber() and not f.GetReference().startswith('TP'):d.text(xy(q.GetPosition()),q.GetNumber(),font=small,fill='black',anchor='mm')
   entries[0 if x<left+20*scale else 1].append((y,x,f.GetReference(),f.GetValue()))
  for col,rows in enumerate(entries):
   rows.sort();label_y=top-24
   for y,x,ref,value in rows:
    label_y=max(label_y+25,y);lx=300 if col==0 else left+40*scale+35
    d.line((x,y,lx,label_y),fill='#8a8a8a',width=1);d.text((lx,label_y),ref,font=font,fill='black',anchor='rm' if col==0 else 'lm')
  d.text((45,2000),'Read with BOM_REVA.csv and positions-all-fitted.csv. Controls/battery/antenna are manually assembled.',font=small,fill='black')
  d.text((45,2030),'J3 DNP. SW2/J5/J6/J8 are off-board or terminal maps, not PCB placements. Bare TP pads require no part.',font=small,fill='black')
  pages.append(im)
 pages[0].save(file,'PDF',resolution=200,save_all=True,append_images=pages[1:])
 pages[0].save(file.with_suffix('.png'))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,default=ROOT/'hardware/fabrication/rev-a');a=ap.parse_args();release=a.output.resolve();require(not release.is_relative_to(ROOT/'reference'),'Immutable reference output')
 summary=json.loads((VALID/'summary.json').read_text());require(summary['global_unconnected_items']==0 and summary['routing_and_domains_pass'],'Native routing audit missing')
 require(not any(summary[k] for k in ['erc_errors','erc_warnings','drc_physical_errors','drc_physical_warnings','drc_schematic_parity_errors']),'Native validation failed')
 require(json.loads((VALID/'mechanical-fit.json').read_text())['final_native_placement_used'],'Mechanical audit missing')
 for name in ['gerbers','drill','assembly','bom','position','mechanical','reports']: (release/name).mkdir(parents=True,exist_ok=True)
 source_digest=hashlib.sha256(BOARD.read_bytes()).hexdigest();b=p.LoadBoard(str(BOARD));fps={f.GetReference():f for f in b.GetFootprints()}
 for name in ['erc.rpt','erc.json','drc.rpt','drc.json','netlist.xml','summary.json','reference.sha256']:shutil.copyfile(VALID/name,release/'reports'/name)
 command('kicad-cli','sch','export','pdf',SCHEMATIC,'--output',release/'assembly/ARDF80-NG_RevA_schematic.pdf')
 command('kicad-cli','sch','export','bom',SCHEMATIC,'--output',release/'bom/KiCad-source-BOM.csv','--fields','Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet','--labels','Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
 tree=ET.parse(VALID/'netlist.xml');rows=[];comps={c.get('ref'):c for c in tree.findall('./components/comp')}
 columns=['Reference','Quantity','PurchaseQuantity','Value','Manufacturer','MPN','Package','Footprint','Supplier','LCSC','Status','Fitted','DNP','OnBoard','AssemblyClass','SubstitutionNotes','Datasheet']
 for ref,c in sorted(comps.items(),key=lambda item:natural(item[0])):
  attrs={q.get('name') for q in c.findall('property')};meta=fields(c);dnp='dnp' in attrs;onboard='exclude_from_board' not in attrs;feature='exclude_from_bom' in attrs
  cls='PCB feature' if feature else 'C off-board/manual wiring' if not onboard else 'B manual board assembly' if ref=='U1' or (ref in fps and not fps[ref].GetAttributes()&p.FP_SMD) else 'A SMT assembly candidate'
  fp=c.findtext('footprint') or '';notes=meta.get('Notes','')
  if ref in ['C48','C49','C50']:notes={'C48':'Local U11 reference-buffer bypass','C49':'Local U9 phasing bypass','C50':'Local U10 headphone-driver bypass'}[ref]+'; 100 nF X7R, 10%, 50 V. Corrects stale device names in historical metadata only.'
  if ref=='U1':notes+='; manual exposed-pad assembly/preheater; four bottom-tented thermal vias; verify EP wetting.'
  if not meta.get('MPN') and not feature:raise RuntimeError('MPN missing: '+ref)
  if ref in fps:require(bool(fps[ref].GetAttributes()&p.FP_DNP)==dnp,'DNP mismatch: '+ref)
  rows.append(dict(zip(columns,[ref,1,0 if dnp or feature else 1,c.findtext('value'),meta.get('Manufacturer',''),meta.get('MPN',''),fp.split(':')[-1],fp,meta.get('Supplier',''),meta.get('LCSC',''),meta.get('Status','') or 'Not independently lifecycle-verified; verify exact manufacturer at procurement','NO' if dnp else 'PCB feature' if feature else 'YES','YES' if dnp else 'NO','YES' if onboard else 'NO',cls,notes,c.findtext('datasheet') or ''])))
 require({r['Reference'] for r in rows if r['DNP']=='YES'}=={'J3','J5','J6','J8'},'Unexpected DNP list')
 require('SW2' not in fps and comps['SW2'].findtext('footprint') in (None,''),'Phantom V/R PCB switch')
 write_csv(ROOT/'hardware/BOM_REVA.csv',columns,rows);write_csv(release/'bom/BOM_REVA.csv',columns,rows)
 # Generic all-fitted positions include manually placed board parts, but never
 # DNP/off-board/PCB-only features. Assembly candidates have a separate CPL.
 posfields=['Reference','Value','Footprint','X_mm','Y_mm','Rotation_deg','Side','AssemblyClass'];positions=[];index={r['Reference']:r for r in rows}
 for ref,f in sorted(fps.items(),key=lambda item:natural(item[0])):
  if ref not in index or index[ref]['PurchaseQuantity']==0:continue
  r=index[ref];positions.append(dict(zip(posfields,[ref,f.GetValue(),str(f.GetFPID().GetLibNickname())+':'+str(f.GetFPID().GetLibItemName()),round(p.ToMM(f.GetPosition().x)-100,6),round(260-p.ToMM(f.GetPosition().y),6),round(f.GetOrientationDegrees()%360,6),'Top' if f.GetLayer()==p.F_Cu else 'Bottom',r['AssemblyClass']])))
 write_csv(release/'position/positions-all-fitted.csv',posfields,positions)
 smt=[r for r in positions if r['AssemblyClass'].startswith('A ')];write_csv(release/'position/CPL-SMT.csv',posfields,smt)
 command('kicad-cli','pcb','export','pos',BOARD,'--format','csv','--units','mm','--use-drill-file-origin','--exclude-dnp','--output',release/'position/KiCad-native-positions.csv')
 # Supplemental JLC subset has known identifiers only; no unverified IDs are
 # guessed and no supplier upload/order is performed. All other parts remain
 # in the generic package for multi-supplier procurement/manual assembly.
 jlc=[r for r in smt if index[r['Reference']]['LCSC']]
 write_csv(release/'bom/BOM_JLCPCB.csv',['Comment','Designator','Footprint','LCSC Part #'],[{'Comment':index[r['Reference']]['Value'],'Designator':r['Reference'],'Footprint':r['Footprint'].split(':')[-1],'LCSC Part #':index[r['Reference']]['LCSC']} for r in jlc])
 write_csv(release/'position/CPL_JLCPCB.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],[{'Designator':r['Reference'],'Mid X':r['X_mm'],'Mid Y':r['Y_mm'],'Layer':r['Side'],'Rotation':r['Rotation_deg']} for r in jlc])
 require({r['Reference'] for r in positions}=={r['Reference'] for r in rows if r['OnBoard']=='YES' and r['PurchaseQuantity']>0},'Position coverage')
 checks=[]
 for r in positions:
  f=fps[r['Reference']];require(abs(float(r['X_mm'])-(p.ToMM(f.GetPosition().x)-100))<1e-5 and abs(float(r['Y_mm'])-(260-p.ToMM(f.GetPosition().y)))<1e-5,'CPL origin error')
  require(float(r['Rotation_deg'])==round(f.GetOrientationDegrees()%360,6),'CPL rotation error');require((r['Side']=='Bottom')==(f.GetLayer()==p.B_Cu),'CPL side')
  if r['Reference'] in ['U1','U2','Q1','U3','U4','U5','U6','U7','U9','U10','D1','D2','D3','D4','C47','RV1','RV3']:
   checks.append({'reference':r['Reference'],'side':r['Side'],'rotation_deg':r['Rotation_deg'],'lands':[{'pin':q.GetNumber(),'XY_bottom_left_mm':[round(p.ToMM(q.GetPosition().x)-100,4),round(260-p.ToMM(q.GetPosition().y),4)]} for q in f.Pads() if q.GetNumber()]})
 write_json(VALID/'bom-validation.json',{'components':len(rows),'purchase_quantity':sum(r['PurchaseQuantity'] for r in rows),'assembly_counts':dict(collections.Counter(r['AssemblyClass'] for r in rows if r['PurchaseQuantity'])),'DNP':['J3','J5','J6','J8'],'offboard_switch':'SW2 TL2230OAF140, no PCB footprint','metadata_only_corrections':['C48=U11 bypass','C49=U9 bypass','C50=U10 bypass'],'source_values_MPN_unchanged':True,'passed':True})
 write_json(VALID/'cpl-validation.json',{'all_fitted_onboard_count':len(positions),'SMT_candidates':len(smt),'JLC_known_identifier_subset':len(jlc),'coordinate_origin':'Board lower-left, +X right, +Y up; X=KiCadX-100; Y=260-KiCadY. Gerber/drill native origin upper-left: CPL Y = Gerber Y +160mm.','rotation':'Native KiCad angle modulo360, component-side; no bottom X negation. Native pad-coordinate spot checks recorded. Assembler must confirm supplied library/tape pin1/cathode mapping before loading reels. No guessed supplier rotation offsets.','spot_checks':checks,'DNP_offboard_manual_excluded_from_SMT':True,'passed':True})
 print('BOM/position coverage and native pad rotation checks passed.',flush=True)
 # Same frozen drill datum for artwork and drills. Paste is kept outside the
 # PCB-only ZIP and provided separately for assembly/stencil review.
 command('kicad-cli','pcb','export','gerbers',BOARD,'--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts','--use-drill-file-origin','--check-zones','--output',release/'gerbers')
 (release/'assembly/stencil').mkdir(exist_ok=True)
 command('kicad-cli','pcb','export','gerbers',BOARD,'--layers','F.Paste,B.Paste','--use-drill-file-origin','--output',release/'assembly/stencil')
 command('kicad-cli','pcb','export','drill',BOARD,'--format','excellon','--drill-origin','plot','--excellon-units','mm','--excellon-separate-th','--generate-map','--map-format','pdf','--generate-report','--report-path',release/'reports/drill-report.rpt','--output',release/'drill')
 files=sorted(q for q in (release/'gerbers').iterdir() if q.suffix in {'.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.gbr'});files+=sorted((release/'drill').glob('*.drl'))
 require(len(files)==9,'Expected seven PCB layers and two drill files: '+str(files))
 for f in files:
  text=f.read_text();require(text.strip().endswith('M02*') if f.suffix!='.drl' else text.strip().endswith('M30'),'Incomplete plot/drill: '+str(f))
  if f.suffix!='.drl':require('%MOMM*%' in text,'Nonmetric artwork')
 archive=release/'ARDF80-NG_RevA_Gerbers.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:
   info=zipfile.ZipInfo(f.name,(2026,10,8,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,f.read_bytes())
 with zipfile.ZipFile(archive) as z:
  require(z.testzip() is None and sorted(z.namelist())==sorted(f.name for f in files),'Archive content/CRC');require(all(z.read(f.name)==f.read_bytes() for f in files),'Archive parity')
 write_json(VALID/'gerber-archive-manifest.json',{'archive':str(archive.relative_to(ROOT)),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'file_count':len(files),'contains_only_PCB_manufacturing_files':True,'files':[{'name':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in files],'CRC_and_content_verified':True})
 step=release/'mechanical/ARDF80-NG_RevA.step';log=command('kicad-cli','pcb','export','step',BOARD,'--force','--no-dnp','--drill-origin','--output',step);require(not re.search(r'warning|error|failed',log,re.I),'STEP warning: '+log);(VALID/'step-export.log').write_text(log)
 data=step.read_text();expected_models={f.GetReference() for f in b.GetFootprints() if f.Models() and not f.GetAttributes()&p.FP_DNP};step_refs=set(re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([^']+)'",data));require(expected_models<=step_refs,'STEP component instances missing: '+str(expected_models-step_refs));require(data.count('MANIFOLD_SOLID_BREP(')>0,'STEP has no solids');step.write_text('\n'.join(q.rstrip() for q in data.splitlines())+'\n')
 # Independently re-open the exported STEP through KiCad's OCC importer. Use
 # one temporary model instance; its position is irrelevant to the read check.
 with tempfile.TemporaryDirectory(dir=ROOT/'build/m7c',prefix='step-reader-') as tmp:
  reader=p.LoadBoard(str(BOARD));f=next(f for f in reader.GetFootprints() if f.GetReference()=='RV1');models=f.Models();models.clear();m=p.FP_3DMODEL();m.m_Filename=str(step);models.push_back(m)
  board=Path(tmp)/'reader.kicad_pcb';p.SaveBoard(str(board),reader)
  reread=Path(tmp)/'reread.step';log=command('kicad-cli','pcb','export','step',board,'--component-filter','RV1','--no-board-body','--force','--output',reread);require(not re.search(r'warning|error|failed',log,re.I),'STEP re-import warning: '+log);require(reread.read_text().count('MANIFOLD_SOLID_BREP(')==data.count('MANIFOLD_SOLID_BREP('),'STEP re-import lost bodies');(VALID/'step-reimport.log').write_text(log)
 write_json(VALID/'step-validation.json',{'export':'PASS','OCC_reimport':'PASS','component_instances_verified':len(expected_models),'solid_BREP_count':data.count('MANIFOLD_SOLID_BREP('),'origin':'Existing drill origin (100,100), XY up; register X-20,Y+80 and front anchor Z to0 for corrected M6 CAD.','fit_model':'final-component-envelopes.scad and mechanical-fit.json; conservative envelopes, not cosmetic vendor models.'})
 assembly_pdf(b,'F',release/'assembly/ARDF80-NG_RevA_front-assembly.pdf');assembly_pdf(b,'B',release/'assembly/ARDF80-NG_RevA_back-assembly.pdf')
 for name,layers in [('front-copper','F.Cu,Edge.Cuts'),('back-ground','B.Cu,Edge.Cuts'),('front-silk','F.SilkS,Edge.Cuts'),('back-silk','B.SilkS,Edge.Cuts')]:
  file=VALID/(name+'.svg');command('kicad-cli','pcb','export','svg',BOARD,'--layers',layers,'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','--black-and-white','--output',file);file.write_text('\n'.join(q.rstrip() for q in file.read_text().splitlines())+'\n');raster_source=ROOT/'build/m7c'/(name+'-strokes.svg');raster_source.write_text(re.sub(r'<text\b[\s\S]*?</text>', '', file.read_text()));command('convert','-background','white','-density','500',raster_source,VALID/(name+'.png'))
 command('kicad-cli','pcb','export','stats',BOARD,'--output',release/'reports/board-statistics.rpt')
 command('kicad-cli','pcb','export','ipcd356',BOARD,'--output',release/'reports/ARDF80-NG_RevA.ipc')
 require(hashlib.sha256(BOARD.read_bytes()).hexdigest()==source_digest,'Release export modified source PCB')
 write_json(VALID/'release-generation.json',{'source_board_sha256':source_digest,'fabrication_archive':str(archive.relative_to(ROOT)),'Gerber_drill_archive_BOM_CPL_assembly_STEP_schematic_generated':True,'prototype':True,'hardware_validation_pending':True,'supplier_submission':False})
 print('Rev-A PROTOTYPE package generated; STEP re-import and ZIP validation pass.',flush=True)
if __name__=='__main__':main()
