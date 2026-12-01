#!/usr/bin/env python3
"""Build/check a purchasing view without editing any frozen Rev-A input.

Default: check existing outputs. --write: write only the derived CSV/reports.
Offline and deterministic: supplier research lives in reva-sourcing.json.
"""
import argparse
import collections
import csv
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'hardware/BOM_REVA.csv'
OUTPUT = ROOT / 'hardware/BOM_PROCUREMENT_REVA.csv'
SOURCING = ROOT / 'hardware/procurement/reva-sourcing.json'
VALID = ROOT / 'docs/validation/bom-procurement'
RESEARCH = json.loads(SOURCING.read_text())
BASE = RESEARCH['working_base_commit']
RELEASE = RESEARCH['electrical_release_commit']

COLUMNS = [
    'Item', 'References', 'Qty_per_PCB', 'Qty_1_PCB', 'Qty_5_PCB',
    'Recommended_buy_qty_1', 'Recommended_buy_qty_5', 'Value', 'Description',
    'Package', 'Criticality', 'Manufacturer', 'Device_MPN',
    'Preferred_supplier', 'Preferred_supplier_SKU', 'Supplier_packaging', 'MOQ',
    'Alternative_supplier', 'Alternative_SKU', 'Procurement_class', 'DNP',
    'Already_on_hand', 'Notes', 'Footprint', 'Source_MPN',
    'Preferred_orderable_MPN', 'Tolerance', 'Dielectric', 'Voltage_rating',
    'Temperature_coefficient', 'Electrical_requirements', 'Order_multiple',
    'MOQ_status', 'Sourcing_status', 'Preferred_product_URL',
    'Alternative_MPN', 'Alternative_product_URL', 'Supplier_evidence_URL', 'Manufacturer_URL',
    'Date_checked', 'Spare_policy', 'Unit_price_1', 'Extended_price_1',
    'Unit_price_5', 'Extended_price_5', 'Currency', 'Price_date_checked',
]


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def refkey(ref):
    prefix, number = re.fullmatch(r'([A-Z]+)(\d+)', ref).groups()
    return prefix, int(number)


def signature(row):
    """Explicit purchasing requirements; functional labels are not tolerances."""
    ref, mpn = row['Reference'], row['MPN']
    spec = dict(tolerance='', dielectric='', voltage='', tcr='')
    if row['AssemblyClass'] == 'PCB feature':
        return 'NOT_PURCHASED', spec, 'Bare test pads fabricated with PCB; no purchased component'
    if re.fullmatch(r'R\d+', ref):
        watt = '0.25W' if '1206' in row['Footprint'] else '0.125W'
        if mpn.startswith('RT'):
            spec.update(tolerance='0.1%', tcr='<=25ppm/C')
            return 'EXACT', spec, f"{row['Value']} ohm; thin film; 0.1%; >= {watt}; <=25ppm/C; exact qualified MPN"
        if row['Value'] == '0':
            return 'GENERIC', spec, '0-ohm jumper; 0805; <=50mohm; rated >=1A; fitted link (not ferrite)'
        spec.update(tolerance='1%', tcr='<=200ppm/C' if row['Value'] == '10' else '<=100ppm/C')
        return 'GENERIC', spec, f"{row['Value']} ohm; 1%; >= {watt}; {spec['tcr']}; same footprint; rated working voltage >=25V"
    if re.fullmatch(r'C\d+', ref):
        if mpn.startswith('UWT'):
            spec.update(tolerance='20%', voltage='>=10V')
            return 'GENERIC', spec, '100uF polarized aluminium electrolytic; 20%; >=10V; 6.3mm diameter, <=5.4mm body; same pads/polarity; ordinary audio coupling, no special ESR specification'
        dielectric = 'C0G/NP0' if re.match(r'C0805C\d{3}G5G', mpn) else ('X5R' if mpn == 'GRM21BR61C106KE15L' else 'X7R')
        spec.update(tolerance='2%' if dielectric == 'C0G/NP0' else '10%', dielectric=dielectric,
                    voltage='>=16V' if mpn.startswith('GRM') else '>=50V',
                    tcr='0 +/-30ppm/C' if dielectric == 'C0G/NP0' else '')
        critical = dielectric == 'C0G/NP0' or mpn == 'C0805C274K5RACTU'
        return ('EXACT' if critical else 'GENERIC'), spec, f"{row['Value']}F; 0805 MLCC; {dielectric}; {spec['tolerance']}; {spec['voltage']}; nominal value unchanged"
    if ref == 'RT1':
        spec.update(tolerance='5%', tcr='B25/85=3570K (not 3430K)')
        return 'EXACT', spec, '10kohm NTC at25C; 5%; B25/85=3570K; exact NTCS0805E3103JMT; cell thermal contact required'
    return 'EXACT', spec, 'Exact qualified manufacturer/MPN and package; substitutions require explicit design review; preserve mechanical pin/shaft geometry where applicable'


def procurement_class(row):
    if row['DNP'] == 'YES':
        return 'OPTIONAL_DNP'
    if row['AssemblyClass'] == 'PCB feature':
        return 'PCB_FEATURE'
    if row['OnBoard'] == 'NO':
        return 'OFFBOARD'
    return 'SMT_AUTO' if row['AssemblyClass'].startswith('A ') else 'PCB_MANUAL'


def spare_policy(row):
    if row['DNP'] == 'YES' or row['AssemblyClass'] == 'PCB feature':
        return 'NO_PURCHASE'
    # Avoid ten-piece spares for the pricier precision cap and bulky electrolytic.
    if row['Reference'] in {'C44', 'C47'}:
        return 'ONE_SPARE_PER_RUN'
    if re.fullmatch(r'(?:R|C)\d+', row['Reference']):
        return 'PASSIVE_10_PERCENT_MIN_ROUND'
    if re.fullmatch(r'(?:J|RV|CT|SW)\d+', row['Reference']):
        return 'NO_SPARE_MECHANICAL'
    return 'ONE_SPARE_PER_RUN'


def buy_quantity(required, policy, supplier):
    if policy == 'NO_PURCHASE':
        return 0
    if policy == 'PASSIVE_10_PERCENT_MIN_ROUND':
        desired = math.ceil(required * 11 / 10)
        convenient = [10, 20, 25, 50, 100]
        desired = next((q for q in convenient if q >= desired), math.ceil(desired / 100) * 100)
    else:
        desired = required + (policy == 'ONE_SPARE_PER_RUN')
    # Missing MOQ is explicitly unknown, never silently a manufacturer reel.
    moq, multiple = supplier.get('moq') or 1, supplier.get('multiple') or 1
    return math.ceil(max(desired, moq) / multiple) * multiple


def build(source):
    groups = collections.defaultdict(list)
    for row in source:
        criticality, spec, requirements = signature(row)
        value = 'PCB TEST PADS' if row['AssemblyClass'] == 'PCB feature' else row['Value']
        identity = (row['Manufacturer'], row['MPN']) if criticality == 'EXACT' else ''
        key = (value, row['Package'], row['Footprint'], criticality, tuple(spec.items()), requirements,
               identity, row['DNP'], procurement_class(row))
        groups[key].append(row)
    grouped = sorted(groups.values(), key=lambda g: (
        g[0]['AssemblyClass'] == 'PCB feature', g[0]['DNP'] == 'YES', refkey(g[0]['Reference'])))
    result = []
    for index, group in enumerate(grouped, 1):
        first = group[0]
        refs = sorted((r['Reference'] for r in group), key=refkey)
        feature = first['AssemblyClass'] == 'PCB feature'
        dnp = first['DNP'] == 'YES'
        criticality, spec, requirements = signature(first)
        sourcing = RESEARCH['parts'].get(first['MPN'], {}) if not (feature or dnp) else {}
        policy = spare_policy(first)
        fitted_qty = len(refs) if not (feature or dnp) else 0
        notes = []
        if criticality == 'EXACT':
            notes.append('Exact design-critical part; other devices require explicit review. Packaging-only variants do not authorize package/pin changes.')
        elif criticality == 'GENERIC':
            notes.append('Manufacturer/MPN is a preferred example, not a sole-source requirement; satisfy all electrical and footprint requirements.')
            if re.fullmatch(r'R\d+', first['Reference']):
                notes.append('Commodity alternatives: Panasonic ERJ-6ENF, Vishay CRCW0805 or KOA RK73H (1206 families for R63); SAME value, tolerance, power and TCR. Obtain local cut-tape SKU.')
            elif first['Reference'] != 'C47':
                notes.append('Commodity alternatives: Murata GRM, TDK C2012 or Samsung CL21; SAME capacitance, dielectric, tolerance, minimum voltage and footprint; check DC bias/body height.')
            else:
                notes.append('Alternative Nichicon/Panasonic/Rubycon parts only after matching body height, pad pattern, capacitance, voltage and polarity; not every 6.3mm capacitor fits.')
        if first['MPN'] == 'C0805C274K5RACTU':
            notes.append('QSD C16-C19: all four same exact type/lot; keep 270nF. Historical alternative capacitances are not procurement substitutions.')
        if any(r['Reference'] in {'C40', 'C41', 'R43', 'R44', 'R45', 'R46', 'R47', 'R48', 'R49', 'R50'} for r in group):
            notes.append('Buy corresponding I/Q/phasing parts from one type/lot; do not mix brands within matched paths.')
        if first['Reference'] in {'C5', 'C7'}:
            notes.append('LDO: 4.7uF nominal remains frozen; output requires >=0.47uF effective per TI stability footnote. Conservative procurement check: >=1uF after bias/tolerance, compatible ESR.')
        if sourcing.get('notes'):
            notes.append(sourcing['notes'])
        if sourcing.get('moq_status') == 'ASSUMED_CONFIRM_CART' and 'MOQ1' not in ' '.join(notes):
            notes.append('MOQ1/multiple1 planning assumption; confirm live supplier cart and packaging.')
        if dnp:
            notes.append('DNP: do not purchase or populate for frozen Rev A. All purchase quantities zero.')
        if feature:
            notes.append('PCB copper features, not discrete purchased parts. Qty_per_PCB counts references; purchase quantities are zero. Net labels: ' + '; '.join(r['Reference']+'='+r['Value'] for r in group))
        else:
            # Retain construction/pin requirements while suppressing old value-change suggestions.
            source_notes = sorted(set(r['SubstitutionNotes'] for r in group))
            notes.extend(s.replace('220/330/470 nF substitutions permitted together', '270nF fixed for this procurement view') for s in source_notes)
        orderable = sourcing.get('orderable_mpn', first['MPN']) if not feature else ''
        device = sourcing.get('device_mpn', orderable)
        product_url = sourcing.get('url', '')
        if sourcing.get('status') == 'CATALOGUE_CROSS_REFERENCE':
            product_url = 'https://www.digikey.com/en/products?keywords=' + sourcing['sku']
        row = dict.fromkeys(COLUMNS, '')
        row.update(
            Item=f'P{index:03d}', References=','.join(refs), Qty_per_PCB=len(refs),
            Qty_1_PCB=fitted_qty, Qty_5_PCB=5*fitted_qty,
            Recommended_buy_qty_1=buy_quantity(fitted_qty, policy, sourcing),
            Recommended_buy_qty_5=buy_quantity(5*fitted_qty, policy, sourcing),
            Value='PCB TEST PADS' if feature else first['Value'], Description=requirements,
            Package=first['Package'], Criticality=criticality,
            Manufacturer=first['Manufacturer'] if not feature else 'PCB fabrication',
            Device_MPN=device, Preferred_supplier=sourcing.get('supplier', ''),
            Preferred_supplier_SKU=sourcing.get('sku', ''),
            Supplier_packaging=sourcing.get('packaging', 'Not purchased' if feature or dnp else ''),
            MOQ=sourcing.get('moq') if sourcing.get('moq') is not None else '',
            Alternative_supplier=sourcing.get('alternative_supplier', ''),
            Alternative_SKU=sourcing.get('alternative_sku', ''),
            Procurement_class=procurement_class(first), DNP=first['DNP'],
            Notes=' | '.join(notes), Footprint=first['Footprint'],
            Source_MPN=';'.join(sorted(set(r['MPN'] for r in group))),
            Preferred_orderable_MPN=orderable, Tolerance=spec['tolerance'],
            Dielectric=spec['dielectric'], Voltage_rating=spec['voltage'],
            Temperature_coefficient=spec['tcr'], Electrical_requirements=requirements,
            Order_multiple=sourcing.get('multiple') if sourcing.get('multiple') is not None else '',
            MOQ_status=sourcing.get('moq_status', 'NOT_APPLICABLE'),
            Sourcing_status=sourcing.get('status', 'NOT_PURCHASED'),
            Preferred_product_URL=product_url,
            Alternative_MPN=sourcing.get('alternative_mpn', ''),
            Alternative_product_URL=sourcing.get('alternative_url', ''),
            Supplier_evidence_URL=sourcing.get('url', ''),
            Manufacturer_URL=sourcing.get('manufacturer_url', first['Datasheet']),
            Date_checked=RESEARCH['date_checked'] if sourcing else '', Spare_policy=policy,
        )
        result.append(row)
    return result


def as_csv(rows, columns):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, columns, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def frozen_audit():
    entries = subprocess.check_output(['git', 'ls-tree', '-rz', '--full-tree', BASE], cwd=ROOT).split(b'\0')
    hashes = []
    for entry in entries:
        if not entry:
            continue
        header, path_bytes = entry.split(b'\t', 1)
        _, kind, expected = header.decode().split()
        require(kind == 'blob', 'Unexpected frozen tree item')
        path = path_bytes.decode()
        content = (ROOT / path).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest()
        require(blob == expected, 'Frozen tracked input modified: ' + path)
        hashes.append(dict(path=path, sha256=hashlib.sha256(content).hexdigest(), git_blob=blob))
    release_bom = subprocess.check_output(['git', 'show', RELEASE + ':hardware/BOM_REVA.csv'], cwd=ROOT)
    require(SOURCE.read_bytes() == release_bom, 'Engineering BOM differs from frozen electrical release')
    return hashes


def native_audit(source):
    # Reuse only the existing read-only parser; no KiCad regeneration or saves.
    loader = importlib.util.spec_from_file_location('frozen_kicad_reader', ROOT/'scripts/verify-m1.py')
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    sexpr, children, field = module.sexpr, module.children, module.field
    index = {r['Reference']:r for r in source}
    xml = ET.parse(ROOT/'docs/validation/m7c/netlist.xml')
    comps = {c.get('ref'):c for c in xml.findall('./components/comp')}
    require(set(comps) == set(index), 'Frozen XML/BOM coverage mismatch')
    for ref, row in index.items():
        comp = comps[ref]
        fields = {f.get('name'):f.text or '' for f in comp.findall('./fields/field')}
        require(comp.findtext('value') == row['Value'], 'XML value mismatch: ' + ref)
        require(fields.get('MPN') == row['MPN'], 'XML MPN mismatch: ' + ref)
        require((comp.findtext('footprint') or '') == row['Footprint'], 'XML footprint mismatch: ' + ref)
        require((comp.find('./property[@name="dnp"]') is not None) == (row['DNP']=='YES'), 'XML DNP mismatch: ' + ref)
    seen = set()
    for path in sorted((ROOT/'hardware/kicad').glob('*.kicad_sch')):
        for symbol in children(sexpr(path), 'symbol'):
            ref = field(symbol, 'Reference')
            if ref.startswith('#'):
                continue
            require(ref in index, 'Native schematic reference missing from BOM: ' + ref)
            row = index[ref]
            for name, key in [('Value','Value'), ('MPN','MPN'), ('Footprint','Footprint')]:
                require(field(symbol,name) == row[key], 'Native schematic field mismatch: ' + ref + ':' + name)
            require((children(symbol,'dnp')[0][1]=='yes') == (row['DNP']=='YES'), 'Native DNP mismatch: ' + ref)
            seen.add(ref)
    require(seen == set(index), 'Native schematic/BOM reference coverage mismatch')
    board = sexpr(ROOT/'hardware/kicad/ardf80-ng.kicad_pcb')
    on_board = set()
    for footprint in children(board, 'footprint'):
        ref = field(footprint,'Reference')
        if ref.startswith('H') and ref[1:].isdigit():
            continue  # isolated mounting holes, included in frozen mechanical BOM
        require(ref in index, 'Unknown PCB reference: ' + ref)
        row = index[ref]
        require(row['OnBoard']=='YES', 'Board-excluded component present: ' + ref)
        require(footprint[1] == row['Footprint'], 'Native PCB footprint mismatch: ' + ref)
        require(field(footprint,'Value') == row['Value'], 'Native PCB value mismatch: ' + ref)
        attrs = children(footprint,'attr')
        require(any('dnp' in attr for attr in attrs) == (row['DNP']=='YES'), 'Native PCB DNP mismatch: ' + ref)
        on_board.add(ref)
    require(on_board == {ref for ref,row in index.items() if row['OnBoard']=='YES'}, 'Native PCB coverage mismatch')
    return dict(native_schematic_references=len(seen), native_PCB_BOM_references=len(on_board),
                frozen_XML_references=len(comps), values_MPNs_footprints_DNP='PASS')


def validate(rows, source):
    source_index = {r['Reference']:r for r in source}
    require(len(source_index)==len(source), 'Duplicate source reference')
    require(len({r['Item'] for r in rows})==len(rows), 'Duplicate item identifier')
    seen = collections.Counter()
    coverage = []
    unresolved = []
    for row in rows:
        refs = row['References'].split(',')
        require(int(row['Qty_per_PCB']) == len(refs), 'Reference/quantity mismatch: '+row['Item'])
        first = source_index[refs[0]]
        purchasable = first['Fitted']=='YES' and first['DNP']=='NO'
        expected_qty = len(refs) if purchasable else 0
        require(int(row['Qty_1_PCB'])==expected_qty and int(row['Qty_5_PCB'])==5*expected_qty, 'Fitted/DNP quantities wrong')
        for ref in refs:
            require(ref in source_index, 'Unknown derived reference: '+ref)
            source_row = source_index[ref]
            criticality, spec, requirements = signature(source_row)
            require(row['Criticality']==criticality and row['Electrical_requirements']==requirements, 'Requirements incorrectly generalized: '+ref)
            require(all(row[column]==spec[key] for column,key in [
                ('Tolerance','tolerance'), ('Dielectric','dielectric'),
                ('Voltage_rating','voltage'), ('Temperature_coefficient','tcr')
            ]), 'Electrical purchasing specification changed: '+ref)
            require(row['Footprint']==source_row['Footprint'] and row['DNP']==source_row['DNP'], 'Frozen compatibility mismatch: '+ref)
            require(source_row['MPN'] in row['Source_MPN'].split(';'), 'Source identity lost: '+ref)
            if criticality == 'EXACT':
                require(row['Manufacturer']==source_row['Manufacturer'], 'Critical manufacturer changed: '+ref)
            require(row['Procurement_class']==procurement_class(source_row), 'Assembly/offboard intent mismatch: '+ref)
            if source_row['AssemblyClass']!='PCB feature':
                require(row['Value']==source_row['Value'], 'Electrical value changed: '+ref)
            seen[ref] += 1
            coverage.append(dict(Reference=ref, Item=row['Item'], Fitted=source_row['Fitted'], DNP=source_row['DNP'],
                                 PurchaseQuantity=source_row['PurchaseQuantity'], Source_MPN=source_row['MPN'], Footprint=source_row['Footprint']))
        for run in (1,5):
            quantity = int(row[f'Recommended_buy_qty_{run}'])
            require(quantity >= int(row[f'Qty_{run}_PCB']), 'Insufficient buy quantity')
            require(quantity == buy_quantity(expected_qty*run, row['Spare_policy'], RESEARCH['parts'].get(first['MPN'], {}) if purchasable else {}), 'Spare policy mismatch')
            if not purchasable:
                require(quantity==0, 'DNP/PCB feature accidentally ordered')
            if quantity and row['MOQ']:
                require(quantity>=int(row['MOQ']) and quantity%int(row['Order_multiple'])==0, 'Supplier minimum/multiple violated')
        if purchasable:
            require('full reel' not in row['Supplier_packaging'].lower().replace('not full reel',''), 'Full reel recommended')
            require('Tape & Reel' not in row['Supplier_packaging'], 'Reel recommended')
            require(max(int(row['Recommended_buy_qty_1']), int(row['Recommended_buy_qty_5']))<=200, 'Implausible prototype order/reel-size confusion')
            if not row['Preferred_supplier_SKU']:
                unresolved.append(dict(references=refs, source_mpn=first['MPN'], issue=row['Sourcing_status']))
            elif row['Preferred_supplier']=='Mouser':
                require(re.fullmatch(r'\d{2,4}-[A-Z0-9][A-Z0-9.-]*', row['Preferred_supplier_SKU']) is not None,
                        'Invalid distributor SKU: '+row['Preferred_supplier_SKU'])
            elif row['Preferred_supplier']=='DigiKey':
                require(row['Preferred_supplier_SKU'].endswith('-ND') and not row['Preferred_supplier_SKU'].endswith(('TR-ND','-2-ND')), 'Reel SKU recommended')
            elif row['Preferred_supplier']=='LCSC':
                require(re.fullmatch(r'C\d+', row['Preferred_supplier_SKU']) is not None, 'Invalid LCSC SKU')
            if row['Criticality']=='EXACT':
                allowed = {'SN74CBTLV3253D': 'SN74CBTLV3253DR'}
                require(row['Preferred_orderable_MPN'] == allowed.get(first['MPN'],first['MPN']), 'Unreviewed critical substitution')
        require(not row['Already_on_hand'], 'Stock ownership incorrectly assumed')
        require(all(not row[k] for k in ['Unit_price_1','Extended_price_1','Unit_price_5','Extended_price_5','Currency','Price_date_checked']), 'Unverified price inserted')
    require(set(seen)==set(source_index) and all(n==1 for n in seen.values()), 'Missing or duplicated references')
    for refs in [{'C16','C17','C18','C19'}, {'R35','R36','R38','R39'}, {'R37','R40'}, {'R51','R52'}]:
        matching = [r for r in rows if refs & set(r['References'].split(','))]
        require(len(matching)==1 and matching[0]['Criticality']=='EXACT', 'Matched critical group split/generalized')
    purchasing = [r for r in rows if int(r['Qty_1_PCB'])]
    require(len({(r['Value'],r['Footprint'],r['Electrical_requirements'],r['Criticality'],r['Preferred_orderable_MPN']) for r in purchasing})==len(purchasing), 'Duplicate identical purchasing lines')
    counts = dict(total_CSV_lines=len(rows), fitted_purchasing_lines=len(purchasing),
                  generic_fitted_lines=sum(r['Criticality']=='GENERIC' for r in purchasing),
                  exact_fitted_lines=sum(r['Criticality']=='EXACT' for r in purchasing),
                  fitted_purchased_references=sum(int(r['Qty_1_PCB']) for r in rows),
                  DNP_lines=sum(r['DNP']=='YES' for r in rows), DNP_references=sum(int(r['Qty_per_PCB']) for r in rows if r['DNP']=='YES'),
                  offboard_fitted_lines=sum(r['Procurement_class']=='OFFBOARD' for r in rows),
                  PCB_feature_lines=sum(r['Procurement_class']=='PCB_FEATURE' for r in rows),
                  PCB_feature_references=sum(int(r['Qty_per_PCB']) for r in rows if r['Procurement_class']=='PCB_FEATURE'),
                  total_source_references=len(seen), source_purchase_quantity=sum(int(r['PurchaseQuantity']) for r in source))
    require(counts['fitted_purchased_references']==counts['source_purchase_quantity']==156, 'Frozen fitted count mismatch')
    return counts, coverage, unresolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Generate only derived procurement outputs')
    args = parser.parse_args()
    source = list(csv.DictReader(SOURCE.open(newline='')))
    require(all(r['Quantity']=='1' for r in source), 'Source quantity is no longer one component per reference')
    hashes = frozen_audit()
    native = native_audit(source)
    expected = build(source)
    csv_text = as_csv(expected,COLUMNS)
    if not args.write:
        require(OUTPUT.read_text()==csv_text, 'Derived CSV stale or changed; re-run --write')
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    counts, coverage, unresolved = validate(rows,source)
    report = dict(validation='PASS', scope='Derived purchasing view only; no design change',
                  electrical_release_commit=RELEASE, frozen_input_commit=BASE,
                  supplier_research_date=RESEARCH['date_checked'], counts=counts,
                  source_BOM_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  procurement_BOM_sha256=hashlib.sha256(csv_text.encode()).hexdigest(),
                  native_audit=native, every_source_reference_once=True,
                  fitted_and_DNP_decisions_preserved=True, critical_and_mechanical_identity_preserved=True,
                  reel_packaging_never_used_as_quantity=True, no_full_reel_orders=True,
                  frozen_input_files_verified=len(hashes), all_frozen_inputs_unchanged=True,
                  reference_files_verified=sum(x['path'].startswith('reference/') for x in hashes),
                  reference_unchanged=True, pricing_verified=False,
                  supplier_catalogue_is_not_live_stock_guarantee=True,
                  MOQ_cart_confirmation_lines=[r['Item'] for r in rows if r['MOQ_status']=='ASSUMED_CONFIRM_CART'],
                  unresolved_small_quantity_sources=unresolved,
                  packaging_only_variant={'U4':'SN74CBTLV3253DR cut tape, same TI D SOIC-16 device'},
                  generic_example_changes={'C5,C7':'Murata GRM21BR71C475KE51L cut tape; source KA73L retained; effective capacitance/body check required'},
                  design_source_BOM_modified=False, supplier_order_placed=False)
    outputs = {
        OUTPUT: csv_text,
        VALID/'validation.json': json.dumps(report,indent=2)+'\n',
        VALID/'reference-coverage.csv': as_csv(sorted(coverage,key=lambda r:refkey(r['Reference'])),list(coverage[0])),
        VALID/'frozen-inputs.json': json.dumps(dict(base_commit=BASE,files=hashes),indent=2)+'\n',
        VALID/'reference.sha256': ''.join(f"{r['sha256']}  {r['path']}\n" for r in hashes if r['path'].startswith('reference/')),
    }
    for path, content in outputs.items():
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content)
        else:
            require(path.read_text()==content, 'Stale validation artifact: '+str(path.relative_to(ROOT)))
    print(json.dumps(dict(validation='PASS',counts=counts,unresolved_small_quantity_sources=unresolved),indent=2))


if __name__ == '__main__':
    main()
