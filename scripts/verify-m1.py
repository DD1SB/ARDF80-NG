#!/usr/bin/env python3
"""Validate M1 using KiCad's parsed connectivity, footprints and source hashes.

Requires KiCad 10 and its standard libraries. Default output is ignored build/m1.
This does not generate or modify reference files or native design files.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'hardware/kicad'
SCHEMATIC = PROJECT / 'ardf80-ng.kicad_sch'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sexpr(path):
    stack = []
    result = None
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', path.read_text()):
        if token == '(':
            node = []
            if stack:
                stack[-1].append(node)
            stack.append(node)
        elif token == ')':
            require(bool(stack), f'Unbalanced native file: {path}')
            result = stack.pop()
        else:
            require(bool(stack), f'Token outside native structure: {path}')
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    require(not stack and result is not None, f'Incomplete native file: {path}')
    return result


def children(node, tag):
    return [n for n in node if isinstance(n, list) and n and n[0] == tag]


def field(node, name):
    return next(n[2] for n in children(node, 'property') if n[1] == name)


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/m1')
    args = parser.parse_args()
    output = args.output.resolve()
    # A validation destination must never be inside immutable source material.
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

    version = subprocess.check_output(['kicad-cli', 'version'], text=True).strip()
    require(int(version.split('.')[0]) >= 10, 'Use KiCad 10 or later with its standard libraries')
    run('kicad-cli', 'sch', 'erc', str(SCHEMATIC), '--severity-all', '--units', 'mm',
        '--exit-code-violations', '--format', 'json', '--output', str(output / 'erc.json'))
    report = json.loads((output / 'erc.json').read_text())
    violations = [v for s in report['sheets'] for v in s['violations']]
    require(not violations, f'ERC contains {len(violations)} violations')
    require(not report['ignored_checks'], 'ERC checks must not be disabled')
    settings = json.loads((PROJECT / 'ardf80-ng.kicad_pro').read_text())
    require(not settings.get('erc', {}).get('erc_exclusions', []), 'No ERC exclusions permitted')
    run('kicad-cli', 'sch', 'export', 'netlist', str(SCHEMATIC), '--format', 'kicadxml',
        '--output', str(output / 'netlist.xml'))
    netlist = ET.parse(output / 'netlist.xml').getroot()
    comps = {c.get('ref'): c for c in netlist.find('components')}
    nets = {}
    pin_nets = {}
    for net in netlist.find('nets'):
        name = net.get('name').rsplit('/', 1)[-1]
        nodes = {(n.get('ref'), n.get('pin')) for n in net.findall('node')}
        require(name not in nets, f'Ambiguous net name: {name}')
        nets[name] = nodes
        for node in nodes:
            require(node not in pin_nets, f'Pin appears in two nets: {node}')
            pin_nets[node] = name

    expected = {
        'USB_5V': [('J1', p) for p in ('A4', 'A9', 'B4', 'B9')] +
                  [('U1', '4'), ('U1', '8'), ('R4', '1'), ('R6', '1'), ('R7', '1'), ('TP1', '1')],
        'BATT_PROT_P': [('J2', '1'), ('U1', '5'), ('SW1', '2'), ('R8', '1'), ('TP2', '1')],
        'BATT_RAW_N': [('J2', '2'), ('U2', '6'), ('Q1', '1'), ('C4', '2')],
        'BATT_PROT_N': [('U1', '3'), ('U1', '9'), ('U3', '2'), ('Q1', '3'),
                        ('R1', '2'), ('R2', '2'), ('R3', '2'), ('R5', '2'),
                        ('RT1', '2'), ('R9', '2'), ('J3', '2'), ('TP4', '1'), ('J1', 'SH')],
        'PROT_VCC': [('R8', '2'), ('U2', '5'), ('C4', '1')],
        'PROT_VM': [('R9', '1'), ('U2', '2')],
        'PROT_OD': [('U2', '1'), ('Q1', '6')],
        'PROT_OC': [('U2', '3'), ('Q1', '4')],
        'PROT_D_COMMON': [('Q1', '2'), ('Q1', '5')],
        'TEMP_SENSE': [('U1', '1'), ('R4', '2'), ('R5', '1'), ('RT1', '1')],
        'PROG': [('U1', '2'), ('R3', '1')],
        'BATT_SW': [('SW1', '1'), ('U3', '1'), ('U3', '3'), ('J3', '1')],
        '3V0_RX': [('U3', '5'), ('R10', '1'), ('R11', '1'), ('C7', '1'), ('C8', '1'), ('TP3', '1')],
        '3V0_A': [('R10', '2'), ('C9', '1')],
        '3V0_CLK': [('R11', '2'), ('C10', '1'), ('J3', '3')],
        'CHRG_N': [('U1', '7'), ('D1', '1')],
        'STDBY_N': [('U1', '6'), ('D2', '1')],
    }
    for name, nodes in expected.items():
        for node in nodes:
            require(pin_nets.get(node) == name, f'{node}: expected {name}, got {pin_nets.get(node)}')
    require(nets['BATT_RAW_N'] == set(expected['BATT_RAW_N']), 'Raw cell return has unexpected bypass')
    require(nets['PROT_D_COMMON'] == set(expected['PROT_D_COMMON']), 'MOSFET common drain escaped protection')
    for left, right in [('J1', 'R1'), ('J1', 'R2'), ('R6', 'D1'), ('R7', 'D2')]:
        node1 = (left, 'A5' if right == 'R1' else 'B5') if left == 'J1' else (left, '2')
        node2 = (right, '1') if left == 'J1' else (right, '2')
        require(pin_nets[node1] == pin_nets[node2], f'USB/LED series connection wrong: {left}, {right}')
    require(pin_nets[('J1', 'A5')] != pin_nets[('J1', 'B5')], 'CC1/CC2 must have separate Rd resistors')
    for ref, value in {'R1':'5.1k','R2':'5.1k','R3':'3.3k','R4':'4.7k','R5':'51k',
                       'R8':'100','R9':'47k','R10':'0','R11':'0','C5':'4.7u','C6':'100n',
                       'C7':'4.7u','C8':'100n','U3':'TPS7A2030PDBVR'}.items():
        require(comps[ref].findtext('value') == value, f'Incorrect M1 component: {ref}')

    expected_refs = {'J1','J2','J3','U1','U2','U3','Q1','SW1','D1','D2','RT1'} | \
                    {f'R{i}' for i in range(1,12)} | {f'C{i}' for i in range(1,11)} | \
                    {f'TP{i}' for i in range(1,5)}
    require(set(comps) == expected_refs, 'Components outside the M1 power scope')
    footprint_root = Path(os.environ.get('KICAD10_FOOTPRINT_DIR', '/usr/share/kicad/footprints'))
    for ref, comp in comps.items():
        lib, name = comp.findtext('footprint').split(':', 1)
        path = footprint_root / (lib + '.pretty') / (name + '.kicad_mod')
        require(path.is_file(), f'Missing standard footprint: {ref}: {path}')
        pads = {str(p[1]) for p in children(sexpr(path), 'pad') if p[1]}
        physical_pins = {pin for r, pin in pin_nets if r == ref}
        require(physical_pins <= pads, f'Footprint lacks pins on {ref}: {physical_pins - pads}')
    sheets = list(PROJECT.glob('*.kicad_sch'))
    require(len(sheets) == 6, 'Expected root, power and four placeholder sheets')
    for path in sheets:
        native = sexpr(path)
        require(native[0] == 'kicad_sch', f'Not a native KiCad schematic: {path}')
        symbols = children(native, 'symbol')
        if path.name not in ('ardf80-ng.kicad_sch','01_power.kicad_sch'):
            require(not symbols, f'Future block implemented prematurely: {path}')
        for symbol in symbols:
            if field(symbol, 'Reference').startswith('#'):
                continue
            for name in ('Manufacturer', 'MPN', 'Notes'):
                require(bool(field(symbol, name)), f'Missing {name} on {field(symbol, "Reference")}')
    board = sexpr(PROJECT / 'ardf80-ng.kicad_pcb')
    require(board[0] == 'kicad_pcb', 'Not a native KiCad PCB')
    require(not any(children(board, k) for k in ('footprint','segment','via','zone','gr_line','gr_arc','gr_rect')),
            'M1 PCB foundation must have no placement, outline or routing')
    power = sexpr(PROJECT / '01_power.kicad_sch')
    j3 = next(s for s in children(power, 'symbol') if field(s, 'Reference') == 'J3')
    require(children(j3, 'dnp')[0][1] == 'yes', 'Future clock connector must be DNP')
    run('kicad-cli', 'sch', 'export', 'bom', str(SCHEMATIC), '--output', str(output / 'BOM_M1.csv'),
        '--fields', 'Reference,Value,QUANTITY,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Notes,Datasheet',
        '--labels', 'Reference,Value,Quantity,DNP,Footprint,Manufacturer,MPN,Supplier,LCSC,Notes,Datasheet')
    run('kicad-cli', 'sch', 'export', 'pdf', str(SCHEMATIC), '--output', str(output / 'schematic.pdf'))
    summary = {'kicad_version':version,'erc_errors':0,'erc_warnings':0,'erc_exclusions':0,
               'schematic_sheets':len(sheets),'power_components_including_test_pads':len(comps),
               'reference_files_verified':len(expected_files),'reference_unchanged':True,
               'connectivity_audit':'passed','footprint_pin_coverage':'passed',
               'future_sheets':'interfaces only; no components','pcb':'native empty foundation'}
    (output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'M1 validation failed: {exc}', file=sys.stderr)
        sys.exit(1)
