#!/usr/bin/env python3
"""Validate/export M3 and audit untouched M1/M2, native files and references.

Requires KiCad10 and standard libraries. No input/native/reference writes.
One explicitly investigated warning: off-board RV1 has no board footprint.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT/'hardware/kicad'
SCHEMATIC=PROJECT/'ardf80-ng.kicad_sch'


def module(name,filename):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/filename)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod


m2=module('m2_helpers','verify-m2.py')
require,sexpr,children,field,run=m2.require,m2.sexpr,m2.children,m2.field,m2.run
calculation=module('m3_calculation','calculate-m3.py')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'build/m3')
    output=p.parse_args().output.resolve()
    require(not output.is_relative_to(ROOT/'reference'),'reference/ is immutable')
    output.mkdir(parents=True,exist_ok=True)
    expected_files=set()
    for line in (ROOT/'docs/validation/reference.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);expected_files.add(name)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,f'Reference changed: {name}')
    actual={str(f.relative_to(ROOT)) for f in (ROOT/'reference').rglob('*') if f.is_file()}
    require(actual==expected_files,'Reference files added/removed/renamed')
    preserved={
        '01_power.kicad_sch':'b5dd7510cf7027f615cc49595b504a0538db1c14e42c2205e9a1d4c886d8db68',
        '02_antenna_rf.kicad_sch':'79dcd56c1c4bdfc9f2cc05f1d50d76cfc8c54b05fd86d208cedd7e2a911be0ef',
        '04_qsd_baseband.kicad_sch':'c56d7aa0e7f7973ab6062b2c42f48dc602664af572cb88f924c9f5e598f37315',
        '05_audio.kicad_sch':'3cac1d5a5c9986dc92cf371dfcf62e6468aed3c5547067d3332a1dafa7a8e2e1',
        'ardf80-ng.kicad_pcb':'27451f2e92d2f03cc3a9c2cbc5f17356cb600e74759b451f43fcb2729d232d3e',
        'ardf80-ng.kicad_sym':'c3aacf88b244a44666364b2a02e360b6e764dd926c57b537b6e14b6027e323ac'}
    for name,digest in preserved.items():
        require(hashlib.sha256((PROJECT/name).read_bytes()).hexdigest()==digest,f'Preserved M1/M2 file changed: {name}')
    version=subprocess.check_output(['kicad-cli','version'],text=True).strip()
    require(int(version.split('.')[0])>=10,'KiCad10 or later required')
    # All severities exported; inspect every violation rather than suppress RV1.
    for fmt,name in [('json','erc.json'),('report','erc.rpt')]:
        run('kicad-cli','sch','erc',str(SCHEMATIC),'--severity-all','--units','mm',
            '--format',fmt,'--output',str(output/name))
    erc=json.loads((output/'erc.json').read_text())
    violations=[v for s in erc['sheets'] for v in s['violations']]
    require(len(violations)==1,'Unexpected ERC violation count')
    warn=violations[0]
    require(warn['severity']=='warning' and warn['type']=='footprint_filter' and
            len(warn['items'])==1 and warn['items'][0]['description']=='Symbol RV1 [R_Potentiometer]' and
            warn['description']=="Assigned footprint () doesn't match footprint filters (Potentiometer*)",
            'Unexpected ERC warning/error')
    require(not erc['ignored_checks'],'ERC checks disabled')
    settings=json.loads((PROJECT/'ardf80-ng.kicad_pro').read_text())
    require(not settings.get('erc',{}).get('erc_exclusions',[]),'ERC exclusions prohibited')
    run('kicad-cli','sch','export','netlist',str(SCHEMATIC),'--format','kicadxml','--output',str(output/'netlist.xml'))
    comps,pins=m2.connectivity(output/'netlist.xml')
    oldcomps,oldpins=m2.connectivity(ROOT/'docs/validation/m2/netlist.xml')
    for key,name in oldpins.items():require(pins.get(key)==name,f'M1/M2 pin changed: {key}')
    for ref,old in oldcomps.items():
        require(ref in comps,f'M1/M2 component removed: {ref}')
        for attr in ('value','footprint','datasheet'):
            require(old.findtext(attr)==comps[ref].findtext(attr),f'M1/M2 component {attr} changed: {ref}')
    added={f'R{i}' for i in range(19,35)}|{f'C{i}' for i in range(20,35)}|\
          {'Q2','D3','CT2','L1','RV1','RV2','J5','U5','U6','TP13','TP14'}
    require(set(comps)==set(oldcomps)|added,'Component outside M3 scope')
    # RF, samples and bias must remain exactly unloaded; only select nets gain M3 drivers.
    for net in ('LOOP_W1_P','RF_P','RF_N','I_BB_P','I_BB_N','Q_BB_P','Q_BB_N','QSD_VCM'):
        require({key for key,name in pins.items() if name==net}==
                {key for key,name in oldpins.items() if name==net},f'M2 net loaded/changed: {net}')
    expected={
        'VFO_TANK':[('Q2','3'),('L1','2'),('C23','1'),('CT2','1'),('C25','1'),('C26','1')],
        'VFO_BASE':[('Q2','1'),('R20','2'),('R21','1'),('C22','1')],
        'VFO_EMITTER':[('Q2','2'),('R22','1'),('C23','2'),('C24','1')],
        'VAR_RF':[('C25','2'),('D3','1'),('R23','1')],
        'VAR_K':[('D3','3'),('R24','1')],
        'TUNE_V':[('R34','2'),('C34','1'),('R24','2'),('TP14','1')],
        'TUNE_FLOOR':[('RV1','1'),('J5','1'),('R33','1')],
        'TUNE_WIPER':[('RV1','2'),('J5','2'),('R34','1')],
        'SPAN_TOP':[('R33','2'),('RV2','1')],
        'VFO_3V':[('R19','2'),('C20','1'),('C21','1'),('L1','1'),('R20','1'),('RV1','3'),('J5','3')],
        'BUF_IN':[('R25','2'),('U6','2'),('R26','2'),('R27','1'),('C27','1')],
        'BUF_OUT':[('U6','4'),('R28','1')],
        'VFO_MASTER':[('R28','2'),('U5','3'),('U5','11'),('TP13','1')],
        'JQ0':[('U5','5'),('R29','1'),('R32','1')],
        'JQ1':[('U5','9'),('R30','1')],
        'JQ1_N':[('U5','8'),('R31','1')],
        'JD0':[('R31','2'),('C32','1'),('U5','2')],
        'JD1':[('R32','2'),('C33','1'),('U5','12')],
        'QSD_S0':[('R29','2'),('U4','14'),('R17','1'),('TP5','1')],
        'QSD_S1':[('R30','2'),('U4','2'),('R18','1'),('TP6','1')],
    }
    for name,nodes in expected.items():
        require({key for key,net in pins.items() if net==name}==set(nodes),f'Wrong M3 net: {name}')
    for key in [('U5',p) for p in ('1','4','10','13','14')]+[('U6','5'),('R19','1'),('R26','1')]:
        require(pins[key]=='3V0_CLK',f'Wrong digital power/async input: {key}')
    for key in [('U5','7'),('U6','3'),('D3','2'),('RV2','2'),('RV2','3')]:
        require(pins[key]=='BATT_PROT_N',f'Wrong protected ground: {key}')
    for ref,pin in [('U5','6'),('U6','1')]:require(pins[(ref,pin)].startswith('unconnected-'),'Unused pin unexpectedly connected')
    # Values used by deterministic calculations/model must match fitted schematic.
    values={'L1':'1.8u / 2%','C23':'27p','C24':'220p','C25':'100p','CT2':'5.5-65p',
            'C26':'22p','C27':'10p','R19':'10','R20':'22k','R21':'22k','R22':'1k',
            'R23':'100k','R24':'100k','R25':'470','R26':'130k','R27':'100k',
            'R28':'100','R29':'220','R30':'220','R31':'470','R32':'470',
            'C32':'10p','C33':'10p','R33':'4.7k','R34':'10k','C34':'1u',
            'RV1':'10k LINEAR / TUNE','RV2':'20k / SPAN',
            'U5':'74LVC74AD','U6':'74LVC1G14GV','D3':'MAVR-000405-0287FT'}
    for ref,value in values.items():require(comps[ref].findtext('value')==value,f'Wrong M3 fitted value: {ref}')
    for ref,mpn in [('L1','1008CS-182XGRC'),('Q2','BC847B,215'),('U5','74LVC74AD,118'),
                    ('U6','74LVC1G14GV,125'),('D3','MAVR-000405-0287FT'),('RV2','3296W-1-203LF')]:
        require(comps[ref].find("./fields/field[@name='MPN']").text==mpn,f'Wrong exact part: {ref}')
    fps=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
    for ref,comp in comps.items():
        if ref=='RV1':
            require(comp.find("./property[@name='exclude_from_board']") is not None and
                    not comp.findtext('footprint'),'Off-board RV1 incorrectly assigned/placed')
            continue
        lib,name=comp.findtext('footprint').split(':',1)
        path=(PROJECT/'ardf80-ng.pretty' if lib=='ARDF80' else fps/(lib+'.pretty'))/(name+'.kicad_mod')
        require(path.is_file(),f'Missing footprint: {ref}: {path}')
        native=sexpr(path);require(native[0]=='footprint',f'Invalid footprint: {path}')
        pads={str(p[1]) for p in children(native,'pad') if p[1]}
        nums={p.get('num') for p in comp.findall('./units/unit/pins/pin')}
        require(nums<=pads,f'Footprint pin mismatch: {ref}: {nums-pads}')
    land=sexpr(PROJECT/'ardf80-ng.pretty/L_Coilcraft_1008CS.kicad_mod')
    actual=sorted((p[1],*map(float,children(p,'at')[0][1:3]),*map(float,children(p,'size')[0][1:3])) for p in children(land,'pad'))
    require(actual==[('1',-1.145,0.,1.02,2.54),('2',1.145,0.,1.02,2.54)],'Wrong Coilcraft recommended land pattern')
    library=sexpr(PROJECT/'ardf80-m3.kicad_sym');device=children(library,'symbol')[0]
    libpins={}
    for unit in children(device,'symbol'):
        for pin in children(unit,'pin'):libpins[children(pin,'number')[0][1]]=children(pin,'name')[0][1]
    require(libpins=={'1':'~{R}','2':'D','3':'C','4':'~{S}','5':'Q','6':'~{Q}',
                     '7':'GND','8':'~{Q}','9':'Q','10':'~{S}','11':'C','12':'D','13':'~{R}','14':'VCC'},'LVC74 symbol pinout wrong')
    sheets=list(PROJECT.glob('*.kicad_sch'));require(len(sheets)==6,'Native hierarchy changed')
    for path in sheets:
        native=sexpr(path);require(native[0]=='kicad_sch',f'Invalid native schematic: {path}')
        symbols=children(native,'symbol')
        if path.name in ('ardf80-ng.kicad_sch','05_audio.kicad_sch'):require(not symbols,'Later receiver stage implemented')
        for symbol in symbols:
            properties=children(symbol,'property')
            require(len(properties)==len({p[1] for p in properties}),'Duplicate component field')
            if field(symbol,'Reference').startswith('#'):continue
            for name in ('Manufacturer','MPN','Notes'):require(bool(field(symbol,name)),f'Missing metadata: {name}')
    require(1.65<3*.985<3*1.015<3.6,'Divider outside recommended supply range')
    require(1.65<3*.985<3*1.015<5.5,'Buffer outside recommended supply range')
    data=calculation.calculate();(output/'calculations.json').write_text(json.dumps(data,indent=2)+'\n')
    run('kicad-cli','sch','export','bom',str(SCHEMATIC),'--output',str(output/'BOM_M3.csv'),
        '--fields','Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet',
        '--labels','Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
    run('kicad-cli','sch','export','pdf',str(SCHEMATIC),'--output',str(output/'schematic.pdf'))
    summary={'kicad_version':version,'erc_errors':0,'erc_warnings':1,
        'intentional_warning':'RV1 footprint_filter: off-board tuning pot; exclude_from_board, wired through J5. No footprint invented before mechanical design.',
        'erc_exclusions':0,'disabled_erc_checks':0,'schematic_sheets':len(sheets),
        'components_including_test_pads_and_offboard_pot':len(comps),'m3_components':len(added),
        'm1_m2_sheets_byte_unchanged':True,'m1_m2_connectivity_unchanged':True,
        'reference_files_verified':len(expected_files),'reference_unchanged':True,
        'footprint_pin_audit':'all board components passed; external RV1 pin order checked through J5',
        'johnson_sequence':'00->01->11->10; all four startup states verified',
        'tolerance_corners_conditionally_alignable':data['conditional_corners']['count'],
        'pcb':'unchanged empty native M1 foundation','no_m4_implemented':True}
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))


if __name__=='__main__':
    try:main()
    except (RuntimeError,subprocess.CalledProcessError) as exc:
        print(f'M3 validation failed: {exc}',file=sys.stderr);sys.exit(1)
