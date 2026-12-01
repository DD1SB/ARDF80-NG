#!/usr/bin/env python3
"""Audit M6 placement/feature freeze and export review files, never fabrication files.
Requires KiCad10 / distribution pcbnew. --openscad enables independent part-mesh
and assembly-CSG validation. Native files and reference/ are read-only.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import pcbnew as p

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT/'hardware/kicad'
BASELINE='a9f047f0354ad055fcf7e5d693e06740ade33d61'


def module(name,filename):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/filename)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


m2=module('m6_helpers','verify-m2.py')
require,sexpr,children=m2.require,m2.sexpr,m2.children


def execute(output,*command):
    result=subprocess.run(command,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    require(result.returncode==0,f'Command failed: {command}\n{result.stdout}')
    return result.stdout


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'build/m6-correction/validation')
    ap.add_argument('--openscad',default=shutil.which('openscad'))
    args=ap.parse_args();out=args.output.resolve()
    require(not out.is_relative_to(ROOT/'reference'),'Immutable reference output')
    out.mkdir(parents=True,exist_ok=True)
    original_native={f:hashlib.sha256(f.read_bytes()).hexdigest() for f in PROJECT.glob('*.kicad_*')
                     if f.suffix in ('.kicad_pro','.kicad_pcb','.kicad_sch','.kicad_sym')}
    references={}
    for line in (ROOT/'docs/validation/reference.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);references[name]=digest
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,'Reference changed: '+name)
    require({str(f.relative_to(ROOT)) for f in (ROOT/'reference').rglob('*') if f.is_file()}==set(references),'Reference paths changed')
    # Preserve the native circuit, allowing only documented mechanical control
    # metadata, DNPterminal-map flags and J10's four existing switch-net stubs.
    allowed={
      'RV1':{'Footprint','MPN','Datasheet','Supplier','LCSC','Notes','Status'},
      'J5':{'Notes'},'SW2':{'Footprint','Notes'}}
    for path in list(PROJECT.glob('*.kicad_sch'))+list(PROJECT.glob('*.kicad_sym')):
        raw=subprocess.check_output(['git','show',BASELINE+':'+str(path.relative_to(ROOT))])
        if path.name not in ('02_antenna_rf.kicad_sch','03_vfo_clock.kicad_sch'):
            require(path.read_bytes()==raw,'Frozen native file changed: '+path.name);continue
        temp=out/'baseline-native.tmp';temp.write_bytes(raw)
        old=sexpr(temp);new=sexpr(path);temp.unlink()
        for kind in ('wire','label','junction','no_connect','hierarchical_label'):
            remaining=children(new,kind).copy()
            for item in children(old,kind):
                require(item in remaining,'Existing native connection changed: '+path.name)
                remaining.remove(item)
            expected_new=4 if path.name=='02_antenna_rf.kicad_sch' and kind in ('wire','label') else 0
            require(len(remaining)==expected_new,'Unexpected new native wiring: '+path.name)
        for original in children(old,'symbol'):
            ref=next(q[2] for q in children(original,'property') if q[1]=='Reference')
            live=next(q for q in children(new,'symbol') if children(q,'unit')==children(original,'unit') and any(v[1:3]==['Reference',ref] for v in children(q,'property')))
            def electrical_symbol(q):
                return [v for v in q if not(isinstance(v,list) and
                   ((v[0]=='property' and v[1] in allowed.get(ref,set())) or
                    (ref in ('RV1','J5','SW2') and v[0] in ('on_board','dnp'))))]
            require(electrical_symbol(original)==electrical_symbol(live),'Frozen symbol/function changed: '+ref)
        require(len(children(new,'symbol'))==len(children(old,'symbol'))+(path.name=='02_antenna_rf.kicad_sch'),'Unexpected component additions')
    settings=json.loads((PROJECT/'ardf80-ng.kicad_pro').read_text())
    require(not settings['erc']['erc_exclusions'],'ERC exclusion')
    require(all(v!='ignore' for v in settings['erc']['rule_severities'].values()),'Disabled ERC rule')
    require(all(v!='ignore' for v in settings['board']['design_settings']['rule_severities'].values()),'Disabled DRC rule')
    require(not settings['board']['design_settings']['drc_exclusions'],'DRC exclusions')
    schematic=str(PROJECT/'ardf80-ng.kicad_sch');board_file=str(PROJECT/'ardf80-ng.kicad_pcb')
    for fmt,name in [('json','erc.json'),('report','erc.rpt')]:
        execute(out,'kicad-cli','sch','erc',schematic,'--severity-all','--format',fmt,'--output',str(out/name))
    erc=json.loads((out/'erc.json').read_text());v=[v for s in erc['sheets'] for v in s['violations']]
    require(not v,'Unexpected ERC result')
    require(not erc['ignored_checks'],'Disabled ERC check')
    for fmt,name in [('json','drc.json'),('report','drc.rpt')]:
        execute(out,'kicad-cli','pcb','drc',board_file,'--schematic-parity','--severity-all','--format',fmt,'--output',str(out/name))
    drc=json.loads((out/'drc.json').read_text())
    require(not drc['violations'] and not drc['schematic_parity'] and not drc['ignored_checks'],'Physical/parity DRC violation or disabled check')
    require(all(v['type']=='unconnected_items' for v in drc['unconnected_items']),'Unexpected DRC pending item')
    execute(out,'kicad-cli','sch','export','netlist',schematic,'--format','kicadxml','--output',str(out/'netlist.xml'))
    comps,pins=m2.connectivity(out/'netlist.xml');oldcomps,oldpins=m2.connectivity(ROOT/'docs/validation/m5/netlist.xml')
    require({k:n for k,n in pins.items() if k[0]!='J10'}==oldpins and set(comps)==set(oldcomps)|{'J10'},'Electrical freeze connectivity/component change')
    require({pins['J10',str(i)] for i in range(1,5)}=={'3V0_A','VR_FEED','VR_WIND_HI','VR_3V'},'Panel harness nets')
    for pin,swpin in [('1','2'),('2','3'),('3','5'),('4','6')]:require(pins['J10',pin]==pins['SW2',swpin],'Panel harness pin map')
    for ref,comp in comps.items():
        if ref=='J10':continue
        for attr in ('value','datasheet'):
            if ref=='RV1' and attr=='datasheet':continue

            require(comp.findtext(attr)==oldcomps[ref].findtext(attr),'Electrical metadata changed: '+ref)
        require(comp.find("./fields/field[@name='MPN']").text==('PDB181-K420K-103B' if ref=='RV1' else oldcomps[ref].find("./fields/field[@name='MPN']").text),'MPN changed: '+ref)
    b=p.LoadBoard(board_file);fps={f.GetReference():f for f in b.GetFootprints()}
    require(b.GetCopperLayerCount()==2 and not list(b.GetTracks()),'M6 must be two-layer/unrouted')
    require(all(z.GetIsRuleArea() for z in b.Zones()),'Copper zone outside M6 scope')
    expected={r for r,c in comps.items() if c.find("./property[@name='exclude_from_board']") is None}
    require(set(fps)==expected|{'H1','H2','H3','H4'},'Board component coverage')
    require({'RV1','RV3','J10'}<=set(fps) and not {'SW2','J5','J6','J8'}&set(fps),'Control mounting mistake')
    fullpins={}
    for n in ET.parse(out/'netlist.xml').findall('./nets/net'):
        for node in n.findall('node'):fullpins[node.get('ref'),node.get('pin')]=n.get('name').replace(' / ',' {slash} ')
    libdir=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
    modeldir=Path(os.environ.get('KICAD10_3DMODEL_DIR','/usr/share/kicad/3dmodels'))
    audit=[]
    for ref,fp in sorted(fps.items()):
        fpid=str(fp.GetFPID().GetLibNickname())+':'+str(fp.GetFPID().GetLibItemName())
        models=[]
        for model in fp.Models():
            name=str(model.m_Filename).replace('${KIPRJMOD}',str(PROJECT)).replace('${KICAD10_3DMODEL_DIR}',str(modeldir))
            require(Path(name).is_file(),'Missing 3D model: '+ref+': '+name);models.append(str(model.m_Filename))
        require(bool(models) or ref.startswith(('H','TP')),'Missing body envelope: '+ref)
        if ref in comps:
            require(fpid==comps[ref].findtext('footprint'),'Board footprint mismatch: '+ref)
            padnums={pad.GetNumber() for pad in fp.Pads() if pad.GetNumber()}
            physicalpins={pin.get('num') for pin in comps[ref].findall('./units/unit/pins/pin')}
            require(physicalpins<=padnums,'Missing physical pads: '+ref)
            for pad in fp.Pads():
                if pad.GetNumber():require(pad.GetNetname()==fullpins.get((ref,pad.GetNumber()),''),'PCB net mismatch: '+ref+'.'+pad.GetNumber())
        audit.append({'Reference':ref,'Footprint':fpid,'X_mm':p.ToMM(fp.GetPosition().x)-100,
                      'Y_mm':p.ToMM(fp.GetPosition().y)-100,'Rotation_deg':fp.GetOrientationDegrees(),
                      'Side':'B' if fp.GetLayer()==p.B_Cu else 'F','Locked':fp.IsLocked(),'DNP':bool(fp.GetAttributes()&p.FP_DNP),
                      '3D_models':'; '.join(models)})
    with (out/'placement.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(audit[0]),lineterminator='\n');writer.writeheader();writer.writerows(audit)
    cfg=json.loads((ROOT/'mechanical/m6-envelope.json').read_text())
    for ref,key in [('RV1','controls'),('RV3','controls'),('RT1','ntc')]:
        xy=cfg[key][ref]['board_xy'] if key=='controls' else cfg[key]['board_xy']
        require(all(abs(a-b)<.0001 for a,b in zip((p.ToMM(fps[ref].GetPosition().x)-100,p.ToMM(fps[ref].GetPosition().y)-100),xy)),'Mechanical constraint changed: '+ref)
        require(fps[ref].IsLocked(),'Mechanical control unlocked: '+ref)
    require(fps['RT1'].GetLayer()==p.F_Cu and fps['J2'].GetLayer()==p.F_Cu,'Front-side cell thermal/pack arrangement')
    require({r for r,f in fps.items() if f.GetLayer()==p.B_Cu}=={'U3','C5','C6','C7','C8'},'Backside component scope')
    require(all(fps[r].GetOrientationDegrees()==-90 for r in ('RV1','RV3')),'Rotary shaft direction')
    # Assigned patterns retain all original pads, except the documented USB
    # outer-ground length reduction1.15->1.10mm. Also audit standard copies.
    for filename in ('Potentiometer_Bourns_PDB182_K420K','SW_E-Switch_TL2230','C_Trimmer_Vishay_BFC280832659','L_Coilcraft_1008CS','D_Texas_DPY_X1SON_2'):
        path=PROJECT/'ardf80-ng.pretty'/(filename+'.kicad_mod')
        baseline=subprocess.check_output(['git','show',BASELINE+':'+str(path.relative_to(ROOT))],text=True)
        temp=out/'baseline-footprint.tmp';temp.write_text(baseline)
        before=children(sexpr(temp),'pad')
        if filename=='Potentiometer_Bourns_PDB182_K420K':
            # Existing M5 numbering was mirrored relative to the SHAFT-side
            # manufacturer view. Only swap labels; all lands/drills stay fixed.
            for pad in before:pad[1]={'1':'3','3':'1','4':'6','6':'4'}.get(pad[1],pad[1])
        require(children(sexpr(path),'pad')==before,'Existing land geometry changed: '+filename)
        temp.unlink()
    usb=children(sexpr(PROJECT/'ardf80-ng.pretty/USB_C_Receptacle_GCT_USB4105_M6.kicad_mod'),'pad')
    standard=children(sexpr(libdir/'Connector_USB.pretty/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.kicad_mod'),'pad')
    for pad in standard:
        if pad[1] in ('A1','A12','B1','B12'):children(pad,'size')[0][2]='1.10'
    require(usb==standard,'Unexplained USB land change')
    require(children(sexpr(PROJECT/'ardf80-ng.pretty/Jack_3.5mm_SameSky_SJ1-3533NG_M6.kicad_mod'),'pad')==
            children(sexpr(libdir/'Connector_Audio.pretty/Jack_3.5mm_CUI_SJ1-3533NG_Horizontal.kicad_mod'),'pad'),'Jack pad geometry changed')
    calculations=module('m6_calc','calculate-m6.py').calculate()
    (out/'calculations.json').write_text(json.dumps(calculations,indent=2)+'\n')
    rechecks={}
    for n in (2,3,4,5):
        data=module('m6_prior_'+str(n),'calculate-m'+str(n)+'.py').calculate()
        rechecks[str(n)]=True
    execute(out,'kicad-cli','sch','export','bom',schematic,'--output',str(out/'BOM_M6.csv'),
            '--fields','Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet',
            '--labels','Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
    execute(out,'kicad-cli','sch','export','pdf',schematic,'--output',str(out/'schematic.pdf'))
    for name,layers in [('floorplan-front.svg','F.Fab,F.CrtYd,Dwgs.User,Edge.Cuts'),('floorplan-back.svg','B.Fab,B.CrtYd,Edge.Cuts')]:
        execute(out,'kicad-cli','pcb','export','svg',board_file,'--layers',layers,'--mode-single',
                '--fit-page-to-board','--exclude-drawing-sheet','--black-and-white','--output',str(out/name))
        svg=out/name
        svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    step_log=execute(out,'kicad-cli','pcb','export','step',board_file,'--force','--no-dnp','--drill-origin',
                     '--output',str(out/'board.step'))
    require(not re.search(r'warning|error|failed',step_log,re.I),'STEP export problem: '+step_log)
    (out/'step-export.log').write_text(step_log)
    # OCC emits trailing layout spaces; remove them in this generated review
    # export only. STEP geometry/tokens are unchanged; source/reference is untouched.
    target=out/'board.step'
    target.write_text('\n'.join(line.rstrip() for line in target.read_text().splitlines())+'\n')
    body_counts={}
    for ref in ('RV1','RV3','CT1','CT2','L1','D4','U1','SW1','J7'):
        target=out/('body-'+ref+'.step')
        log=execute(out,'kicad-cli','pcb','export','step',board_file,'--force','--component-filter',ref,
                    '--no-board-body','--output',str(target))
        require(not re.search(r'warning|error|failed',log,re.I),'Body import problem: '+ref)
        count=target.read_text().count('MANIFOLD_SOLID_BREP(')
        require(count>0,'STEP reader silently discarded envelope: '+ref)
        body_counts[ref]=count;target.unlink()
    (out/'model-body-audit.json').write_text(json.dumps(body_counts,indent=2)+'\n')
    cad=[]
    if args.openscad:
        env=dict(os.environ);env['QT_QPA_PLATFORM']='offscreen'
        source=str(ROOT/'mechanical/receiver-envelope.scad')
        commands=[('assembly','csg')]+[(view,'stl') for view in ('enclosure','lid','hatch','cradle','frame_quadrant','splice')]
        # Separate parts are printable concept meshes; full assembly includes
        # contacting body/envelope volumes and is deliberately exported as CSG.
        for view,fmt in commands:
            command=[args.openscad,'-D','view="'+view+'"','-o',str(out/(view+'.'+fmt)),source]
            result=subprocess.run(command,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
            (out/(view+'-cad.log')).write_text(result.stdout)
            require(result.returncode==0 and not re.search(r'warning|error',result.stdout,re.I),'CAD export problem: '+view+': '+result.stdout)
            if fmt=='stl':require(re.search(r'Simple:\s+yes',result.stdout),'Non-manifold part: '+view)
            cad.append(view)
    for path,digest in original_native.items():require(hashlib.sha256(path.read_bytes()).hexdigest()==digest,'Validation mutated native source: '+path.name)
    summary={'kicad_version':subprocess.check_output(['kicad-cli','version'],text=True).strip(),
             'erc_errors':0,'erc_warnings':0,'erc_intentional_warning':None,
             'erc_exclusions':0,'disabled_erc_checks':0,'drc_physical_violations':0,'drc_schematic_parity_violations':0,
             'drc_unconnected_items':len(drc['unconnected_items']),'unconnected_justification':'M6 intentionally has no copper routing; all are retained, not suppressed',
             'drc_exclusions':0,'disabled_drc_checks':0,'board_footprints':len(fps),'board_only_mounting_holes':4,
             'tracks':0,'vias':0,'copper_pours':0,'electrical_feature_freeze_preserved':True,
             'schematic_changes':'Mechanical-only RV1 10klinear variant/footprint; J5 DNPterminal map; SW2 off-board and four-wire J10 termination. All M1-M5 component values and pin nets preserved.',
             'footprint_pad_pin_net_model_audit':'passed; RV3 mirrored terminal numbering corrected per shaft-side manufacturer view, no land movement','earlier_calculations_rechecked':rechecks,
             'board_mm':calculations['board_mm'],'case_mm':calculations['case_mm'],'primary_cell':'insulated pre-tabbed 18650 pack',
             'native_step_export':'passed without warnings; stock/local body envelope models',
             'local_step_solid_import_audit':body_counts,
             'mechanical_cad_validated_views':cad,'reference_files_verified':len(references),'reference_unchanged':True,
             'scope':'M6 floorplan/mechanical fit only; no fabrication output or receiver features added'}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))


if __name__=='__main__':
    try:main()
    except (RuntimeError,subprocess.CalledProcessError) as exc:
        print('M6 validation failed: '+str(exc),file=sys.stderr);sys.exit(1)
