#!/usr/bin/env python3
"""Check the mechanical-only Y roll and generate reviewable winding paths.

Uses native J4 pad coordinates without saving the board. OpenSCAD checks are
optional; all outputs are mechanical review artifacts, not fabrication files.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '2b8505129a79ad33fd0c54518243f75789cc4927'
MODEL = ROOT / 'mechanical/receiver-envelope.scad'
OUT = ROOT / 'docs/validation/body-orientation'
NAMES = ['W1 start/dot', 'W1 finish', 'W_RX start', 'W_RX finish',
         'W_VR start/dot', 'W_VR finish', 'loop shield return']
COLORS = [[.75,.25,.08]]*2 + [[.12,.32,.85]]*2 + [[.85,.65,.1]]*2 + [[.3,.65,.65]]


def norm(v): return math.sqrt(sum(x*x for x in v))
def sub(a,b): return [x-y for x,y in zip(a,b)]
def add(a,b): return [x+y for x,y in zip(a,b)]
def mul(a,s): return [x*s for x in a]
def unit(v): return mul(v,1/norm(v))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]


def segment_distance(p,q,r,s):
    """Minimum distance between two finite 3D line segments."""
    u,v,w = sub(q,p),sub(s,r),sub(p,r)
    a,b,c,d,e = dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    assert a>1e-12 and c>1e-12, 'Zero-length conductor segment'
    clamp = lambda x:max(0,min(1,x))
    denominator = a*c-b*b
    first = clamp((b*e-c*d)/denominator) if denominator>1e-12 else 0
    second = (b*first+e)/c
    if second<0: second,first = 0,clamp(-d/a)
    elif second>1: second,first = 1,clamp((b-d)/a)
    return norm(add(w,sub(mul(u,first),mul(v,second))))


def fillet(points, radius):
    """Circular 3D fillets, <=5deg sampling; also return exact arc length."""
    d = [0.0]*len(points)
    angles = [0.0]*len(points)
    arcs = {}
    for i in range(1,len(points)-1):
        a,b = unit(sub(points[i-1],points[i])),unit(sub(points[i+1],points[i]))
        theta = math.acos(max(-1,min(1,dot(a,b))))
        phi = math.pi-theta
        if phi < 1e-8: continue
        d[i] = radius*math.tan(phi/2)
        angles[i] = phi
        centre = add(points[i],mul(unit(add(a,b)),radius/math.sin(theta/2)))
        u = unit(sub(add(points[i],mul(a,d[i])),centre))
        w = unit(sub(add(points[i],mul(b,d[i])),centre))
        n = unit(cross(u,w))
        v = cross(n,u)
        count = math.ceil(phi/math.radians(5))
        arcs[i] = [add(centre,mul(add(mul(u,math.cos(phi*j/count)),
                                           mul(v,math.sin(phi*j/count))),radius))
                   for j in range(count+1)]
    lengths = [math.dist(a,b) for a,b in zip(points,points[1:])]
    assert all(d[i]+d[i+1] < length-1e-6 for i,length in enumerate(lengths)), 'Overlapping bend fillets'
    sampled = [points[0]]
    for i in range(1,len(points)-1): sampled += arcs.get(i,[points[i]])
    sampled.append(points[-1])
    return sampled,sum(lengths)-2*sum(d)+radius*sum(angles)


def module(text,name):
    start = re.search(r'\bmodule\s+'+name+r'\s*\(',text).start()
    opening = text.index('{',start)
    depth = 1
    end = opening+1
    while depth:
        depth += (text[end]=='{')-(text[end]=='}')
        end += 1
    return text[start:end]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--update-paths',action='store_true')
    parser.add_argument('--openscad',type=Path)
    args = parser.parse_args()
    c = json.loads((ROOT/'mechanical/m6-envelope.json').read_text())
    source = MODEL.read_text()
    def value(name):
        return json.loads(re.search(r'^'+name+r'\s*=\s*([^;]+);',source,re.M).group(1))
    assert value('body_roll_deg') == -90
    for flag in ('show_clearances','show_service_access','show_cable_envelopes','show_alignment_guides','show_access'):
        assert value(flag) is False, flag+' must be hidden in the default product view'
    z0 = (c['case']['front_z']+c['case']['rear_z'])/2
    def roll(q): return [z0-q[2],q[1],z0+q[0]]
    exit_local = value('winding_exit_local')
    wire_d,bend,spare = (value(x) for x in ('winding_wire_d','winding_bend_r','winding_service_reserve'))
    assert exit_local[2] == c['case']['front_z']
    assert exit_local[1]+value('winding_exit_d')/2+.5 <= c['case']['height']/2-1.5
    import pcbnew as p
    board = p.LoadBoard(str(ROOT/'hardware/kicad/ardf80-ng.kicad_pcb'))
    header = next(f for f in board.GetFootprints() if f.GetReference()=='J4')
    pads = {pad.GetNumber():pad for pad in header.Pads()}
    pad_xyz = {}
    for pin in range(1,8):
        q = pads[str(pin)].GetPosition()
        pad_xyz[pin] = [p.ToMM(q.x)-120,180-p.ToMM(q.y),11]
    angle = math.radians(c['loop']['lead_exit_angle_deg'])
    def polar(r,t,z):
        radial = math.sqrt(r*r-t*t)
        return [radial*math.cos(angle)-t*math.sin(angle),
                radial*math.sin(angle)+t*math.cos(angle),z]
    ends = [-5.4,.6,1.8,1.8,3,5.4,0]
    def routes(y):
        paths,details = [],[]
        for pin in range(1,8):
            row,col = (pin-1)//2,(pin-1)%2
            # Order the seven insulated leads through the port toward their
            # fixed frame endpoints; retain their individual winding identity.
            dx = [-2,-1.2,-.4,.4,1.4,2.1,-1.7][pin-1]
            dy = [.8,1.2,.4,-.4,-1.2,-.4,-1.2][pin-1]
            assert math.hypot(dx,dy)+wire_d/2+.3 <= value('winding_exit_d')/2
            ex = [exit_local[0]+dx,y+dy,exit_local[2]]
            side = (-1 if col==0 else 1) if pin<7 else 0
            end = polar(c['loop']['foil_radius'] if pin==7 else c['loop']['groove_radius'],side*1.2,ends[pin-1])
            # Enter from the clear side of the existing4mm comb; avoid the fork.
            entry_t = (-1.6 if col==0 else -1.2) if pin<7 else -1.2
            entry_z = ends[pin-1]+((-.3 if col==0 else .3) if pin<7 else 0)
            entry = polar(102,entry_t,entry_z)
            # Final bend stays on the clear side until beyond the fork corner.
            approach = polar(107.5,(-1.2 if col==0 else -.2) if pin<7 else -.6,
                             ends[pin-1]+((-.2 if col==0 else .2) if pin<7 else 0))
            raw = [roll(pad_xyz[pin]),roll(add(pad_xyz[pin],[0,0,1.5])),
                   roll([ex[0],ex[1],c['case']['front_z']-c['case']['wall']]),
                   roll(ex),roll(add(ex,[0,0,2])),entry,approach,end]
            path,length = fillet(raw,bend)
            at_exit = min(range(len(path)),key=lambda i:math.dist(path[i],roll(ex)))
            assert math.dist(path[at_exit],roll(ex)) < 1e-6
            external = sum(math.dist(a,b) for a,b in zip(path[at_exit:],path[at_exit+1:]))
            paths.append([[round(v,6) for v in pt] for pt in path])
            details.append({'pin':pin,'identity':NAMES[pin-1],'source_local_mm':pad_xyz[pin],
                            'exit_world_mm':roll(ex),'frame_end_world_mm':end,
                            'external_straight_span_mm':math.dist(roll(ex),end),
                            'external_routed_length_mm':external,
                            'complete_routed_length_mm':length,
                            'complete_length_with_reserve_mm':length+spare})
        return paths,details
    paths,details = routes(exit_local[1])
    separation = []
    for i,first in enumerate(paths):
        for j,second in enumerate(paths[i+1:],i+1):
            distance = min(segment_distance(p,q,r,s)
                           for p,q in zip(first,first[1:])
                           for r,s in zip(second,second[1:]))
            separation.append({'pins':[i+1,j+1],'minimum_centreline_mm':distance})
    assert min(x['minimum_centreline_mm'] for x in separation)>=wire_d, separation
    assert max(x['external_routed_length_mm']+spare for x in details) <= 55
    assert max(x['complete_length_with_reserve_mm'] for x in details[:6]) <= 55
    generated = '// Generated by scripts/verify-body-orientation.py --update-paths.\n'
    generated += '// Coordinates are WORLD assembly mm; real insulated leads, not clearance volumes.\n'
    for name,data in [('winding_lead_names',NAMES),('winding_lead_colors',COLORS),('winding_lead_paths',paths)]:
        generated += name+' = '+json.dumps(data,separators=(',',':'))+';\n'
    target = ROOT/'mechanical/winding-leads.scad'
    if args.update_paths: target.write_text(generated)
    assert target.read_text()==generated, 'Regenerate winding paths after a parameter change'
    head = subprocess.check_output(['git','show',BASELINE+':mechanical/receiver-envelope.scad'],cwd=ROOT,text=True)
    for name in ('frame','windings','loop_shield','quadrant','splice','board','cradle','panel_button'):
        assert module(source,name)==module(head,name), name+' changed'
    protected = subprocess.check_output(['git','ls-files','hardware','reference',
                                        'mechanical/m6-envelope.json','mechanical/m6-parameters.scad'],cwd=ROOT,text=True).splitlines()
    for name in protected:
        original = subprocess.check_output(['git','show',BASELINE+':'+name],cwd=ROOT)
        assert (ROOT/name).read_bytes()==original, 'Frozen file changed: '+name
    assert roll([0,0,z0])==[0,0,z0]
    shafts = [roll([20,y,12.5]) for y in (52,26)]
    assert shafts==[[-3,52,29.5],[-3,26,29.5]]
    def corner_radius(xrange,yrange):
        return max(math.hypot(x,y) for x in xrange for y in yrange)
    loop_clearance = {
        'body_mm':104-corner_radius([-16.5,16.5],[-84,84]),
        'knobs_mm':104-corner_radius([-12,6],[17,61]),
        'usb_plug_mm':104-corner_radius([3.8,11.8],[-72.5,-60.5]),
        'headphone_plug_mm':104-corner_radius([-2.5,7.5],[-80.5,-70.5]),
        'whip_to_frame_z_mm':21.5-.75-9,
    }
    assert all(distance>0 for distance in loop_clearance.values()), loop_clearance
    checks = {}
    if args.openscad:
        base = ('use <'+str(MODEL)+'>\ninclude <'+str(ROOT/'mechanical/m6-parameters.scad')+'>\n'
                'include <'+str(target)+'>\n$fn=72;body_roll_deg=-90;body_axis_z=9.5;'
                'winding_wire_d=.6;show_components=true;show_front_lid=true;show_rear_hatch=true;\n')
        cases = {
            'fork_plug_tools':'intersection(){struts();roll_body()access_envelopes();}',
            'fork_body_interior':'intersection(){struts();roll_body()translate([0,0,9.5])scale([46.98/47,167.98/168,32.98/33])translate([0,0,-9.5])shell_volume();}',
            'fork_cable_clearance':'intersection(){struts();cable_envelopes();}',
            'frame_cables':'intersection(){frame();winding_leads();}',
            'winding_grooves_cables':'intersection(){windings();difference(){winding_leads();for(p=winding_lead_paths)translate(p[len(p)-1])sphere(d=1.4);}}',
            'sleeve_cables':'intersection(){covers();winding_leads();}',
            'alignment_cables':'intersection(){roll_body()alignment_guides();cable_envelopes();}',
            'battery_cables':'intersection(){roll_body()along_y(battery_c[0],battery_c[1]-battery_l/2,battery_c[2],battery_d,battery_l);cable_envelopes();}',
            'vr_button_cables':'intersection(){roll_body()panel_button();cable_envelopes();}',
            'battery_lift_forks':'intersection(){struts();roll_body()service_access();}',
        }
        import tempfile
        OUT.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='ardf80-body-check-') as temp:
            for name,body in cases.items():
                scad = Path(temp)/(name+'.scad');scad.write_text(base+body+'\n')
                result = subprocess.run([str(args.openscad),'-o',str(Path(temp)/(name+'.stl')),str(scad)],capture_output=True,text=True)
                log = result.stdout+result.stderr
                (OUT/(name+'.log')).write_text(log)
                checks[name] = 'PASS' if 'Current top level object is empty.' in log and 'WARNING:' not in log and 'ERROR:' not in log else 'FAIL'
                if checks[name]!='PASS' and (Path(temp)/(name+'.stl')).exists():
                    import shutil
                    shutil.copyfile(Path(temp)/(name+'.stl'),Path('/tmp')/('ardf80-collision-'+name+'.stl'))
                assert checks[name]=='PASS',name+': '+log
    OUT.mkdir(parents=True,exist_ok=True)
    old_exit = roll([-23.5,72,0])
    old_span = math.dist(old_exit,polar(c['loop']['groove_radius'],0,0))
    report = {
        'classification':'CONFIRMED BY CAD: nominal paths/clearances; DESIGN ASSUMPTION: wire/body allowances; TO BE VERIFIED ON PHYSICAL PROTOTYPE: fit, cable dress, RF and grip',
        'body_transform':{'rotation_y_deg':-90,'pivot_mm':[0,0,z0],'centre_unchanged':True,
                          'shaft_body_front_centres_mm':shafts,'shaft_direction':'+Z','vr_direction':'-X',
                          'usb_direction':'+Z','headphone_direction':'-Z','body_assembly_mm':[33,168,47]},
        'projected_loop_clearances':loop_clearance,
        'old_external_straight_span_mm':old_span,
        'exit_local_mm':exit_local,'exit_centre_world_mm':roll(exit_local),
        'external_allowance_mm':55,'original_allowance_retained':True,
        'max_external_straight_span_mm':max(x['external_straight_span_mm'] for x in details),
        'max_external_routed_length_mm':max(x['external_routed_length_mm'] for x in details),
        'external_with_reserve_mm':max(x['external_routed_length_mm'] for x in details)+spare,
        'max_paired_complete_length_with_reserve_mm':max(x['complete_length_with_reserve_mm'] for x in details[:6]),
        'wire_diameter_assumption_mm':wire_d,'minimum_bend_radius_mm':bend,'reserve_mm':spare,
        'conductor_separation':separation,
        'minimum_conductor_centreline_mm':min(x['minimum_centreline_mm'] for x in separation),
        'minimum_conductor_jacket_gap_mm':min(x['minimum_centreline_mm'] for x in separation)-wire_d,
        'conductors':details,
        'candidate_exit_y_mm':[{'y':y,'max_paired_mm':max(d['complete_length_with_reserve_mm'] for d in routes(y)[1][:6]),
                                'max_external_mm':max(d['external_routed_length_mm'] for d in routes(y)[1])} for y in (78,79,79.5,80)],
        'hole_top_edge_web_mm':84-exit_local[1]-(value('winding_exit_d')+1)/2,
        'foil_gap_mm':c['loop']['shield_gap_mm'],'foil_gap_angle_deg':c['loop']['shield_gap_angle_deg'],
        'geometry_checks':checks,'frozen_files_checked':len(protected),
        'frozen_baseline_commit':BASELINE,
        'reference_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in protected if name.startswith('reference/')},
        'default_helper_flags':{name:value(name) for name in ('show_clearances','show_service_access','show_cable_envelopes','show_alignment_guides','show_access')},
        'source_sha256':{str(x.relative_to(ROOT)):hashlib.sha256(x.read_bytes()).hexdigest() for x in (MODEL,target)},
        'limits':'External55mm retained. RF pairs including internal route +3mm reserve also <=55mm. Single shield return has separate total cut length; only J4.7, no second shield return. Final M6 component boxes remain conservative approximations.'
    }
    (OUT/'review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('max_external_straight_span_mm','max_external_routed_length_mm',
          'external_with_reserve_mm','max_paired_complete_length_with_reserve_mm','geometry_checks','frozen_files_checked')},indent=2))


if __name__=='__main__': main()
