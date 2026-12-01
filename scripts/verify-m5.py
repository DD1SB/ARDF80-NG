#!/usr/bin/env python3
"""Export and audit the M5 electrical freeze; native/reference inputs are read-only."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'hardware/kicad'
SCHEMATIC = PROJECT / 'ardf80-ng.kicad_sch'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


m2 = module('m5_helpers', 'verify-m2.py')
require, sexpr, children, field, run = m2.require, m2.sexpr, m2.children, m2.field, m2.run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/m5')
    output = parser.parse_args().output.resolve()
    require(not output.is_relative_to(ROOT / 'reference'), 'reference/ is immutable')
    output.mkdir(parents=True, exist_ok=True)
    expected_files = set()
    for line in (ROOT / 'docs/validation/reference.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        expected_files.add(name)
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest,
                f'Reference changed: {name}')
    require({str(f.relative_to(ROOT)) for f in (ROOT / 'reference').rglob('*') if f.is_file()}
            == expected_files, 'Reference paths changed')
    preserved = {
        '01_power.kicad_sch': 'b5dd7510cf7027f615cc49595b504a0538db1c14e42c2205e9a1d4c886d8db68',
        '03_vfo_clock.kicad_sch': 'a1b0a7e7583f23d66c5ca0f1c90604640c8d578b4c5339324d9cf239b542616c',
        'ardf80-ng.kicad_pcb': '27451f2e92d2f03cc3a9c2cbc5f17356cb600e74759b451f43fcb2729d232d3e',
        'ardf80-ng.kicad_sym': 'c3aacf88b244a44666364b2a02e360b6e764dd926c57b537b6e14b6027e323ac',
        'ardf80-m3.kicad_sym': '47d2f2438a9dd4484ec8b2eabf3710a8637355c09067ab7b3b57de7ff538c91d',
        'ardf80-m4.kicad_sym': 'b96533978006f270737607b9fb8a835e87b4f3976dd438b049c4e743c554b9a8',
        'ardf80-ng.pretty/C_Trimmer_Vishay_BFC280832659.kicad_mod': 'c110778997dec06183323bbd72c60437031b1755ccd8b637fa5cc6b67792e675',
        'ardf80-ng.pretty/L_Coilcraft_1008CS.kicad_mod': 'bd17a44c0a31a9a2efae02fcecc225b6ea8b021a1dd307f702099bf033dd8ef9',
    }
    for name, digest in preserved.items():
        require(hashlib.sha256((PROJECT / name).read_bytes()).hexdigest() == digest,
                f'Preserved file changed: {name}')
    board = sexpr(PROJECT / 'ardf80-ng.kicad_pcb')
    require(board[0] == 'kicad_pcb', 'Invalid native board')
    require(not any(children(board, key) for key in ('footprint', 'segment', 'arc', 'via', 'zone', 'gr_line', 'gr_rect')),
            'PCB placement/routing/outline outside M5')
    version = subprocess.check_output(['kicad-cli', 'version'], text=True).strip()
    require(int(version.split('.')[0]) >= 10, 'KiCad 10 or later required')
    for fmt, name in [('json', 'erc.json'), ('report', 'erc.rpt')]:
        run('kicad-cli', 'sch', 'erc', str(SCHEMATIC), '--severity-all', '--units', 'mm',
            '--format', fmt, '--output', str(output / name))
    erc = json.loads((output / 'erc.json').read_text())
    violations = [v for s in erc['sheets'] for v in s['violations']]
    require(len(violations) == 1, 'Unexpected ERC violation count')
    v = violations[0]
    require(v['severity'] == 'warning' and v['type'] == 'footprint_filter' and
            v['description'] == "Assigned footprint () doesn't match footprint filters (Potentiometer*)" and
            [i['description'] for i in v['items']] == ['Symbol RV1 [R_Potentiometer]'],
            'Unexpected ERC error/warning')
    require(not erc['ignored_checks'], 'Disabled ERC check')
    settings = json.loads((PROJECT / 'ardf80-ng.kicad_pro').read_text())
    require(not settings.get('erc', {}).get('erc_exclusions', []), 'ERC exclusion')
    run('kicad-cli', 'sch', 'export', 'netlist', str(SCHEMATIC), '--format', 'kicadxml',
        '--output', str(output / 'netlist.xml'))
    comps, pins = m2.connectivity(output / 'netlist.xml')
    oldcomps, oldpins = m2.connectivity(ROOT / 'docs/validation/m4/netlist.xml')
    changed = {('J4', '5'): 'VR_WIND_HI', ('J4', '6'): 'VR_WIND_LO'}
    for key, name in oldpins.items():
        require(pins.get(key) == changed.get(key, name), f'Unexpected M1-M4 pin change: {key}')
    for ref, old in oldcomps.items():
        require(ref in comps, f'Old component removed: {ref}')
        for attr in ('value', 'footprint', 'datasheet'):
            if ref == 'RV3' and attr == 'footprint':
                require(comps[ref].findtext(attr) == 'ARDF80:Potentiometer_Bourns_PDB182_K420K',
                        'RV3 must be PCB mounted')
            else:
                require(old.findtext(attr) == comps[ref].findtext(attr), f'Old {attr} changed: {ref}')
    added = {f'R{i}' for i in range(57, 66)} | {f'C{i}' for i in range(52, 56)} | \
            {'Q3', 'Q4', 'Q5', 'RV4', 'SW2', 'J9', 'D4', 'TP17', 'TP18'}
    require(set(comps) == set(oldcomps) | added, 'Components outside M5 scope')

    def net(name, nodes):
        require({key for key, value in pins.items() if value == name} == set(nodes), f'Wrong net: {name}')

    expected = {
        'VR_WIND_HI': [('J4','5'), ('SW2','5')],
        'VR_WIND_LO': [('J4','6'), ('Q5','3')],
        'VR_GATE': [('Q3','3'), ('R57','1'), ('R58','2')],
        'E_ANT': [('D4','1'), ('J9','1'), ('R58','1')],
        'E_BUFFER': [('C52','1'), ('Q3','2'), ('R59','1'), ('TP18','1')],
        'VR_CAS_EMITTER': [('Q4','3'), ('Q5','2')],
        'VR_CAS_BIAS': [('C55','1'), ('Q5','1'), ('R64','2'), ('R65','1')],
        'VR_EMITTER': [('Q4','2'), ('R62','1')],
        'VR_SET': [('R62','2'), ('RV4','1')],
        'VR_BIAS': [('C52','2'), ('Q4','1'), ('R60','2'), ('R61','1')],
        'VR_FEED': [('R63','1'), ('SW2','3')],
        'VR_3V': [('C53','1'), ('C54','1'), ('Q3','1'), ('R60','1'), ('R63','2'),
                   ('R64','1'), ('SW2','6'), ('TP17','1')],
    }
    for name, nodes in expected.items(): net(name, nodes)
    for name in ('LOOP_W1_P','RF_P','RF_N','RX_ATT_P','QSD_VCM','I_BB_P','I_BB_N',
                 'Q_BB_P','Q_BB_N','QSD_S0','QSD_S1','VFO_MASTER','VREF_AUDIO','HP_AC'):
        net(name, [key for key, value in oldpins.items() if value == name])
    ground = [('J9','2'),('D4','2'),('R57','2'),('R59','2'),('R61','2'),('R65','2'),
              ('RV4','2'),('RV4','3'),('C53','2'),('C54','2'),('C55','2')]
    for key in ground: require(pins[key] == 'BATT_PROT_N', f'Wrong protected return: {key}')
    require(pins[('SW2','2')] == '3V0_A', 'Wrong sense supply')
    for key in [('SW2','1'),('SW2','4'),('J4','8')]:
        require(pins[key].startswith('unconnected-'), f'Unused throw/spare must be NC: {key}')
    values = {'Q3':'MMBF4393LT1G','Q4':'BC847B','Q5':'BC847B','R57':'1M','R58':'1k',
              'R59':'1k','R60':'47k','R61':'22k','R62':'68','R63':'47','R64':'10k','R65':'20k',
              'C52':'10n','C53':'10u','C54':'100n','C55':'100n','RV4':'1k',
              'SW2':'TL2230OAF140','D4':'TPD1E01B04','J9':'E ANTENNA'}
    for ref, value in values.items(): require(comps[ref].findtext('value') == value, f'Wrong M5 value: {ref}')
    require(comps['Q3'].find("./fields/field[@name='MPN']").text == 'MMBF4393LT1G', 'Wrong active JFET variant')
    require(comps['R63'].findtext('footprint') == 'Resistor_SMD:R_1206_3216Metric', 'Inrush resistor power package')
    require(comps['D4'].find("./fields/field[@name='MPN']").text == 'TPD1E01B04DPYR', 'Wrong ESD package')
    fps = Path(os.environ.get('KICAD10_FOOTPRINT_DIR', '/usr/share/kicad/footprints'))
    for ref, comp in comps.items():
        if ref == 'RV1':
            require(comp.find("./property[@name='exclude_from_board']") is not None and
                    not comp.findtext('footprint'), 'External DC tuning pot changed')
            continue
        if ref in ('J6','J8'):
            require(comp.find("./property[@name='exclude_from_board']") is not None and
                    comp.find("./property[@name='dnp']") is not None, 'RF/AF harness must not be assembled')
        if ref == 'RV3':
            require(comp.find("./property[@name='exclude_from_board']") is None, 'RV3 must be on board')
        lib, name = comp.findtext('footprint').split(':', 1)
        path = (PROJECT / 'ardf80-ng.pretty' if lib == 'ARDF80' else fps / (lib+'.pretty')) / (name+'.kicad_mod')
        require(path.is_file(), f'Missing footprint: {ref}')
        fp = sexpr(path)
        require(fp[0] == 'footprint', f'Invalid native footprint: {path}')
        pads = {str(p[1]) for p in children(fp, 'pad') if p[1]}
        nums = {p.get('num') for p in comp.findall('./units/unit/pins/pin')}
        require(nums <= pads, f'Footprint pin mismatch: {ref}: {nums-pads}')
    antenna = sexpr(PROJECT / '02_antenna_rf.kicad_sch')
    libsymbols = children(children(antenna,'lib_symbols')[0], 'symbol')
    for name, pinmap in [('Transistor_FET:MMBF4393', {'1':'D','2':'S','3':'G'}),
                         ('Transistor_BJT:BC847', {'1':'B','2':'E','3':'C'})]:
        device = next(s for s in libsymbols if s[1] == name)
        actual = {children(p,'number')[0][1]:children(p,'name')[0][1]
                  for unit in children(device,'symbol') for p in children(unit,'pin')}
        require(actual == pinmap, f'Manufacturer transistor pin map mismatch: {name}')
    for filename, expected_pad_positions, drill in [
        ('Potentiometer_Bourns_PDB182_K420K', {'1':(-5,0),'2':(0,0),'3':(5,0),'4':(-5,5),'5':(0,5),'6':(5,5)}, 1.6),
        ('SW_E-Switch_TL2230', {'1':(-2,-2.5),'2':(0,-2.5),'3':(2,-2.5),'4':(-2,2.5),'5':(0,2.5),'6':(2,2.5)}, .8),
        ('D_Texas_DPY_X1SON_2', {'1':(-.35,0),'2':(.35,0)}, None)]:
        footprint = sexpr(PROJECT / 'ardf80-ng.pretty' / (filename+'.kicad_mod'))
        pads = children(footprint, 'pad')
        require({str(p[1]):tuple(float(x) for x in children(p,'at')[0][1:3]) for p in pads} == expected_pad_positions,
                f'Manufacturer-derived pad positions changed: {filename}')
        if drill:
            require(all(float(children(p,'drill')[0][1]) == drill for p in pads), f'Wrong drill: {filename}')
        else:
            require(all(tuple(float(x) for x in children(p,'size')[0][1:3]) == (.3,.5) for p in pads), 'Wrong TI DPY land sizes')
    rv3_units=0
    for path in PROJECT.glob('*.kicad_sch'):
        native = sexpr(path)
        require(native[0] == 'kicad_sch', f'Invalid native schematic: {path}')
        for symbol in children(native,'symbol'):
            properties = children(symbol,'property')
            require(len(properties) == len({p[1] for p in properties}), 'Duplicate field')
            if field(symbol,'Reference') == 'RV3':
                rv3_units+=1
                require(children(symbol,'on_board')[0][1] == 'yes', 'Both RV3 units must be on board')
            if field(symbol,'Reference').startswith('#'): continue
            for name in ('Manufacturer','MPN','Notes'):
                require(bool(field(symbol,name)), f'Missing metadata: {name}')
    require(rv3_units == 2, 'Exactly two units of one attenuation pot required')
    require(len(list(PROJECT.glob('*.kicad_sch'))) == 6, 'Unnecessary hierarchy')
    calculations = module('m5_calc', 'calculate-m5.py').calculate()
    (output / 'calculations.json').write_text(json.dumps(calculations, indent=2)+'\n')
    # Unmodified earlier analytical assertions still run; their historical verifiers
    # intentionally reject later-stage additions and are for historical checkouts.
    for milestone in (2,3,4):
        data = module(f'm5_prior_calc_{milestone}', f'calculate-m{milestone}.py').calculate()
        (output / f'm{milestone}-recheck.json').write_text(json.dumps(data, indent=2)+'\n')
    run('kicad-cli','sch','export','bom',str(SCHEMATIC),'--output',str(output / 'BOM_M5.csv'),
        '--fields','Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet',
        '--labels','Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
    with (output / 'BOM_M5.csv').open() as stream:
        bom = list(csv.DictReader(stream))
    require(sum(int(row['Quantity']) for row in bom if 'RV3' in row['Reference'].split(',')) == 1,
            'Dual pot counted more than once')
    run('kicad-cli','sch','export','pdf',str(SCHEMATIC),'--output',str(output / 'schematic.pdf'))
    summary = {'kicad_version':version,'erc_errors':0,'erc_warnings':1,
               'intentional_warnings':['RV1 external DC tuning pot; purchasing item, board excluded, no footprint'],
               'erc_exclusions':0,'disabled_erc_checks':0,'schematic_sheets':6,
               'components_including_test_pads_and_external_pots':len(comps),'m5_components':len(added),
               'preserved_files':list(preserved),'old_component_pin_changes':{'J4.5':'VR_WIND_HI','J4.6':'VR_WIND_LO'},
               'm1_m4_electrical_values_preserved':True,
               'physical_integration_correction':'RV3 now PCB mounted; J6/J8 DNP and board excluded; no external RF harness',
               'reference_files_verified':len(expected_files),'reference_unchanged':True,
               'footprint_pin_audit':'Passed all assigned footprints and exact Q3/Q4/Q5 pins; three new manufacturer-derived patterns checked',
               'dc_sweep_count':calculations['dc_sweep_count'],
               'conditional_rf_alignment_count':calculations['conditional_alignment_sweep']['count'],
               'earlier_calculations_rechecked':[2,3,4],
               'normal_current_ma_design_estimate':calculations['current']['normal_total_ma'],
               'pressed_current_ma_design_estimate':calculations['current']['pressed_total_ma'],
               'upper_current_ma_design_allowance':calculations['current']['upper_total_ma'],
               'electrical_feature_freeze':True,'pcb_unchanged_empty':True,
               'scope':'M5 V/R and integration only; no routing, PCB outline, mechanics or added receiver features'}
    (output / 'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    try: main()
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'M5 validation failed: {exc}', file=sys.stderr)
        sys.exit(1)
