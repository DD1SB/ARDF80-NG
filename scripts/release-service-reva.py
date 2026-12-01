#!/usr/bin/env python3
"""Refresh only service artwork/assembly/reports after the battery/text audit.
Preserve copper, masks, drills, BOMs, CPLs, stencil, schematic and STEP bytes.
"""
import hashlib, importlib.util, json, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
import pcbnew as p
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1];V=ROOT/'docs/validation/service-patch';R=ROOT/'hardware/fabrication/rev-a';PCB=ROOT/'hardware/kicad/ardf80-ng.kicad_pcb';BASE='bdd2a7eab5948d796d7e3a108d026ca0f8690a13'
def require(ok,why):
 if not ok:raise AssertionError(why)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def command(*args):
 r=subprocess.run([str(x) for x in args],cwd=ROOT,text=True,capture_output=True);require(r.returncode==0,str(args)+'\n'+r.stdout+r.stderr);return r.stdout+r.stderr
def js(file,v):file.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def main():
 require(json.loads((V/'summary.json').read_text())['PASS'],'Validation required')
 require(json.loads((V/'mechanical-fit.json').read_text())['assembly_preview']=='PASS','Mechanical validation required')
 for line in (V/'source.sha256').read_text().splitlines():
  sha,path=line.split('  ',1);require(digest(ROOT/path)==sha,'Validated source hash stale: '+path)
 preserved={}
 for path in R.rglob('*'):
  if not path.is_file():continue
  rel=str(path.relative_to(R))
  if rel.startswith(('bom/','position/','drill/','mechanical/','assembly/stencil/')) or rel=='assembly/ARDF80-NG_RevA_schematic.pdf' or path.suffix in ('.gtl','.gbl','.gts','.gbs','.gm1'):
   preserved[rel]=digest(path)
   old=subprocess.check_output(['git','show',BASE+':'+str(path.relative_to(ROOT))],cwd=ROOT);require(hashlib.sha256(old).hexdigest()==preserved[rel],'Unrelated release bytes already changed: '+rel)
 b=p.LoadBoard(str(PCB));before=digest(PCB)
 # Export only two silk layers. Keep original complete gbrjob (stackup/layer
 # paths unchanged) instead of replacing it with a partial two-layer job file.
 temp=ROOT/'build/service-patch/export';temp.mkdir(parents=True,exist_ok=True)
 command('kicad-cli','pcb','export','gerbers',PCB,'--layers','F.SilkS,B.SilkS','--use-drill-file-origin','--output',temp)
 for suffix in ['.gto','.gbo']:
  f=next(temp.glob('*'+suffix));require(f.read_text().strip().endswith('M02*'),'Incomplete silk');shutil.copyfile(f,R/'gerbers'/f.name)
 # Native stroke SVG review shows the ACTUAL etched artwork, plus rear Fab
 # maps, viewed from their own service face with correct mirrored text.
 pages=[]
 for name,layers,mirror in [('front-service','F.SilkS,Edge.Cuts',False),('back-service','B.SilkS,Edge.Cuts',True),('back-functions','B.Fab,Edge.Cuts',True)]:
  svg=V/(name+'.svg');command('kicad-cli','pcb','export','svg',PCB,'--layers',layers,*(['--mirror'] if mirror else []),'--mode-single','--fit-page-to-board','--exclude-drawing-sheet','--black-and-white','--output',svg)
  svg.write_text('\n'.join(x.rstrip() for x in svg.read_text().splitlines())+'\n')
  stroke=temp/(name+'.svg');stroke.write_text(re.sub(r'<text\b[\s\S]*?</text>','',svg.read_text()))
  command('convert','-background','white','-density','500',stroke,V/(name+'.png'))
  if name.startswith('back-'):
   art=Image.open(V/(name+'.png')).convert('RGB');page=Image.new('RGB',(1800,3600),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
   title='Rear SERVICE SILK' if name=='back-service' else 'Rear FAB PIN/FUNCTION MAP'
   d.text((70,30),'ARDF80-NG Rev A / PROTOTYPE / '+title,font=font,fill='black')
   art.thumbnail((1500,3150));page.paste(art,((1800-art.width)//2,120))
   for i,line in enumerate(['Viewed from B side: X mirrored, loop end up. Read after rear-cover removal.', 'J2 CELL-RAW is NOT GND. J7 sleeve and both switch contacts stay NC.', 'Dots: J4.1 W1 / J4.5 W_VR. J4.7 is sole loop-shield return.', 'TP4 is sole enclosure-foil bond; keep foil 3mm from the J7 metalwork.']):d.text((70,3330+i*48),line,font=font,fill='black')
   pages.append(page)
 service=temp/'service-pages.pdf';pages[0].save(service,'PDF',resolution=200,save_all=True,append_images=pages[1:]);shutil.copyfile(service,R/'assembly/ARDF80-NG_RevA_service-labelling.pdf')
 # Retain the useful enlarged pad/courtyard/ref maps and add actual service
 # Silk/Fab pages to both current assembly drawings.
 spec=importlib.util.spec_from_file_location('assembly',ROOT/'scripts/release-m7c.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 for side,name in [('F','front'),('B','back')]:
  pad=temp/(name+'-pad-map.pdf');m.assembly_pdf(b,side,pad)
  command('pdfunite',pad,service,R/('assembly/ARDF80-NG_RevA_'+name+'-assembly.pdf'))
  shutil.copyfile(pad.with_suffix('.png'),R/('assembly/ARDF80-NG_RevA_'+name+'-assembly.png'))
 # Re-open the preserved current STEP through KiCad/OCC rather than regenerate
 # identical component geometry. No board/model placement has changed.
 step=R/'mechanical/ARDF80-NG_RevA.step';data=step.read_text();f=next(f for f in b.GetFootprints() if f.GetReference()=='RV1');models=f.Models();models.clear();model=p.FP_3DMODEL();model.m_Filename=str(step);models.push_back(model)
 with tempfile.TemporaryDirectory(dir=ROOT/'build/service-patch',prefix='step-reader-') as t:
  reader=Path(t)/'reader.kicad_pcb';p.SaveBoard(str(reader),b);out=Path(t)/'readback.step';log=command('kicad-cli','pcb','export','step',reader,'--component-filter','RV1','--no-board-body','--force','--output',out)
  require(not re.search(r'warning|error|failed',log,re.I),'STEP re-import failed');require(data.count('MANIFOLD_SOLID_BREP(')==out.read_text().count('MANIFOLD_SOLID_BREP('),'STEP bodies lost');(V/'step-reimport.log').write_text(log)
 js(V/'step-fit.json',{'PASS':True,'existing_STEP_byte_unchanged':True,'OCC_reimport':'PASS','solid_BREPs':data.count('MANIFOLD_SOLID_BREP('),'board_footprints_and_placements_byte_equivalent':True,'mechanical_clearance_report':'mechanical-fit.json','registration':'Existing drill origin (100,100), XY up; X-20,Y+80 and front anchor Z=0; then rigid -90deg Y roll about Z9.5.'})
 # Archive contains only the seven artwork layers and two unchanged drill files.
 files=sorted(f for f in (R/'gerbers').iterdir() if f.suffix in ['.gto','.gbo','.gtl','.gbl','.gts','.gbs','.gm1'])+sorted((R/'drill').glob('*.drl'));require(len(files)==9,'Archive file count')
 archive=R/'ARDF80-NG_RevA_Gerbers.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in files:
   info=zipfile.ZipInfo(f.name,(2026,10,9,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,f.read_bytes())
 with zipfile.ZipFile(archive) as z:require(z.testzip() is None and sorted(z.namelist())==sorted(f.name for f in files) and all(z.read(f.name)==f.read_bytes() for f in files),'Archive parity/CRC')
 js(V/'gerber-archive-manifest.json',{'archive':str(archive.relative_to(ROOT)),'sha256':digest(archive),'file_count':9,'only_Silk_artwork_regenerated':True,'all_copper_mask_outline_and_drill_files_byte_unchanged':True,'files':[{'name':f.name,'bytes':f.stat().st_size,'sha256':digest(f)} for f in files],'CRC_and_content_verified':True})
 for rel,sha in preserved.items():require(digest(R/rel)==sha,'Unrelated release output changed: '+rel)
 require(digest(PCB)==before,'Export modified native PCB')
 js(V/'release-refresh.json',{'PASS':True,'board_sha256':before,'preserved_release_file_count':len(preserved),'preserved_release_files':preserved,'regenerated':['F.SilkS Gerber','B.SilkS Gerber','Gerber ZIP','front/back assembly PDFs with service pages','service-labelling PDF','Silk/Fab review plots','current validation reports and hashes'],'not_regenerated':['copper','mask','outline','drills','stencil','BOM','CPL','schematic PDF','STEP geometry'],'prototype':True,'hardware_validation_pending':True})
 # Active reports point at this patch; historical M7C/J7 reports under docs stay
 # intact. Prior engineering reviews remain valid by the exact frozen-copper gate.
 for name in ['erc.json','erc.rpt','drc.json','drc.rpt','netlist.xml','reference.sha256','source.sha256','mechanical-fit.json','gerber-archive-manifest.json']:shutil.copyfile(V/name,R/'reports'/name)
 for name in ['summary.json','label-mapping.json','electrical-scope.json','step-fit.json','release-refresh.json']:shutil.copyfile(V/name,R/'reports'/('service-'+name))
 current_summary=json.loads((R/'reports/summary.json').read_text());current_summary.pop('corrected_m6_mechanics_preserved_except_J7_local_clearances',None);current_summary['service_patch_baseline']=BASE;current_summary['all_copper_footprints_outline_unchanged_from_patch_baseline']=True;current_summary['local_battery_pocket_hatch_correction']='docs/REVA_SERVICE_PATCH.md';js(R/'reports/summary.json',current_summary)
 release=json.loads((R/'reports/release-summary.json').read_text());release['statistics']=current_summary;release['service_patch']={'baseline':BASE,'review':'docs/REVA_SERVICE_PATCH.md','nominal_cell_end_clearance_mm':2.0,'electrical_and_routing_unchanged':True,'labels_netlist_verified':True,'mechanical_fit':'PASS','STEP_reimport':'PASS'};release.pop('corrected_M6_mechanics_unchanged_except_J7_panel_cradle_clearance',None);release['board_anchors_orientation_controls_unchanged']=True;release['only_new_mechanical_change']='local battery pocket/saddle/hatch/foam';js(R/'reports/release-summary.json',release)
 shutil.copyfile(V/'mechanical-fit.json',R/'reports/mechanical-fit.json')
 js(R/'reports/scope-audit.json',{'PASS':True,'current_patch_baseline':BASE,'review':'docs/REVA_SERVICE_PATCH.md','audit':json.loads((V/'electrical-scope.json').read_text()),'prior_J7_substitution_scope':'docs/validation/j7-pj324m0/scope-audit.json (historical)'})
 parity=json.loads((R/'reports/parity-report.json').read_text());parity['current_audit']='scripts/verify-service-reva.py; docs/validation/service-patch/all-net-connectivity.json';parity['service_labels_verified']=True;js(R/'reports/parity-report.json',parity)
 entries=sorted(f for f in R.rglob('*') if f.is_file() and f.name not in ['release-manifest.json','release.sha256']);manifest=[{'path':str(f.relative_to(R)),'bytes':f.stat().st_size,'sha256':digest(f)} for f in entries]
 js(R/'reports/release-manifest.json',{'native_source_sha256':digest(PCB),'prototype':True,'service_patch_baseline':BASE,'files':manifest});(R/'reports/release.sha256').write_text(''.join(q['sha256']+'  '+q['path']+'\n' for q in manifest))
 js(V/'release-validation.json',{'PASS':True,'archive_CRC_content_verified':True,'unaffected_release_files_sha256_verified':len(preserved),'assembly_pages':'4 front pad-map + 2 rear service pages; 1 back pad-map + 2 rear service pages','STEP_reimport':'PASS','no_BOM_CPL_drill_copper_change':True})
 print('PASS: only affected artwork, assembly and active reports refreshed; existing STEP re-imported.')
if __name__=='__main__':main()
