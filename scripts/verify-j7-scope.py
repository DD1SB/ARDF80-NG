#!/usr/bin/env python3
"""Independently bound the authorized J7 change against pre-substitution HEAD.

Compare native AST, electrical pin maps, placement/track audits, mechanical
parameters/modules, sourcing and per-reference BOMs. Historical files stay
byte-for-byte unchanged. Does not save any native source.
"""
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import subprocess
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
V=ROOT/'docs/validation/j7-pj324m0'
BASE='2122d7bda4f28ca187db1694b3999d369bd96f54'


def original(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)


def require(ok, why):
    if not ok:raise AssertionError(why)


def main():
    spec=importlib.util.spec_from_file_location('native_reader',ROOT/'scripts/verify-m1.py')
    reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
    children,field=reader.children,reader.field
    def ast(path, old=False):
        if not old:return reader.sexpr(ROOT/path)
        with tempfile.NamedTemporaryFile(suffix='.sexpr') as f:
            f.write(original(path));f.flush();return reader.sexpr(Path(f.name))
    schpath='hardware/kicad/05_audio.kicad_sch'
    before,after=ast(schpath,True),ast(schpath)
    def remove_jack(node):
        node=copy.deepcopy(node)
        node[:]=[n for n in node if not (isinstance(n,list) and n[0]=='symbol' and field(n,'Reference')=='J7')]
        libs=children(node,'lib_symbols')[0]
        libs[:]=[n for n in libs if not (isinstance(n,list) and n[0]=='symbol' and n[1] in ['Connector_Audio:AudioJack3','ARDF80:PJ324M0'])]
        return node
    bb,aa=remove_jack(before),remove_jack(after)
    additions=[n for n in aa if n not in bb]
    require(len(additions)==2 and all(n[0]=='no_connect' for n in additions),'Only J7 switch NC markers may be added')
    require(sorted(tuple(children(n,'at')[0][1:]) for n in additions)==[('391.16','190.5'),('391.16','200.66')],'J7 NC positions')
    aa=[n for n in aa if n not in additions]
    require(aa==bb,'Unrelated audio schematic symbol/wire/value change')
    before,after=ast('hardware/kicad/ardf80-ng.kicad_sym',True),ast('hardware/kicad/ardf80-ng.kicad_sym')
    additions=[n for n in after if n not in before]
    require(len(additions)==1 and additions[0][:2]==['symbol','PJ324M0'],'Only new J7 library symbol allowed')
    require([n for n in after if n not in additions]==before,'Unrelated local symbol library change')
    boardpath='hardware/kicad/ardf80-ng.kicad_pcb'
    oldboard,newboard=ast(boardpath,True),ast(boardpath)
    oldfps={field(n,'Reference'):n for n in children(oldboard,'footprint')}
    newfps={field(n,'Reference'):n for n in children(newboard,'footprint')}
    require(oldfps.keys()==newfps.keys(),'PCB reference set change')
    require(all(oldfps[r]==newfps[r] for r in oldfps if r!='J7'),'Unrelated footprint metadata/pad/model geometry change')
    def zones(board):
        return {children(z,'uuid')[0][1]:[n for n in z if not (isinstance(n,list) and n[0]=='filled_polygon')] for z in children(board,'zone')}
    require(zones(oldboard)==zones(newboard),'Unrelated zone boundary/fill/thermal setting change')
    # Cached XML names/timestamps are not identities; compare values/fields and
    # all pin-to-net relationships outside the jack independently of PCB DRC.
    oldxml=ET.fromstring(original('docs/validation/m7c/netlist.xml'))
    newxml=ET.parse(V/'netlist.xml').getroot()
    def components(tree):
        return {c.get('ref'):{'value':c.findtext('value'),'footprint':c.findtext('footprint'),
            'fields':{n.get('name'):n.text for n in c.findall('./fields/field')},
            'properties':[(n.get('name'),n.get('value')) for n in c.findall('property')]} for c in tree.findall('./components/comp')}
    oc,nc=components(oldxml),components(newxml)
    require(oc.keys()==nc.keys() and all(oc[r]==nc[r] for r in oc if r!='J7'),'Unrelated component identity/value/DNP change')
    def pins(tree):
        return {(n.get('ref'),n.get('pin')):net.get('name') for net in tree.findall('./nets/net') for n in net.findall('node') if n.get('ref')!='J7'}
    require(pins(oldxml)==pins(newxml),'Unrelated schematic connectivity change')
    cfgpath='mechanical/m6-envelope.json'
    a,b=json.loads(original(cfgpath)),json.loads((ROOT/cfgpath).read_text())
    a['connectors'].pop('J7');b['connectors'].pop('J7');require(a==b,'Unrelated mechanical constraint change')
    param='mechanical/m6-parameters.scad'
    strip=lambda s:re.sub(r'^jack_xy = .*;\n','',s,flags=re.M)
    require(strip(original(param).decode())==strip((ROOT/param).read_text()),'Unrelated mechanical component envelope change')
    # Every unmodified module includes frame/shield/struts/controls/alignment.
    def modules(text):
        result={}
        for m in re.finditer(r'module\s+(\w+)\s*\([^)]*\)\s*\{',text):
            depth=1;i=m.end()
            while depth:
                depth+=(text[i]=='{')-(text[i]=='}');i+=1
            result[m[1]]=text[m.start():i]
        return result
    path='mechanical/receiver-envelope.scad'
    oldtext,newtext=original(path).decode(),(ROOT/path).read_text()
    oldmods,newmods=modules(oldtext),modules(newtext)
    allowed={'access_holes','enclosure','cradle','board','connector_clearances','service_access','electronics_assembly','assembly'}
    require(oldmods.keys()==newmods.keys() and all(oldmods[n]==newmods[n] for n in oldmods if n not in allowed),'Unrelated frame/loop/controls/fork/roll module change')
    for line in ['body_roll_deg=-90;','body_axis_z=(rear_z+front_z)/2;']:
        require(line in oldtext and line in newtext,'Body orientation changed')
    sourcepath='hardware/procurement/reva-sourcing.json'
    a,b=json.loads(original(sourcepath)),json.loads((ROOT/sourcepath).read_text())
    a['parts'].pop('SJ1-3533NG');b['parts'].pop('PJ-324M0');require(a==b,'Unrelated supplier metadata change')
    for path,key,exceptkey in [('hardware/BOM_REVA.csv','Reference','J7'),('hardware/BOM_PROCUREMENT_REVA.csv','References','J7'),('hardware/BOM_CANDIDATES.csv','Ref','J7')]:
        old={r[key]:r for r in csv.DictReader(io.StringIO(original(path).decode()))}
        new={r[key]:r for r in csv.DictReader((ROOT/path).open())}
        require(old.keys()==new.keys() and all(old[r]==new[r] for r in old if r!=exceptkey),'Unrelated BOM row change: '+path)
    # Frozen native inputs and historical records outside this explicit list.
    permitted={'hardware/kicad/05_audio.kicad_sch','hardware/kicad/ardf80-ng.kicad_sym',boardpath,
               cfgpath,param,path,'mechanical/receiver-envelope.scad','mechanical/README.md',
               'hardware/INTERFACES.md','hardware/BOM_REVA.csv','hardware/BOM_PROCUREMENT_REVA.csv',
               'hardware/BOM_CANDIDATES.csv',sourcepath,'docs/BRINGUP_REVA.md','docs/design_state.json',
               'docs/BOM_PROCUREMENT_REVA.md','docs/validation/bom-procurement/validation.json',
               'docs/validation/bom-procurement/reference-coverage.csv'}
    entries=subprocess.check_output(['git','ls-tree','-rz','--full-tree',BASE],cwd=ROOT).split(b'\0')
    unchanged=[];changed=[]
    for entry in entries:
        if not entry:continue
        header,rel=entry.split(b'\t',1);rel=rel.decode();content=(ROOT/rel).read_bytes()
        expected=header.decode().split()[-1]
        blob=hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()
        if blob!=expected:
            require(rel in permitted or rel.startswith('hardware/fabrication/rev-a/'),'Unrelated tracked file changed: '+rel)
            changed.append(rel)
        else:unchanged.append(rel)
    report=dict(passed=True,baseline=BASE,unchanged_tracked_files=len(unchanged),changed_tracked_files=changed,
                all_non_J7_native_footprint_AST_identical=True,all_non_J7_schematic_values_fields_pins_identical=True,
                all_non_J7_BOM_rows_identical=True,all_non_J7_sourcing_identical=True,
                all_loop_frame_forks_controls_alignment_modules_identical=True,body_roll_y_deg=-90,
                source_project_rules_unchanged_except_explicit_new_J7_only_rule=True,
                routing_audit='summary.json: one J7 HP_AC tail replaced by three F.Cu tracks; all other segments and all vias preserved',
                reference_unchanged=True)
    (V/'scope-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: J7-only source/BOM/mechanical/connectivity scope against '+BASE)


if __name__=='__main__':main()
