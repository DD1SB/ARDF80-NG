#!/usr/bin/env python3
"""Audit the controlled Rev-A PJ-324M0 substitution and preserved copper.

Requires distribution Python with pcbnew and kicad-cli. Outputs are review
artifacts only. Native schematic/board and immutable reference files are read
only. --board permits auditing the routing preview before installing it.
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import pcbnew as p

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'hardware/kicad'
BASELINE = '2122d7bda4f28ca187db1694b3999d369bd96f54'
PATCHED_TRACK = '61c5c505-a206-5fb6-8e43-2c5833072c34'


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run(*command):
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    require(result.returncode == 0, f'{command}\n{result.stdout}\n{result.stderr}')
    return result.stdout


def original(path):
    return subprocess.check_output(['git', 'show', BASELINE + ':' + str(path.relative_to(ROOT))], cwd=ROOT)


def uid(item):
    return item.m_Uuid.AsString()


def pin_name(q):
    return q.GetParentFootprint().GetReference() + '.' + q.GetNumber()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--board', type=Path, default=PROJECT/'ardf80-ng.kicad_pcb')
    ap.add_argument('--output', type=Path, default=ROOT/'docs/validation/j7-pj324m0')
    args = ap.parse_args()
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT/'reference'), 'Immutable output path')
    out.mkdir(parents=True, exist_ok=True)
    board_file = args.board.resolve()
    protected = list(PROJECT.glob('*.kicad_sch')) + list(PROJECT.glob('*.kicad_sym')) + list(PROJECT.glob('*.kicad_pro'))
    protected += list((PROJECT/'ardf80-ng.pretty').glob('*.kicad_mod'))
    protected += list((PROJECT/'ardf80-ng.3dshapes').glob('*.step')) + list(PROJECT.glob('*.kicad_dru'))
    protected += list((ROOT/'mechanical').glob('*'))
    protected = [f for f in protected if f.is_file()]
    before = {f: hashlib.sha256(f.read_bytes()).hexdigest() for f in protected + [board_file]}
    dependent = {'05_audio.kicad_sch','ardf80-ng.kicad_sym','m6-envelope.json','m6-parameters.scad','receiver-envelope.scad','j7-pj324m0.scad','README.md','Jack_3.5mm_XKB_PJ-324M0_Threaded.kicad_mod','Jack_XKB_PJ324M0_Envelope.step','ardf80-ng.kicad_dru'}
    for f in protected:
        if f.name not in dependent:
            require(f.read_bytes() == original(f), 'Unrelated frozen source changed: ' + str(f))
    refs = {}
    for line in (ROOT/'docs/validation/reference.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1); refs[name] = digest
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, 'Reference changed: ' + name)
    require({str(f.relative_to(ROOT)) for f in (ROOT/'reference').rglob('*') if f.is_file()} == set(refs), 'Reference paths changed')
    (out/'reference.sha256').write_text((ROOT/'docs/validation/reference.sha256').read_text())
    settings = json.loads((PROJECT/'ardf80-ng.kicad_pro').read_text())
    require(not settings['erc']['erc_exclusions'], 'ERC exclusions')
    require(not settings['board']['design_settings']['drc_exclusions'], 'DRC exclusions')
    for domain in [settings['erc'], settings['board']['design_settings']]:
        require(all(s != 'ignore' for s in domain['rule_severities'].values()), 'Disabled checks')
    sch = str(PROJECT/'ardf80-ng.kicad_sch')
    for fmt, name in [('json', 'erc.json'), ('report', 'erc.rpt')]:
        run('kicad-cli', 'sch', 'erc', sch, '--severity-all', '--format', fmt, '--output', str(out/name))
    erc = json.loads((out/'erc.json').read_text())
    require(not erc['ignored_checks'] and not [v for s in erc['sheets'] for v in s['violations']], 'ERC failed')
    # Parity requires the board with its matching root schematic name. Preview
    # pad/net parity is independently audited below until native installation.
    parity_args = ['--schematic-parity'] if board_file == PROJECT/'ardf80-ng.kicad_pcb' else []
    for fmt, name in [('json', 'drc.json'), ('report', 'drc.rpt')]:
        run('kicad-cli', 'pcb', 'drc', str(board_file), *parity_args, '--severity-all', '--format', fmt, '--output', str(out/name))
    drc = json.loads((out/'drc.json').read_text())
    require(not drc['violations'] and not drc.get('schematic_parity') and not drc['ignored_checks'], 'Physical/parity DRC failed')
    require(not drc['unconnected_items'], 'Global unfinished electrical connections')
    run('kicad-cli', 'sch', 'export', 'netlist', sch, '--format', 'kicadxml', '--output', str(out/'netlist.xml'))
    tree = ET.parse(out/'netlist.xml')
    pins = {(node.get('ref'), node.get('pin')): net.get('name').replace(' / ', ' {slash} ')
            for net in tree.findall('./nets/net') for node in net.findall('node')}
    comps = {c.get('ref'): c for c in tree.findall('./components/comp')}
    b = p.LoadBoard(str(board_file)); fps = {f.GetReference(): f for f in b.GetFootprints()}
    with tempfile.TemporaryDirectory(prefix='m7b-baseline-') as tmp:
        f = Path(tmp)/'baseline.kicad_pcb'; f.write_bytes(original(PROJECT/'ardf80-ng.kicad_pcb'))
        old = p.LoadBoard(str(f))
    oldfps = {f.GetReference(): f for f in old.GetFootprints()}
    require(set(fps) == set(oldfps), 'PCB component set changed')
    require(b.GetCopperLayerCount() == 2 and b.GetDesignSettings().GetBoardThickness() == old.GetDesignSettings().GetBoardThickness(), 'Layer/thickness change')
    # Drawings, outline, control/connector/aligner locks and existing mounting
    # rule areas remain intact. Only unlocked local placements can change.
    def drawings(board):
        def point(v): return (v.x,v.y)
        return sorted((d.GetClass(), d.GetLayer(), point(d.GetStart()) if hasattr(d,'GetStart') else point(d.GetPosition()),
                       point(d.GetEnd()) if hasattr(d,'GetEnd') else point(d.GetPosition()), d.GetText() if hasattr(d,'GetText') else '') for d in board.GetDrawings())
    current_drawings=drawings(b)
    for d in drawings(old):
        if d[-1].startswith('M6 CORRECTION /'):
            d=(*d[:-1],'Rev A PROTOTYPE / M6 GEOMETRY / FULLY ROUTED')
        require(d in current_drawings,'Frozen outline/floorplan drawing changed')
    def copper(t):
        return (t.GetClass(), t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y,
                t.GetEnd().x, t.GetEnd().y, t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth(),
                t.GetDrillValue() if isinstance(t,p.PCB_VIA) else None)
    old_copper = {uid(t): copper(t) for t in old.GetTracks()}
    new_copper = {uid(t): copper(t) for t in b.GetTracks()}
    require(all(new_copper.get(k)==v for k,v in old_copper.items() if k != PATCHED_TRACK), 'Unrelated frozen M7A/M7B copper changed')
    require(PATCHED_TRACK not in new_copper,'Old jack tail not removed')
    # Every footprint carrying a committed signal endpoint stays where it was.
    endpoints={(t.GetNetCode(),v.x,v.y) for t in old.GetTracks() for v in [t.GetStart(),t.GetEnd()]}
    for fp in old.GetFootprints():
        if fp.GetReference() != 'J7' and any((q.GetNetCode(),q.GetPosition().x,q.GetPosition().y) in endpoints for q in fp.Pads()):
            current=fps[fp.GetReference()]
            require(current.GetPosition()==fp.GetPosition() and current.GetOrientationDegrees()==fp.GetOrientationDegrees(),
                    'Frozen routed endpoint moved: '+fp.GetReference())
    def rule_geometry(z):
        outline=z.Outline()
        return (z.GetLayer(), tuple((outline.COutline(i).CPoint(j).x,outline.COutline(i).CPoint(j).y)
            for i in range(outline.OutlineCount()) for j in range(outline.COutline(i).PointCount())),
            z.GetDoNotAllowZoneFills(),z.GetDoNotAllowTracks(),z.GetDoNotAllowVias())
    old_rule_geometry={uid(z):rule_geometry(z) for z in old.Zones() if z.GetIsRuleArea()}
    new_rule_geometry={uid(z):rule_geometry(z) for z in b.Zones() if z.GetIsRuleArea()}
    require(all(new_rule_geometry.get(k)==v for k,v in old_rule_geometry.items()),'M7A ground or mounting keepout changed')
    old_rules = {uid(z) for z in old.Zones()}
    require(old_rules <= {uid(z) for z in b.Zones()}, 'Mounting keepout removed')
    # A refill must use the frozen .kicad_pro settings, not a detached temporary
    # board's defaults. Independently reject any copper change in the upper
    # critical receiver regions; all permitted fill adaptation is at J7.
    old_zones={uid(z):z for z in old.Zones()}
    zone_changes=[]
    for z in b.Zones():
        if z.GetIsRuleArea():continue
        baseline_zone=old_zones[uid(z)]
        require(rule_geometry(z)==rule_geometry(baseline_zone),'Ground-zone outline or permissions changed')
        delta=p.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()))
        delta.BooleanXor(baseline_zone.GetFilledPolysList(z.GetLayer()))
        record={'zone':z.GetZoneName(),'changed_polygons':delta.OutlineCount()}
        if delta.OutlineCount():
            box=delta.BBox()
            record['change_bbox_native_mm']=[p.ToMM(box.GetLeft()),p.ToMM(box.GetTop()),p.ToMM(box.GetRight()),p.ToMM(box.GetBottom())]
            require(p.ToMM(box.GetTop())>=247 and p.ToMM(box.GetRight())<131.5,'Unrelated ground-fill change outside lower J7 region')
        zone_changes.append(record)
    (out/'zone-difference.json').write_text(json.dumps({'passed':True,'upper_critical_copper_unchanged':True,'zones':zone_changes},indent=2)+'\n')
    moved = []
    for ref, fp in sorted(fps.items()):
        baseline = oldfps[ref]
        require((ref=='J7' or fp.GetFPID() == baseline.GetFPID()) and fp.GetLayer() == baseline.GetLayer(), 'Unrelated footprint/side change: '+ref)
        require(fp.IsLocked() == baseline.IsLocked(), 'Lock status changed: '+ref)
        changed = fp.GetPosition() != baseline.GetPosition() or fp.GetOrientationDegrees() != baseline.GetOrientationDegrees()
        require(ref=='J7' or not changed, 'Unrelated frozen placement moved: '+ref)
        if changed:
            moved.append({'reference': ref, 'old_xy_mm': [p.ToMM(baseline.GetPosition().x)-100,p.ToMM(baseline.GetPosition().y)-100],
                          'new_xy_mm': [p.ToMM(fp.GetPosition().x)-100,p.ToMM(fp.GetPosition().y)-100],
                          'old_rotation_deg': baseline.GetOrientationDegrees(), 'new_rotation_deg': fp.GetOrientationDegrees()})
        if ref not in comps:
            require(ref in ('H1','H2','H3','H4'), 'Unexpected non-schematic footprint')
            require(all(q.GetAttribute()==p.PAD_ATTRIB_NPTH and q.GetNetCode()==0 for q in fp.Pads()), 'Mounting hole bonded')
            continue
        require(str(fp.GetFPID().GetLibNickname())+':'+str(fp.GetFPID().GetLibItemName()) == comps[ref].findtext('footprint'), 'Footprint mismatch: '+ref)
        for q in fp.Pads():
            if q.GetNumber(): require(q.GetNetname() == pins.get((ref,q.GetNumber()), ''), 'PCB pad/net mismatch: '+pin_name(q))
    require('SW2' not in fps and 'J10' in fps, 'Off-board button changed')
    (out/'local-placement-changes.json').write_text(json.dumps(moved, indent=2)+'\n')
    critical_refs = {'J9','J10','RV1','RV2','RV4','CT1','CT2','U4','U5','U6','U7','U8','Q2','Q3','Q4','Q5','L1','D3','D4'}
    critical_refs |= {f'C{i}' for i in range(11,38)} | {f'R{i}' for i in range(12,41)}
    critical_refs |= {f'C{i}' for i in range(52,56)} | {f'R{i}' for i in range(57,66)}
    critical_refs |= {f'TP{i}' for i in range(5,15)} | {'TP17','TP18'}
    pads = [q for f in fps.values() for q in f.Pads() if q.GetNumber() and q.GetNetCode()]
    scope = [q for q in pads if q.GetParentFootprint().GetReference() in critical_refs or q.GetParentFootprint().GetReference()=='J4'
             or (q.GetParentFootprint().GetReference()=='RV3' and q.GetNumber() in ('1','2','3'))]
    shared = {'/BATT_PROT_N','/3V0_A','/3V0_CLK'}
    connection = b.GetConnectivity(); audit = []
    for net in sorted({q.GetNetname() for q in scope}):
        targets = [q for q in pads if q.GetNetname()==net]
        connected = {uid(a) for a in connection.GetConnectedItems(targets[0])} | {uid(targets[0])}
        missing = [pin_name(q) for q in targets if uid(q) not in connected]
        require(not missing, 'M7A unrouted: '+net+': '+','.join(missing))
        audit.append({'net': net, 'mode': 'all PCB pads on net',
                      'pads': sorted(pin_name(q) for q in targets), 'target_count': len(targets), 'unconnected': missing})
    groups = {
        'tuned_loop': {'J4','CT1','C11','R12'},
        'rf_attenuation_qsd': {'RV3','U4','R13','R14','R15','R16','R17','R18'} | {f'C{i}' for i in range(12,20)},
        'raw_iq_first_amplifiers': {'U7','U8'} | {f'R{i}' for i in range(35,41)} | {f'C{i}' for i in range(35,38)} | {f'TP{i}' for i in range(7,12)},
        'vfo': {'Q2','L1','D3','CT2','RV1','RV2','TP14'} | {f'C{i}' for i in range(20,27)} | {'C34','R33','R34'} | {f'R{i}' for i in range(19,26)},
        'clock_and_selects': {'U5','U6','TP5','TP6','TP13'} | {f'C{i}' for i in range(27,34)} | {f'R{i}' for i in range(26,33)},
        'e_input': {'J9','D4','R57','R58','Q3'},
        'vr_driver_injection': {'Q3','Q4','Q5','RV4','J10','TP17','TP18'} | {f'C{i}' for i in range(52,56)} | {f'R{i}' for i in range(59,66)},
    }
    group_audit = {name: {'critical_pads': sorted(pin_name(q) for q in scope if q.GetParentFootprint().GetReference() in members),
                          'unconnected': 0} for name,members in groups.items()}
    # No digital route may cross a high-impedance RF/tank region on either
    # layer. This remains an enforceable routing constraint for M7C.
    quiet_regions=[(3.55,4.7,9.5,31.7),(9.5,72.3,22.0,73.1),(20.6,68.7,26.4,75.3),(23,5.5,32,17.5)]
    digital=[t for t in b.GetTracks() if t.GetNetname() in ('/QSD_S0','/QSD_S1') or t.GetNetname().endswith(('/VFO_MASTER','/BUF_OUT','/JD0','/JD1','/JQ0','/JQ1','/JQ1_N'))]
    for t in digital:
        aa=t.GetStart();zz=t.GetEnd()
        x1,x2=sorted((p.ToMM(aa.x)-100,p.ToMM(zz.x)-100));y1,y2=sorted((p.ToMM(aa.y)-100,p.ToMM(zz.y)-100))
        require(not any(x1<xmax and x2>xmin and y1<ymax and y2>ymin for xmin,ymin,xmax,ymax in quiet_regions), 'Clock enters quiet region')
    # Exact immutable Johnson feedback, not ordinary binary counting.
    for a,z in [(('U5','5'),('R29','1')),(('U5','9'),('R30','1')),(('R29','2'),('U4','14')),(('R30','2'),('U4','2')),
                (('U5','8'),('R31','1')),(('R31','2'),('U5','2')),(('U5','5'),('R32','1')),(('R32','2'),('U5','12'))]:
        require(pins[a] == pins[z], 'Clock map changed: '+str((a,z)))
    state=(0,0); sequence=[]
    for _ in range(4):
        sequence.append(''.join(map(str,state)))
        s1,s0=state;state=(s0,1-s1)
    require(sequence==['00','01','11','10'] and state==(0,0), 'Johnson sequence failed')
    raw = '/01 Power/BATT_RAW_N'; ground = '/BATT_PROT_N'
    raw_pads = [q for q in pads if q.GetNetname()==raw]
    require({pin_name(q) for q in raw_pads} == {'Q1.1','U2.6','J2.2','C4.2'}, 'Raw-cell domain changed')
    copper_zones=[z for z in b.Zones() if not z.GetIsRuleArea()]
    require(len(copper_zones)==3 and all(z.GetNetname()==ground for z in copper_zones), 'Unexpected ground/supply pour')
    require(pins['J4','7']==ground, 'Loop shield domain')
    require(sum(q.GetNumber()=='7' for q in fps['J4'].Pads())==1 and pins['J4','8'].startswith('unconnected-'), 'Loop shield/spare interface changed')
    # Independent all-net traversal supplements native unconnected/parity DRC.
    all_net_audit=[]
    for net in sorted({q.GetNetname() for q in pads}):
        targets=[q for q in pads if q.GetNetname()==net]
        connected={uid(a) for a in connection.GetConnectedItems(targets[0])}|{uid(targets[0])}
        require(all(uid(q) in connected for q in targets),'Disconnected fitted net: '+net)
        all_net_audit.append({'net':net,'pads':sorted(pin_name(q) for q in targets),'unconnected':0})
    raw_items={uid(a) for a in connection.GetConnectedItems(raw_pads[0])}|{uid(raw_pads[0])}
    require(not raw_items & {uid(q) for q in pads if q.GetNetname()==ground},'Battery protection bypass')
    # Pin-by-pin review of frozen protection orientation and service interfaces.
    expected={
        ('Q1','1'):raw,('Q1','3'):ground,('Q1','2'):'/01 Power/PROT_D_COMMON',
        ('Q1','5'):'/01 Power/PROT_D_COMMON',('U2','6'):raw,('J2','2'):raw,
        ('Q1','4'):'/01 Power/PROT_OC',('U2','3'):'/01 Power/PROT_OC',
        ('Q1','6'):'/01 Power/PROT_OD',('U2','1'):'/01 Power/PROT_OD',
        ('J2','1'):'/01 Power/BATT_PROT_P',('U1','5'):'/01 Power/BATT_PROT_P',
        ('SW1','2'):'/01 Power/BATT_PROT_P',('SW1','1'):'/01 Power/BATT_SW',
        ('U3','1'):'/01 Power/BATT_SW',('U3','3'):'/01 Power/BATT_SW',
        ('TP4','1'):ground,('RT1','2'):ground,('U1','1'):'/01 Power/TEMP_SENSE',
        ('RT1','1'):'/01 Power/TEMP_SENSE',('R5','1'):'/01 Power/TEMP_SENSE',
        ('RV3','4'):'/05 Fixed phasing {slash} audio {slash} headphone/VREF_AUDIO',
        ('RV3','5'):'/05 Fixed phasing {slash} audio {slash} headphone/AF_LEVEL',
        ('RV3','6'):'/05 Fixed phasing {slash} audio {slash} headphone/AF_HP',
        ('J7','5'):'/05 Fixed phasing {slash} audio {slash} headphone/HP_AC',('J7','1'):ground,
        ('J10','1'):'/3V0_A',('J10','2'):'/02 Loop {slash} momentary V-R sense/VR_FEED',
        ('J10','3'):'/02 Loop {slash} momentary V-R sense/VR_WIND_HI',('J10','4'):'/02 Loop {slash} momentary V-R sense/VR_3V',
    }
    for key,name in expected.items():require(pins[key]==name,'Subsystem pin mapping: '+str(key)+' '+pins[key])
    require(all(q.GetNetname()==ground for q in fps['J1'].Pads() if q.GetNumber() in ('A1','A12','B1','B12','SH')),'USB ground/shell domain')
    require(all(q.GetNetCode()==0 for ref in ['H1','H2','H3','H4'] for q in fps[ref].Pads()),'Mounting hole bonding')
    (out/'all-net-connectivity.json').write_text(json.dumps(all_net_audit,indent=2)+'\n')
    tracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)]
    vias=[t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)]
    stats=collections.defaultdict(lambda:{'segments':0,'vias':0,'length_mm':0,'layers':set()})
    for t in tracks:
        d=stats[t.GetNetname()];d['segments']+=1;d['length_mm']+=p.ToMM(t.GetLength());d['layers'].add(b.GetLayerName(t.GetLayer()))
    for t in vias:stats[t.GetNetname()]['vias']+=1
    for d in stats.values():d['length_mm']=round(d['length_mm'],4);d['layers']=sorted(d['layers'])
    remaining=collections.Counter()
    net_remaining=[]
    for e in drc['unconnected_items']:
        description=e['items'][0]['description'];start=description.index('[');end=description.index(']',start)
        net=description[start+1:end];remaining[net]+=1
        net_remaining.append({'net':net, 'items':e['items']})
    # Any remaining island on an exclusively M7A signal is a failure even if
    # all intended pads happen to belong to the principal routed component.
    critical_names={q.GetNetname().replace(' {slash} ',' / ') for q in scope if q.GetNetname() not in shared}
    require(not critical_names & set(remaining), 'Critical ratsnest remains')
    (out/'remaining-unrouted.json').write_text(json.dumps({'global_unconnected_items':len(drc['unconnected_items']), 'counts_by_net':dict(sorted(remaining.items())), 'connections':net_remaining},indent=2)+'\n')
    with (out/'remaining-unrouted.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(['Net','Pending DRC connections'])
        writer.writerows(sorted(remaining.items()))
    (out/'connectivity.json').write_text(json.dumps({'critical_pad_count':len(scope), 'critical_net_count':len(audit),'critical_unconnected':0,
        'johnson_s1_s0':sequence,'raw_negative_pads':sorted(pin_name(q) for q in raw_pads), 'loop_shield':'J4.7 only external shield terminal; physical assembly must keep exactly one return',
        'functional_groups':group_audit,'nets':audit},indent=2)+'\n')
    (out/'routing-statistics.json').write_text(json.dumps(dict(sorted(stats.items())),indent=2)+'\n')
    summary={'baseline':BASELINE,'kicad_version':run('kicad-cli','version').strip(), 'erc_errors':0,'erc_warnings':0,
        'drc_physical_errors':0,'drc_physical_warnings':0,'drc_schematic_parity_errors':0,'native_cli_schematic_parity':bool(parity_args),
        'critical_unconnected':0,'critical_pad_count':len(scope),'critical_net_count':len(audit),'global_unconnected_items':len(drc['unconnected_items']),
        'track_segments_total':len(tracks),'J7_net_track_segment_delta':len(tracks)-len([t for t in old.GetTracks() if not isinstance(t,p.PCB_VIA)]),'vias_total':len(vias),'J7_via_delta':len(vias)-len([t for t in old.GetTracks() if isinstance(t,p.PCB_VIA)]),'ground_vias':sum(t.GetNetname()==ground for t in vias),
        'track_length_mm':round(sum(p.ToMM(t.GetLength()) for t in tracks),3), 'local_placement_changes':len(moved),
        'zones':[{'name':z.GetZoneName(),'layer':b.GetLayerName(z.GetLayer()),'net':z.GetNetname(),'filled_area_mm2':round(z.GetFilledArea()/1e12,3)} for z in copper_zones],
        'ground_keepouts':[z.GetZoneName() for z in b.Zones() if z.GetIsRuleArea() and not z.GetDoNotAllowTracks()],
        'm7a_m7b_routed_copper_unchanged_except_J7_HP_AC_tail':True,'J7_HP_AC_segments_removed':1,'J7_HP_AC_segments_added':3,'J7_vias_added':0,'schematic_feature_freeze':True,'J7_user_verified_pin_mapping':{'1':'RING and threaded bushing = protected GND','2':'SLEEVE floating NC','3':'SLEEVE NC switch unused','4':'TIP NC switch unused','5':'TIP = HP_AC'},'corrected_m6_mechanics_preserved_except_J7_local_clearances':True,'reference_unchanged':True,
        'routing_and_domains_pass':True,'hardware_validation_pending':True}
    # Fabrication package is audited separately after all native checks pass.
    old_track_ids={uid(t) for t in old.GetTracks()}
    additions=[t for t in b.GetTracks() if uid(t) not in old_track_ids]
    require(len(additions)==3 and all(not isinstance(t,p.PCB_VIA) and t.GetNetname()==pins['J7','5'] and t.GetLayer()==p.F_Cu for t in additions),'Unrelated routing addition')
    require(all(103.8<=p.ToMM(v.x)<=105 and 251<=p.ToMM(v.y)<=259 for t in additions for v in [t.GetStart(),t.GetEnd()]),'Jack patch leaves local area')
    require(all(p.ToMM(t.GetWidth())==.3 for t in additions),'Unreviewed jack trace width')
    require(len(moved)==1 and moved[0]['reference']=='J7','Unrelated placement modification')
    for pin in ['2','3','4']:
        q=next(q for q in fps['J7'].Pads() if q.GetNumber()==pin)
        require(q.GetNetname().startswith('unconnected-'),'Floating sleeve/switch connected')
        require(sum(t.GetNetname()==q.GetNetname() for t in b.GetTracks())==0,'NC contact routed')
        require(sum(a.GetNetname()==q.GetNetname() for a in pads)==1,'NC contact shares net')
    require(fps['J7'].GetPosition()==p.VECTOR2I(p.FromMM(99.75),p.FromMM(254.3)) and fps['J7'].GetOrientationDegrees()==0,'Unreviewed J7 placement')
    (out/'source.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(ROOT))+'\n' for f in sorted(protected+[board_file])))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    for f,digest in before.items():require(hashlib.sha256(f.read_bytes()).hexdigest()==digest,'Validation mutated source: '+str(f))
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
