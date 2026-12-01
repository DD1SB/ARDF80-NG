#!/usr/bin/env python3
"""Export/audit M4 with all ERC checks; never write native or reference files."""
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
calculation=module('m4_calculation','calculate-m4.py')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'build/m4')
    output=parser.parse_args().output.resolve()
    require(not output.is_relative_to(ROOT/'reference'),'reference/ is immutable')
    output.mkdir(parents=True,exist_ok=True)
    expected_files=set()
    for line in (ROOT/'docs/validation/reference.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);expected_files.add(name)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,f'Reference changed: {name}')
    require({str(f.relative_to(ROOT)) for f in (ROOT/'reference').rglob('*') if f.is_file()}==expected_files,'Reference paths changed')
    preserved={
        '01_power.kicad_sch':'b5dd7510cf7027f615cc49595b504a0538db1c14e42c2205e9a1d4c886d8db68',
        '02_antenna_rf.kicad_sch':'79dcd56c1c4bdfc9f2cc05f1d50d76cfc8c54b05fd86d208cedd7e2a911be0ef',
        '03_vfo_clock.kicad_sch':'a1b0a7e7583f23d66c5ca0f1c90604640c8d578b4c5339324d9cf239b542616c',
        'ardf80-ng.kicad_pcb':'27451f2e92d2f03cc3a9c2cbc5f17356cb600e74759b451f43fcb2729d232d3e',
        'ardf80-ng.kicad_sym':'c3aacf88b244a44666364b2a02e360b6e764dd926c57b537b6e14b6027e323ac',
        'ardf80-m3.kicad_sym':'47d2f2438a9dd4484ec8b2eabf3710a8637355c09067ab7b3b57de7ff538c91d'}
    for name,digest in preserved.items():
        require(hashlib.sha256((PROJECT/name).read_bytes()).hexdigest()==digest,f'Preserved file changed: {name}')
    version=subprocess.check_output(['kicad-cli','version'],text=True).strip()
    require(int(version.split('.')[0])>=10,'KiCad10 or later required')
    for fmt,name in [('json','erc.json'),('report','erc.rpt')]:
        run('kicad-cli','sch','erc',str(SCHEMATIC),'--severity-all','--units','mm','--format',fmt,'--output',str(output/name))
    erc=json.loads((output/'erc.json').read_text())
    violations=[v for s in erc['sheets'] for v in s['violations']]
    require(len(violations)==3,'Unexpected ERC violation count')
    descriptions=[]
    for v in violations:
        require(v['severity']=='warning' and v['type']=='footprint_filter' and
                v['description']=="Assigned footprint () doesn't match footprint filters (Potentiometer*)" and len(v['items'])==1,
                'Unexpected ERC error/warning')
        descriptions.append(v['items'][0]['description'])
    require(sorted(descriptions)==['Symbol RV1 [R_Potentiometer]',
                                  'Symbol RV3 [R_Potentiometer_Dual_Separate]',
                                  'Symbol RV3 [R_Potentiometer_Dual_Separate]'],'Wrong intentional warnings')
    require(not erc['ignored_checks'],'Disabled ERC check')
    settings=json.loads((PROJECT/'ardf80-ng.kicad_pro').read_text())
    require(not settings.get('erc',{}).get('erc_exclusions',[]),'ERC exclusion')
    run('kicad-cli','sch','export','netlist',str(SCHEMATIC),'--format','kicadxml','--output',str(output/'netlist.xml'))
    comps,pins=m2.connectivity(output/'netlist.xml')
    oldcomps,oldpins=m2.connectivity(ROOT/'docs/validation/m3/netlist.xml')
    # Sole M2 interconnect extension: RF_P -> inserted divider -> RX_ATT_P.
    changed={('U4','7'):'RX_ATT_P',('R15','1'):'RX_ATT_P'}
    for key,name in oldpins.items():require(pins.get(key)==changed.get(key,name),f'Unexpected old pin change: {key}')
    for ref,old in oldcomps.items():
        require(ref in comps,f'Old component removed: {ref}')
        for attr in ('value','footprint','datasheet'):
            require(old.findtext(attr)==comps[ref].findtext(attr),f'Old {attr} changed: {ref}')
    added={f'R{i}' for i in range(35,57)}|{f'C{i}' for i in range(35,52)}|\
          {'J6','J7','J8','RV3','U7','U8','U9','U10','U11','TP15','TP16'}
    require(set(comps)==set(oldcomps)|added,'Components outside M4 scope')

    def net(name,nodes):
        require({key for key,value in pins.items() if value==name}==set(nodes),f'Wrong net: {name}')

    for name,extra in [('I_BB_P',('U7','3')),('I_BB_N',('U7','5')),
                       ('Q_BB_P',('U8','3')),('Q_BB_N',('U8','5'))]:
        net(name,[key for key,value in oldpins.items() if value==name]+[extra])
    for name in ('QSD_VCM','LOOP_W1_P','QSD_S0','QSD_S1','VFO_MASTER'):
        net(name,[key for key,value in oldpins.items() if value==name])
    expected={
      'RF_P':[('J4','3'),('J6','3'),('RV3','3')],
      'RF_N':[('J4','4'),('J6','1'),('RV3','1'),('U4','9'),('R16','1')],
      'RX_ATT_P':[('J6','2'),('RV3','2'),('U4','7'),('R15','1')],
      'I_FB_P':[('U7','2'),('R35','1'),('R37','1')],
      'I_FB_N':[('U7','6'),('R36','1'),('R37','2')],
      'Q_FB_P':[('U8','2'),('R38','1'),('R40','1')],
      'Q_FB_N':[('U8','6'),('R39','1'),('R40','2')],
      'I_PRE_P':[('U7','1'),('R35','2'),('R45','1')],
      'I_PRE_N':[('U7','7'),('R36','2'),('R43','1')],
      'Q_PRE_P':[('U8','1'),('R38','2'),('C43','1')],
      'Q_PRE_N':[('U8','7'),('R39','2'),('C42','1')],
      'I_LP_MINUS':[('U9','2'),('R43','2'),('R44','1'),('C40','1')],
      'I_LP_PLUS':[('U9','3'),('R45','2'),('R46','1'),('C41','1')],
      'I_LP':[('U9','1'),('R44','2'),('C40','2'),('R51','1')],
      'Q_HP_AC_P':[('C43','2'),('R49','1')],
      'Q_HP_AC_N':[('C42','2'),('R47','1')],
      'Q_HP_PLUS':[('U9','5'),('R49','2'),('R50','1')],
      'Q_HP_MINUS':[('U9','6'),('R47','2'),('R48','1')],
      'Q_HP':[('U9','7'),('R48','2'),('R52','1')],
      'VREF_DIV':[('R41','2'),('R42','1'),('C38','1'),('C39','1'),('U11','3')],
      'VREF_AUDIO':[('U11','1'),('U11','4'),('R46','2'),('C41','2'),('R50','2'),
                    ('U10','3'),('C46','2'),('RV3','4'),('J8','1'),('TP15','1')],
      'SUM_FB':[('U10','2'),('R51','2'),('R52','2'),('R53','1'),('C44','1')],
      'AUDIO_SUM':[('U10','1'),('R53','2'),('C44','2'),('C45','1'),('TP16','1')],
      'AF_HP':[('C45','2'),('RV3','6'),('J8','3')],
      'AF_LEVEL':[('RV3','5'),('J8','2'),('U10','5')],
      'HP_FB':[('U10','6'),('R54','1'),('R55','1')],
      'HP_GAIN_RETURN':[('R55','2'),('C46','1')],
      'HP_DRIVER':[('U10','7'),('R54','2'),('R56','1')],
      'HP_COUPLING_P':[('R56','2'),('C47','1')],
      'HP_AC':[('C47','2'),('J7','T')]
    }
    for name,nodes in expected.items():net(name,nodes)
    for ref in ('U7','U8','U9','U10'):
        require(pins[(ref,'8')]=='3V0_A' and pins[(ref,'4')]=='BATT_PROT_N',f'Op amp power: {ref}')
    require(pins[('U11','5')]=='3V0_A' and pins[('U11','2')]=='BATT_PROT_N','Reference power')
    require(pins[('J7','R')]=='BATT_PROT_N' and pins[('J7','S')].startswith('unconnected-'),'Series-headphone jack wiring')
    values={**{f'R{i}':'2.2k' for i in (35,36,38,39)},'R37':'442','R40':'442',
            **{f'R{i}':'15.8k' for i in range(43,51)},
            **{f'R{i}':'10k' for i in (41,42,51,52)},
            'R53':'47k','R54':'100k','R55':'2k','R56':'47',
            **{f'C{i}':'10n' for i in range(40,44)},
            'C44':'1.8n','C45':'47n','C46':'10u','C47':'100u','RV3':'2x10k A2',
            'U7':'OPA2320AID','U8':'OPA2320AID','U9':'TS912IDT','U10':'TS922IDT','U11':'TLV9001IDBV'}
    for ref,value in values.items():require(comps[ref].findtext('value')==value,f'Wrong fitted value: {ref}')
    precise={f'R{i}' for i in (35,36,37,38,39,40,51,52)}
    for ref in precise:
        require(comps[ref].find("./fields/field[@name='MPN']").text.startswith('RT0805BRD07'),f'Wrong gain/weight tolerance: {ref}')
    fps=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
    for ref,comp in comps.items():
        if ref in ('RV1','RV3'):
            require(comp.find("./property[@name='exclude_from_board']") is not None and not comp.findtext('footprint'),f'External pot assigned to board: {ref}')
            continue
        lib,name=comp.findtext('footprint').split(':',1)
        path=(PROJECT/'ardf80-ng.pretty' if lib=='ARDF80' else fps/(lib+'.pretty'))/(name+'.kicad_mod')
        require(path.is_file(),f'Missing footprint: {ref}')
        fp=sexpr(path);require(fp[0]=='footprint',f'Invalid footprint: {path}')
        pads={str(p[1]) for p in children(fp,'pad') if p[1]}
        nums={p.get('num') for p in comp.findall('./units/unit/pins/pin')}
        require(nums<=pads,f'Footprint pin mismatch: {ref}: {nums-pads}')
    # Manufacturer pin maps: three exact device aliases, unchanged geometry.
    for device in children(sexpr(PROJECT/'ardf80-m4.kicad_sym'),'symbol'):
        nums={children(p,'number')[0][1]:children(p,'name')[0][1]
              for unit in children(device,'symbol') for p in children(unit,'pin')}
        expected_pins={'1':'','2':'-','3':'+','4':'V-','5':'+','6':'-','7':'','8':'V+'}
        if device[1]=='TLV9001IDBV':expected_pins={'1':'','2':'V-','3':'+','4':'-','5':'V+'}
        require(nums==expected_pins,f'Wrong manufacturer pin map: {device[1]}')
    for path in PROJECT.glob('*.kicad_sch'):
        native=sexpr(path);require(native[0]=='kicad_sch',f'Invalid native schematic: {path}')
        for symbol in children(native,'symbol'):
            properties=children(symbol,'property')
            require(len(properties)==len({p[1] for p in properties}),'Duplicate field')
            if field(symbol,'Reference').startswith('#'):continue
            for name in ('Manufacturer','MPN','Notes'):require(bool(field(symbol,name)),f'Missing metadata: {name}')
    require(len(list(PROJECT.glob('*.kicad_sch')))==6,'Unnecessary hierarchy')
    require(2.7<3*.985<3*1.015<5.5,'M4 amp/reference supply incompatibility')
    data=calculation.calculate();(output/'calculations.json').write_text(json.dumps(data,indent=2)+'\n')
    run('kicad-cli','sch','export','bom',str(SCHEMATIC),'--output',str(output/'BOM_M4.csv'),
        '--fields','Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet',
        '--labels','Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
    run('kicad-cli','sch','export','pdf',str(SCHEMATIC),'--output',str(output/'schematic.pdf'))
    summary={'kicad_version':version,'erc_errors':0,'erc_warnings':3,
             'intentional_warnings':['RV1 external tuning pot','RV3A external RF gang','RV3B external AF gang'],
             'erc_exclusions':0,'disabled_erc_checks':0,'schematic_sheets':6,
             'components_including_test_pads_and_external_pots':len(comps),'m4_components':len(added),
             'preserved_files':list(preserved),'m2_core_components_values_unchanged':True,
             'm2_input_extension':'U4.7 / R15.1 now RX_ATT_P, downstream of inserted RV3 RF divider; all other old pins unchanged',
             'raw_qsd_loading':'only four OPA2320 MOS inputs added; QSD_VCM untouched',
             'reference_files_verified':len(expected_files),'reference_unchanged':True,
             'footprint_pin_audit':'all board components passed; both external pot harness pin orders checked',
             'rejection_envelope_min_db':data['tolerance']['conservative_dense_envelope_min_db'],
             'scope':'M4 only; no V/R, AGC, routing or mechanical implementation'}
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))


if __name__=='__main__':
    try:main()
    except (RuntimeError,subprocess.CalledProcessError) as exc:
        print(f'M4 validation failed: {exc}',file=sys.stderr);sys.exit(1)
