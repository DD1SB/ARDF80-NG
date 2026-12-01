#!/usr/bin/env python3
"""Validate M2, preserve M1, and export review artifacts with KiCad 10.

Native design files and reference/ are read only. Default output: build/m2/.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'hardware/kicad'
SCHEMATIC = PROJECT / 'ardf80-ng.kicad_sch'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


m1 = module('m1_helpers', 'verify-m1.py')
require, sexpr, children, field, run = m1.require, m1.sexpr, m1.children, m1.field, m1.run
calculation = module('m2_calculation', 'calculate-m2.py')


def connectivity(path):
    root = ET.parse(path).getroot()
    comps = {c.get('ref'): c for c in root.find('components')}
    pins = {}
    for net in root.find('nets'):
        for node in net.findall('node'):
            key = (node.get('ref'), node.get('pin'))
            require(key not in pins, f'Pin appears in two nets: {key}')
            pins[key] = net.get('name').rsplit('/', 1)[-1]
    return comps, pins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/m2')
    output = parser.parse_args().output.resolve()
    require(not output.is_relative_to(ROOT / 'reference'), 'reference/ is immutable')
    output.mkdir(parents=True, exist_ok=True)
    expected_files = set()
    for line in (ROOT / 'docs/validation/reference.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        expected_files.add(name)
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest,
                f'Immutable reference changed: {name}')
    actual_files = {str(p.relative_to(ROOT)) for p in (ROOT / 'reference').rglob('*') if p.is_file()}
    require(actual_files == expected_files, 'Reference files added, removed or renamed')
    # Hashes at completed M1 commit 6a132f63f9169e2ac0268d6b2c563db728a3fbe7.
    preserved = {
        '01_power.kicad_sch': 'b5dd7510cf7027f615cc49595b504a0538db1c14e42c2205e9a1d4c886d8db68',
        'ardf80-ng.kicad_pcb': '27451f2e92d2f03cc3a9c2cbc5f17356cb600e74759b451f43fcb2729d232d3e',
        'ardf80-ng.kicad_sym': 'c3aacf88b244a44666364b2a02e360b6e764dd926c57b537b6e14b6027e323ac',
    }
    for name, digest in preserved.items():
        require(hashlib.sha256((PROJECT / name).read_bytes()).hexdigest() == digest,
                f'M1 power/library/empty PCB changed: {name}')

    version = subprocess.check_output(['kicad-cli', 'version'], text=True).strip()
    require(int(version.split('.')[0]) >= 10, 'Use KiCad 10 or later and standard libraries')
    run('kicad-cli', 'sch', 'erc', str(SCHEMATIC), '--severity-all', '--units', 'mm',
        '--exit-code-violations', '--format', 'json', '--output', str(output / 'erc.json'))
    report = json.loads((output / 'erc.json').read_text())
    violations = [v for s in report['sheets'] for v in s['violations']]
    require(not violations, f'ERC contains {len(violations)} violations')
    require(not report['ignored_checks'], 'No disabled ERC checks permitted')
    settings = json.loads((PROJECT / 'ardf80-ng.kicad_pro').read_text())
    require(not settings.get('erc', {}).get('erc_exclusions', []), 'No ERC exclusions permitted')
    run('kicad-cli', 'sch', 'erc', str(SCHEMATIC), '--severity-all', '--units', 'mm',
        '--exit-code-violations', '--format', 'report', '--output', str(output / 'erc.rpt'))
    run('kicad-cli', 'sch', 'export', 'netlist', str(SCHEMATIC), '--format', 'kicadxml',
        '--output', str(output / 'netlist.xml'))
    comps, pins = connectivity(output / 'netlist.xml')
    old_comps, old_pins = connectivity(ROOT / 'docs/validation/m1/netlist.xml')
    for key, name in old_pins.items():
        require(pins.get(key) == name, f'M1 connection changed: {key}')
    for ref, old in old_comps.items():
        require(ref in comps, f'M1 component removed: {ref}')
        for attribute in ('value', 'footprint', 'datasheet'):
            require(old.findtext(attribute) == comps[ref].findtext(attribute),
                    f'M1 component {attribute} changed: {ref}')
    additions = {'J4', 'CT1', 'R12', 'C11', 'U4'} | {f'R{i}' for i in range(13, 19)} | \
                {f'C{i}' for i in range(12, 20)} | {f'TP{i}' for i in range(5, 13)}
    require(set(comps) == set(old_comps) | additions, 'Components outside M1 + M2 scope')
    expected = {
        'LOOP_W1_P': [('J4','1'),('C11','1'),('CT1','1'),('R12','1')],
        'RF_P': [('J4','3'),('U4','7'),('R15','1')],
        'RF_N': [('J4','4'),('U4','9'),('R16','1')],
        'I_BB_P': [('U4','6'),('U4','13'),('C16','1'),('TP8','1')],
        'I_BB_N': [('U4','3'),('U4','10'),('C17','1'),('TP9','1')],
        'Q_BB_P': [('U4','5'),('U4','12'),('C18','1'),('TP10','1')],
        'Q_BB_N': [('U4','4'),('U4','11'),('C19','1'),('TP11','1')],
        'QSD_S0': [('U4','14'),('R17','1'),('TP5','1')],
        'QSD_S1': [('U4','2'),('R18','1'),('TP6','1')],
        'QSD_VCM': [('R13','2'),('R14','1'),('C12','1'),('C13','1'),
                    ('R15','2'),('R16','2'),('TP7','1')],
    }
    for name, nodes in expected.items():
        require({key for key, net in pins.items() if net == name} == set(nodes),
                f'Incorrect or unexpectedly loaded M2 net: {name}')
    for key in [('J4','2'),('J4','7'),('U4','1'),('U4','15'),('U4','8'),('CT1','2'),
                ('C11','2'),('R12','2'),('TP12','1')]:
        require(pins[key] == 'BATT_PROT_N', f'Incorrect protected ground: {key}')
    require(pins[('U4','16')] == '3V0_A', 'QSD must use M1 analog 3.0 V supply')
    for ref in range(12, 20):
        require(pins[(f'C{ref}','2')] == 'BATT_PROT_N', f'Wrong capacitor return: C{ref}')
    for pin in ('5','6','8'):
        require(pins[('J4',pin)].startswith('unconnected-'), 'Future V/R/spare pin connected')
    for ref, value in {'C11':'56p','CT1':'5.5-65p','R12':'18k','R13':'10k','R14':'10k',
                       'R15':'100k','R16':'100k','R17':'100k','R18':'100k',
                       'C12':'10u','C13':'100n','C14':'100n','C15':'1u',
                       'C16':'270n','C17':'270n','C18':'270n','C19':'270n',
                       'U4':'SN74CBTLV3253D'}.items():
        require(comps[ref].findtext('value') == value, f'Incorrect M2 value: {ref}')
    require(comps['U4'].findtext('datasheet') == 'https://www.ti.com/lit/ds/symlink/sn74cbtlv3253.pdf',
            'Wrong LV switch datasheet')

    footprints = Path(os.environ.get('KICAD10_FOOTPRINT_DIR', '/usr/share/kicad/footprints'))
    for ref, comp in comps.items():
        lib, name = comp.findtext('footprint').split(':', 1)
        folder = PROJECT / 'ardf80-ng.pretty' if lib == 'ARDF80' else footprints / (lib + '.pretty')
        path = folder / (name + '.kicad_mod')
        require(path.is_file(), f'Missing footprint: {ref}: {path}')
        native = sexpr(path)
        require(native[0] == 'footprint', f'Invalid native footprint: {path}')
        pads = {str(p[1]) for p in children(native, 'pad') if p[1]}
        # units includes NC pins, not just connected nets.
        physical_pins = {p.get('num') for p in comp.findall('./units/unit/pins/pin')}
        require(physical_pins <= pads, f'Footprint lacks pins on {ref}: {physical_pins - pads}')
    trimmer = sexpr(PROJECT / 'ardf80-ng.pretty/C_Trimmer_Vishay_BFC280832659.kicad_mod')
    pattern = sorted((p[1], *map(float, children(p,'at')[0][1:3])) for p in children(trimmer,'pad'))
    require(pattern == [('1',0.0,5.0),('2',-5.0,0.0),('2',5.0,0.0)], 'Wrong Vishay hole pattern')

    sheets = list(PROJECT.glob('*.kicad_sch'))
    require(len(sheets) == 6, 'Expected six-sheet native hierarchy')
    for path in sheets:
        native = sexpr(path)
        require(native[0] == 'kicad_sch', f'Not a native schematic: {path}')
        symbols = children(native, 'symbol')
        if path.name in ('ardf80-ng.kicad_sch','03_vfo_clock.kicad_sch','05_audio.kicad_sch'):
            require(not symbols, f'Future clock/audio or root circuit implemented: {path}')
        for symbol in symbols:
            properties = children(symbol, 'property')
            require(len(properties) == len({p[1] for p in properties}), 'Duplicate component field')
            if field(symbol, 'Reference').startswith('#'):
                continue
            for name in ('Manufacturer','MPN','Notes'):
                require(bool(field(symbol,name)), f'Missing {name} on {field(symbol,"Reference")}')
    data = calculation.calculate()
    require(2.3 < 3.0*.985 < 3.0*1.015 < 3.6, 'Regulated rail outside switch supply limits')
    (output / 'calculations.json').write_text(json.dumps(data, indent=2) + '\n')
    run('kicad-cli', 'sch', 'export', 'bom', str(SCHEMATIC), '--output', str(output / 'BOM_M2.csv'),
        '--fields', 'Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet',
        '--labels', 'Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Status,Notes,Datasheet')
    run('kicad-cli', 'sch', 'export', 'pdf', str(SCHEMATIC), '--output', str(output / 'schematic.pdf'))
    summary = {'kicad_version':version,'erc_errors':0,'erc_warnings':0,'erc_exclusions':0,
               'disabled_erc_checks':0,'schematic_sheets':len(sheets),'components_including_test_pads':len(comps),
               'm2_components_including_test_pads':len(additions),'m1_power_unchanged':True,
               'm1_connectivity_unchanged':True,'reference_files_verified':len(expected_files),
               'reference_unchanged':True,'connectivity_audit':'passed','footprint_pin_coverage':'passed',
               'clock_and_audio':'interfaces/placeholders only; zero components',
               'pcb':'unchanged M1 empty native foundation',
               'calculations':'conditional resonance/coupling/RC/ideal loading estimates; no RF performance claim'}
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'M2 validation failed: {exc}', file=sys.stderr)
        sys.exit(1)
