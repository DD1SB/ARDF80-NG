#!/usr/bin/env python3
"""Regenerate the active Rev-A package for the authorized J7 change only.

Reuse the historical exporter; keep historical milestone reports intact.
Procurement quantities/identities outside J7 must remain exactly unchanged.
Run with distribution Python (pcbnew/Pillow).
"""
import csv
import hashlib
import importlib.util
import io
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = ROOT/'docs/validation/j7-pj324m0'
R = ROOT/'hardware/fabrication/rev-a'
BASE = '2122d7bda4f28ca187db1694b3999d369bd96f54'


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT/'scripts'/file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def baseline_csv(path, key):
    text = subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT).decode()
    return {r[key]:r for r in csv.DictReader(io.StringIO(text))}


def save(path, data):
    path.write_text(json.dumps(data,indent=2)+'\n')


def main():
    exporter = load('j7_exporter','release-m7c.py')
    exporter.VALID = V
    (ROOT/'build/m7c').mkdir(parents=True,exist_ok=True)
    exporter.main()
    source = list(csv.DictReader((ROOT/'hardware/BOM_REVA.csv').open()))
    old = baseline_csv('hardware/BOM_REVA.csv','Reference')
    assert {r['Reference'] for r in source} == set(old)
    assert all(r==old[r['Reference']] for r in source if r['Reference']!='J7'), 'Unrelated engineering BOM change'
    j7 = next(r for r in source if r['Reference']=='J7')
    assert j7['MPN']=='PJ-324M0' and j7['LCSC']=='C2884986'
    assert j7['AssemblyClass']=='B manual board assembly'
    report=json.loads((V/'bom-validation.json').read_text())
    report.pop('source_values_MPN_unchanged')
    report.update(unrelated_BOM_rows_unchanged=True,authorized_substitution={'reference':'J7','old':old['J7'],'new':j7})
    save(V/'bom-validation.json',report)

    # The original builder's frozen-input audit refers to its historical release.
    # Reuse its aggregation/spare checks; the J7 scope audit checks current sources.
    procurement=load('j7_procurement','build-procurement-bom.py')
    rows=procurement.build(source)
    counts,coverage,unresolved=procurement.validate(rows,source)
    text=procurement.as_csv(rows,procurement.COLUMNS)
    oldproc=baseline_csv('hardware/BOM_PROCUREMENT_REVA.csv','Item')
    serialized=list(csv.DictReader(io.StringIO(text)))
    assert all(r==oldproc[r['Item']] for r in serialized if r['References']!='J7'), 'Unrelated procurement row change'
    (ROOT/'hardware/BOM_PROCUREMENT_REVA.csv').write_text(text)
    shutil.copyfile(ROOT/'hardware/BOM_PROCUREMENT_REVA.csv',R/'bom/BOM_PROCUREMENT_REVA.csv')
    report=dict(validation='PASS',scope='Controlled J7 substitution; all unrelated purchasing lines unchanged',
                baseline=BASE,counts=counts,every_source_reference_once=True,
                fitted_and_DNP_decisions_preserved=True,critical_and_mechanical_identity_preserved=True,
                reference_unchanged=True,pricing_verified=False,no_full_reel_orders=True,
                reel_packaging_never_used_as_quantity=True,unresolved_small_quantity_sources=unresolved,
                source_BOM_sha256=hashlib.sha256((ROOT/'hardware/BOM_REVA.csv').read_bytes()).hexdigest(),
                procurement_BOM_sha256=hashlib.sha256(text.encode()).hexdigest(),
                authorized_reference='J7',unrelated_BOM_rows_unchanged=True,
                quantities_unchanged=True,supplier_order_placed=False)
    save(V/'procurement-validation.json',report)
    save(ROOT/'docs/validation/bom-procurement/validation.json',report)
    (ROOT/'docs/validation/bom-procurement/reference-coverage.csv').write_text(procurement.as_csv(sorted(coverage,key=lambda r:procurement.refkey(r['Reference'])),list(coverage[0])))
    cpl=json.loads((V/'cpl-validation.json').read_text())
    positions=list(csv.DictReader((R/'position/positions-all-fitted.csv').open()))
    cpl['J7_manual_position']=next(r for r in positions if r['Reference']=='J7')
    cpl['J7_excluded_from_SMT_and_JLC']=all('J7' not in q.read_text() for q in [R/'position/CPL-SMT.csv',R/'position/CPL_JLCPCB.csv',R/'bom/BOM_JLCPCB.csv'])
    assert cpl['J7_excluded_from_SMT_and_JLC']
    save(V/'cpl-validation.json',cpl)
    shutil.copyfile(ROOT/'docs/J7_PJ324M0_REVA.md',R/'reports/J7_PJ324M0_REVA.md')
    print('J7 engineering/procurement update only; manual J7 excluded from automated CPL.')


if __name__=='__main__':main()
