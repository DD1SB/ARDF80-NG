#!/usr/bin/env python3
"""Native complete-assembly and service-path audit for direct LiYY entry.

Uses installed component COURTYARD/height envelopes, actual forks/body/lid,
the largest assumed jacket seated in the cradle, and separate print STLs.
Splice PCB is a reserved volume, not a new receiver PCB or fabricated board.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

from antenna_entry import routing
from antenna_fdm import published_revision, load, data, entry_data

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'mechanical/receiver-envelope.scad'


def saddle_clearance(c):
    """Bind standard M3 dimensions and reported margins to native probes."""
    f=c['saddle_fastener']
    expected={'screw_length_mm':8.0,'screw_head_diameter_mm':6.0,
              'screw_head_envelope_depth_mm':1.7,'screw_head_max_x_mm':-9.6,
              'nut_nominal_thickness_mm':2.4,'nut_maximum_fit_thickness_mm':3.0,
              'nut_across_flats_mm':5.5,'nut_bearing_x_mm':-14.0,
              'nut_pocket_across_flats_mm':5.8,'driver_shaft_diameter_mm':2.4,
              'driver_working_length_mm':18.0,'driver_across_flats_mm':2.0,
              'driver_long_leg_mm':60.0,'driver_turning_sweep_deg':60.0,
              'minimum_J4_service_clearance_mm':1.0}
    assert all(f[k]==v for k,v in expected.items()),'Update native probes with changed hardware dimensions'
    assert c['cassette_cover_fastener_y_mm']==76.2
    assert c['cassette_clamp_fastener_z_mm']==5.8
    assert c['cassette_cover_fasteners_mm']==[[78.5,-.5],[63,19.4]]
    assert c['cassette_fastener_clearance_mm']==3.4
    source=(ROOT/'mechanical/antenna-entry.scad').read_text()
    for token in ['cylinder(d=5.8/cos(30),h=3.6,$fn=6)',
                  'clamp_screw_cut(fdm_saddle_fastener_z,3.4,-11.3,1.7,6.4/3.4)',
                  'clamp_screw_cut(fdm_saddle_fastener_z,5.4,-9.6,19.6)',
                  'slab(-9.5,76.9,2.9,15.1,0.9,20)']:
        assert token in source,'Saddle geometry changed; update clearance proof'
    return {'selected_hardware':f,'all_antenna_joints':c['antenna_hardware'],
            'screw_axis_YZ_mm':[76.2,5.8],
            'cover_fastener_axes_YZ_mm':c['cassette_cover_fasteners_mm'],
            'minimum_complete_saddle_J4_service_clearance_mm':77.8-76.8,
            'minimum_screw_head_J4_service_clearance_mm':-8.5-f['screw_head_max_x_mm'],
            'minimum_nut_J4_service_clearance_mm':-8.5-f['nut_bearing_x_mm'],
            'nominal_tool_access_clearance_mm':0.4,
            'tool_proof':'60deg filled turning sweep of ordinary 2mm AF L-key, short leg18/long leg60. Native2.4mm envelope plus expanded3.198mm envelope proves0.4mm clearance, including the strap reserve, with0.001mm allowance.',
            'tool_service_condition':'Four forks and cover removed, body withdrawn +X30, J4 unplugged and its short output harness parked aside. Start long leg toward -Y and turn toward -Z; tighten saddle before closing/reinstalling body.',
            'nut_counterhold_tool':'Ordinary5.5mm AF open spanner: conservative14mm head diameter,4mm thickness,60mm handle toward -Y; X[-18.5,-14.5]. Nominal backplate clearance0.5mm; expanded0.399mm in all axes proves at least0.4mm.',
            'J4_margin_proof':'Native saddle and full entry hardware tested against J4 envelope expanded1mm in all axes, with0.001mm numerical allowance.',
            'nut_pocket':'Through AF5.8 hex window in existing2.5mm cover; ordinary2.4mm full nut recessed. Saddle also checked with3.0mm fit envelope. Cover/fork nuts checked at2.5mm, exceeding standard2.4mm thickness.',
            'saddle_head_bearing_web_mm':1.1,
            'local_front_edge_relief_mm':0.8,
            'retained_strap_front_web_thickness_mm':1.0,
            'retained_strap_front_web_upper_height_mm':10-(5.8+2.7*math.sqrt(2)-1.5),
            'fastener_material':'A2 stainless steel throughout; no electrically insulating hardware requirement',
            'shield_gap_proof':'All11 metal screw/nut assemblies tested against the complete6mm gap band; no metal fastener bridges either gap edge. Original shield return/J4.7 routing unchanged.',
            'new_FDM_supports':False,'physical_fastener_and_slicer_fit':'PENDING'}


def validation_evidence(work,names):
    inputs=list((ROOT/'mechanical').glob('*.scad'))+[ROOT/'mechanical/antenna-fdm.json',
           ROOT/'scripts/antenna_entry.py',ROOT/'scripts/antenna_fdm.py']
    def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    probes={}
    for name in names:
        src=work/(name+'.scad');log=work/(name+'.log')
        assert src.stat().st_mtime>=max(p.stat().st_mtime for p in inputs)
        assert log.stat().st_mtime>=src.stat().st_mtime
        assert 'Current top level object is empty' in log.read_text()
        probes[name]={'SCAD_sha256':digest(src),'log_sha256':digest(log)}
    return {'model_input_sha256':{str(p.relative_to(ROOT)):digest(p) for p in inputs},
            'native_probe_sha256':probes}


def verify_assembly_bounds(c):
    """Cover the cell/whip and certify the upper-region motion reduction."""
    source=(ROOT/'mechanical/m6-parameters.scad').read_text()
    def value(name):return json.loads(re.search(r'\b'+name+r'\s*=\s*([^;]+);',source)[1])
    axis=(value('rear_z')+value('front_z'))/2
    cell=value('battery_c')
    # Existing service-patch pack limit: 19 x67, plus ±0.3 axial location.
    xs=[axis-cell[2]-9.5,axis-cell[2]+9.5+30]
    ys=[cell[1]-33.5-.3,cell[1]+33.5+.3]
    radial=math.hypot(max(map(abs,xs)),max(map(abs,ys)))
    minimum_frame_radius=min(c['frame_inner_radius_mm'],c['mount_ear_inner_radius_mm'])
    assert radial<minimum_frame_radius
    assert ys[1]<c['splice_cassette_base_mm']['origin'][1]
    _,_,_,shield,_=entry_data(c)
    whip_min=axis+12-.75
    jacket_top=max(p[2] for p in routing(c,c['cable_fit_envelope_max_od_mm'])[0])+c['cable_fit_envelope_max_od_mm']/2
    foil_top=c['frame_bottom_z_mm']+c['assembled_height_mm']+c['foil_preview_thickness_mm']
    shield_top=max(p[2] for p in shield)+c['lead_preview_diameter_mm']/2
    assert max(jacket_top,foil_top,shield_top)<whip_min
    assert c['splice_cassette_base_mm']['origin'][1]+c['splice_cassette_base_mm']['size'][1]<value('case_h')/2
    # The body motion has X[-16.5,46.5], Y[-84,84]. Even the
    # conservative service window lies entirely inside the hoop opening.
    window_radius=math.hypot(47,84)
    assert window_radius<minimum_frame_radius
    path,branches,_=routing(c,c['cable_fit_envelope_max_od_mm'])
    jacket_radius=c['cable_fit_envelope_max_od_mm']/2
    # Ring segments stay radially outside this window; the inward branches
    # are entirely above Y60.5, including their maximum jacket radius.
    assert c['cable_centre_radius_mm']-jacket_radius>window_radius
    branch_min_y=min(p[1] for branch in branches for p in branch)-jacket_radius
    shield_min_y=min(p[1] for p in shield)-c['lead_preview_diameter_mm']/2
    entry_min_y=c['splice_cassette_base_mm']['origin'][1]
    assert min(branch_min_y,shield_min_y)>=entry_min_y
    # The enlarged upper bolt land starts0.5mm below the common native
    # motion crop. Certify that narrow strip separately rather than silently
    # omitting it from the service check. Body X translation is nonnegative.
    entry_source=(ROOT/'mechanical/antenna-entry.scad').read_text()
    assert 'slab(-14,60,13.8,1.6,6,9.7)' in entry_source
    assert 'slab(-14,74.9,-4.8,1.6,6.5,7.8)' in entry_source
    strip_x=[-14,-12.4];strip_y=[60,60.5];strip_z=[13.8,23.5]
    envelopes=value('component_envelopes')
    overlap=[e for e in envelopes if e[2][2]>0 and e[1][1]<=strip_y[1]
             and e[1][1]+e[2][1]>=strip_y[0]]
    component_min_x=min(axis-e[1][2]-e[2][2] for e in overlap)
    # Largest native control radius is the18mm knob, centered at localZ12.5.
    model_source=MODEL.read_text()
    assert 'along_x(q[0]+12,q[1],q[2],18,12)' in model_source
    controls_min_x=min(axis-q[2]-9 for q in value('pot_axes'))
    assert min(component_min_x,controls_min_x,axis)>strip_x[1]
    # The tab strip lies in the shell's existing inner rectangular void,
    # well away from its2.5mm rounded corners and all PCB mount bosses.
    inner_x=[axis-(value('rear_z')+value('wall')+value('front_z')-value('rear_z')),
             axis-value('rear_z')-value('wall')]
    inner_z=[axis-value('case_w')/2+value('wall'),axis+value('case_w')/2-value('wall')]
    assert inner_x[0]<strip_x[0]<strip_x[1]<inner_x[1]
    assert inner_z[0]<strip_z[0]<strip_z[1]<inner_z[1]
    assert strip_y[1]<value('case_h')/2-value('wall')-2.5
    assert all(q[1]+3.3<strip_y[0] or q[1]-3.3>strip_y[1] for q in value('mount_xy'))
    other_max_y=max(value('battery_c')[1]+40.3,value('vr_c')[1]+5.5,
                    value('jack_xy')[1]+8,value('usb_xy')[1]+4.47,
                    value('power_xy')[1]+3.25,value('ntc_xy')[1]+2)
    assert other_max_y<strip_y[0]
    below_crop={'CAD_PASS':True,'fixed_tab_strip_bounds_mm':[strip_x,strip_y,strip_z],
                'overlapping_component_references':[e[0] for e in overlap],
                'minimum_component_X_mm':component_min_x,'minimum_control_X_mm':controls_min_x,
                'minimum_X_separation_mm':min(component_min_x,controls_min_x,axis)-strip_x[1],
                'inside_existing_shell_void_X_mm':inner_x,'inside_existing_shell_void_Z_mm':inner_z,
                'other_body_parts_max_Y_mm':other_max_y,
                'proof':'All electronics/control/PCB solids overlappingY60..60.5 lie to the right of the tab; +X motion increases clearance. The tab is inside the empty shell cavity, clear of all mount bosses; remaining cell/cradle/button/jack/connector parts lie belowY60.'}
    captive_nuts={'CAD_PASS':True,'nut_Z_intervals_mm':[[-12.5,-10],[29,31.5]],
                  'all_fixed_parts_Z_interval_mm':[-4.8,23.5],'minimum_Z_separation_mm':5.2,
                  'proof':'Forks and screws removed before body motion; retained full nuts move with body. Nut Z intervals are disjoint from the fixed ring/cable/cassette/saddle hardware throughout +X30 motion.'}
    result={'CAD_PASS':True,'cell_envelope_mm':[19,67],'cell_axial_location_allowance_mm':.3,
            'cell_maximum_radial_bound_during_body_X0_to_30_mm':radial,
            'minimum_new_frame_material_radius_mm':minimum_frame_radius,
            'cell_Y_bound_mm':ys,'entry_plastic_max_Y_mm':81.4,'whip_start_Y_mm':value('case_h')/2,
            'whip_minimum_Z_mm':whip_min,'maximum_jacket_top_Z_mm':jacket_top,
            'foil_top_Z_mm':foil_top,'shield_return_top_Z_mm':shield_top,
            'service_window_radial_bound_mm':window_radius,
            'upper_motion_min_Y_mm':entry_min_y,'minimum_fixed_entry_Y_mm':60,
            'upper_backplate_below_native_crop':below_crop,'retained_body_nuts':captive_nuts,
            'inward_jackets_min_Y_mm':branch_min_y,
            'shield_return_min_Y_mm':shield_min_y,
            'motion_reduction':'Fixed solids atY>=60.5 use the native motion check; the0.5mm lower upper-backplate strip is certified separately by cavity/component/control bounds. The circular hoop/jacket are outside the conservative XY service window; the whip is above their Z bound. Native moving parts are cropped at Y60.5; the PCB substrate is conservatively filled without mounting holes.',
            'method':'Conservative bounds complement native solids; body movement does not change Y or Z',
            'physical_status':'Existing pack/foil tolerances and actual fit remain prototype checks'}
    dest=ROOT/'docs/validation/antenna-enclosure-entry';dest.mkdir(parents=True,exist_ok=True)
    (dest/'assembly-bounds.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def support_planes(audit, path):
    """Area of above-bed downward planes steeper than the existing 45deg rule."""
    planes=defaultdict(float)
    for tri in audit.triangles(path):
        p,q,r=tri;u=[q[k]-p[k] for k in range(3)];v=[r[k]-p[k] for k in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        magnitude=math.sqrt(sum(x*x for x in n));normal=[x/magnitude for x in n]
        if n[2]>=-1e-10 or max(t[2] for t in tri)<1e-5:continue
        angle=math.degrees(math.asin(min(1,-normal[2])))
        altitude=magnitude/max(math.dist(a,b) for a,b in [(p,q),(q,r),(r,p)])
        if angle<=45.01 or altitude<.0001:continue
        # Group coplanar triangles despite changes to triangulation. A 0.001
        # normal/plane grid and 0.001mm2 area allowance bound float noise.
        key=tuple(round(x,3) for x in normal)+(round(sum(x*y for x,y in zip(normal,p)),3),)
        planes[key]+=magnitude/2
    return planes


def verify_body_supports(audit,c,env,openscad,work):
    """Compare shell/lid overhangs to the unchanged pre-entry body, not to zero."""
    baseline=work/'baseline';baseline.mkdir(parents=True,exist_ok=True)
    names=['receiver-envelope.scad','j7-pj324m0.scad','m6-parameters.scad',
           'antenna-fdm-parameters.scad','winding-leads.scad','antenna-build-view.scad']
    for name in names:
        (baseline/name).write_bytes(subprocess.check_output(['git','show',published_revision(c['baseline'])+':mechanical/'+name],cwd=ROOT))
    preamble='use <receiver-envelope.scad>\ninclude <m6-parameters.scad>\n$fn=72;body_roll_deg=-90;body_axis_z=(rear_z+front_z)/2;\n'
    results=[]
    for name,part in [('main-enclosure','translate([0,0,-rear_z])enclosure();'),
                      ('main-service-cover','translate([0,0,front_z])rotate([180,0,0])lid();')]:
        src=baseline/(name+'.scad');src.write_text(preamble+part+'\n')
        old=baseline/(name+'.stl');new=ROOT/'build/antenna-reva-print'/(name+'.stl')
        deps=[MODEL,ROOT/'mechanical/antenna-entry.scad',ROOT/'mechanical/antenna-fdm-parameters.scad',
              ROOT/'mechanical/m6-parameters.scad',ROOT/'mechanical/j7-pj324m0.scad']
        assert new.exists() and new.stat().st_mtime>=max(p.stat().st_mtime for p in deps),'Refresh main body exports before --support-only'
        assert audit.mesh(new)['closed_shell_count']==1
        run=subprocess.run([openscad,'--export-format','binstl','-o',str(old),str(src)],env=env,text=True,capture_output=True)
        assert run.returncode==0 and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr,run.stderr
        before,after=support_planes(audit,old),support_planes(audit,new)
        assert all(k in before and area<=before[k]+.001 for k,area in after.items()),name
        results.append({'part':name,'new_support_planes':0,'baseline_overhang_area_mm2':sum(before.values()),
                        'current_overhang_area_mm2':sum(after.values()),'baseline_STL_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
                        'current_STL_sha256':hashlib.sha256(new.read_bytes()).hexdigest()})
    report={'CAD_PASS':True,'baseline':c['baseline'],'new_supports_required':False,
            'method':'Above-bed downward planes >45.01deg compared by area with the baseline shell/lid in the same bed orientation; normal/plane rounding0.001, area allowance0.001mm2, facet slivers <0.0001mm altitude excluded as in the ring audit',
            'scope':'No new support demand from entry slot or cover fastener holes. Inherited body features are reported, not qualified as support-free.',
            'body_parts':results,'new_cartridge_saddle_support_evidence':'../antenna-fdm/validation.json','slicer_toolpaths':'PENDING'}
    dest=ROOT/'docs/validation/antenna-enclosure-entry';dest.mkdir(parents=True,exist_ok=True)
    (dest/'print-support-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS no new shell/lid support planes versus baseline',flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--openscad',default=shutil.which('openscad') or 'openscad')
    ap.add_argument('--jobs',type=int,default=2)
    ap.add_argument('--probe',action='append',help='Run selected diagnostic probe(s); does not write full validation')
    ap.add_argument('--support-only',action='store_true',help='Check baseline/current body support facets using freshly exported main body STLs')
    args=ap.parse_args()
    work=ROOT/'build/antenna-enclosure-entry';work.mkdir(parents=True,exist_ok=True)
    spec=importlib.util.spec_from_file_location('audit',ROOT/'scripts/verify-antenna-build-view.py')
    audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
    c=load();path,branches,bends=routing(c,c['cable_fit_envelope_max_od_mm'])
    saddle_clearance(c)
    verify_assembly_bounds(c)
    assert bends['fillet_minimum_inside_jacket_radius_mm']>=4*c['cable_fit_envelope_max_od_mm']
    nominal,leads=data(c);_,_,tab,shield,_=entry_data(c)
    env=dict(os.environ,QT_QPA_PLATFORM='offscreen')
    if args.support_only:
        verify_body_supports(audit,c,env,args.openscad,work)
        return
    preamble=f'''use <{MODEL}>
include <{ROOT}/mechanical/m6-parameters.scad>
include <{ROOT}/mechanical/antenna-fdm-parameters.scad>
include <{ROOT}/mechanical/winding-leads.scad>
$fn=72;body_roll_deg=-90;body_axis_z=(rear_z+front_z)/2;
winding_wire_d=.6;show_components=true;show_front_lid=true;show_rear_hatch=true;show_whip=true;show_foil=true;
module max_jacket(){{cable_tube({json.dumps(path,separators=(',',':'))},6.5);}}
module parts(){{splice_cassette();entry_saddle();}}
module reserved_PCB(){{translate(fdm_splice_PCB_origin)cube(fdm_splice_PCB_size);}}
module PCB_wires(){{translate(fdm_splice_PCB_origin+[1.6,0,0])cube([1.2,11,14]);}}
module components(){{roll_body(){{board();for(e=component_envelopes)if(e[3])translate(e[1])cube(e[2]);cradle();battery_foam();panel_button();}}}}
module case_lid(){{roll_body(){{enclosure();lid();hatch();}}}}
module jacket_stubs(){{for(x=[1.5,-5.5])along_y(x,65.5,{bends['jacket_stripping_stations_mm'][0][2]},6.5,4.5);}}
module fanout_room(){{translate([-9.5,65.5,7.4])cube([14.5,7.2,6.9]);}}
module output_leads(){{difference(){{winding_leads();translate([-1.81,65,0])cube([.5,12,7]);}}}}
module J4_service(){{translate([-8.5,65.58,.7])cube([7,11.22,6.14]);}}
module J4_margin(){{translate([-9.499,64.581,-.299])cube([8.998,13.218,8.138]);}}
module E_service(){{
 translate([-14,68.16,16.2])cube([12.5,7.14,4.59]);
 translate([-12.5,76,17.5])cube([8,16,8]);
}}
module CT1_access(){{roll_body()translate([-11,58,11])cylinder(d=4,h=30);}}
module tie_reserve(){{translate([-12.2,78.1,2])cube([20,2.5,13.25]);}}
module strain_strap(){{
 // Material around the saddle/jackets, not the filled interior of the
 // reserved strap plenum. Keep its two vertical slot paths unchanged.
 for(x=[-12.2,6.6])translate([x,78.1,2])cube([1.2,2.5,13.25]);
 translate([-12.2,78.1,2])cube([20,2.5,1]);
 translate([-12.2,78.1,13.7])cube([20,2.5,1.55]);
}}
module saddle_fasteners(){{
 // Reversed M3x8 DIN7991: length includes the countersunk head.
 along_x(-17.6,76.2,fdm_saddle_fastener_z,3,6.3);
 translate([-11.3,76.2,fdm_saddle_fastener_z])rotate([0,90,0])cylinder(d1=3,d2=6,h=1.5);
 along_x(-9.8,76.2,fdm_saddle_fastener_z,6,.2);
 translate([-17,76.2,fdm_saddle_fastener_z])rotate([0,90,0])cylinder(d=5.5/cos(30),h=3,$fn=6);
}}
module cover_fasteners(){{
 for(q=fdm_cover_fasteners){{
  along_x(-16.5,q[0],q[1],6,.2);
  translate([-16.3,q[0],q[1]])rotate([0,90,0])cylinder(d1=6,d2=3,h=1.5);
  along_x(-14.8,q[0],q[1],3,4.3);
  translate([-13,q[0],q[1]])rotate([0,90,0])cylinder(d=5.5/cos(30),h=2.5,$fn=6);
 }}
}}
module frame_fasteners(){{
 for(a=[65,115,245,295])rotate([0,0,a]){{
  translate([104.5,0,-6.6])cylinder(d=3,h=10.3);
  //90deg cone plus0.2mm rim conservatively spans catalogue1.7mm height.
  //Only the plastic-seat probe erodes cone contact by1um.
  e=is_undef($head_contact)?0:$head_contact;
  translate([104.5,0,3.7])cylinder(d1=3-2*e,d2=6-2*e,h=1.5);
  translate([104.5,0,5.2])cylinder(d=6-2*e,h=.2);
  translate([104.5,0,-5.5])cylinder(d=5.5/cos(30),h=2.5,$fn=6);
 }}
}}
module fork_body_fasteners(){{
 roll_body()for(s=[-1,1],t=[-1,1])
 translate([s*(case_w/2+4),t*66,12])rotate([0,-s*90,0]){{
  // M3x10 DIN912 length excludes the external5.5 x3mm cap head.
  cylinder(d=3,h=10);translate([0,0,-3])cylinder(d=5.5,h=3);
  translate([0,0,5.5])cylinder(d=5.5/cos(30),h=2.5,$fn=6);
 }}
}}
module mount_fasteners(){{frame_fasteners();fork_body_fasteners();}}
module frame_key_tools(){{
 for(a=[65,115,245,295])rotate([0,0,a]){{
  translate([104.5,0,5.4])cylinder(d=2.4,h=18);
  along_x(44.5,0,23.4,2.4,60);
 }}
}}
module frame_nut_tools(){{
 // Ordinary5.5mm nutdriver/socket envelopeD9 x25, axial underside access.
 for(a=[65,115,245,295])rotate([0,0,a])
 translate([104.5,0,-28.5])cylinder(d=9,h=25);
}}
module fork_key_tools(){{
 for(s=[-1,1],t=[-1,1]){{
  translate([-2.5,t*66,body_axis_z+s*(case_w/2+7)])rotate([s<0?180:0,0,0]){{
   cylinder(d=3,h=20);along_x(0,0,20,3,75);
  }}
 }}
}}
module all_fasteners(){{front_fasteners();mount_fasteners();}}
module shield_gap_band(){{translate([-3,98,-20])cube([6,18,65]);}}
module front_fasteners(){{cover_fasteners();saddle_fasteners();}}
module fasteners_without_seating_faces(){{difference(){{front_fasteners();
 for(x=[-16.5,-14,-13,-12.4,-9.6])translate([x-.001,55,-7])cube([.002,35,32]);
}}}}
module mounts_without_seating_faces(){{difference(){{let($head_contact=.001)mount_fasteners();
 for(z=[-3,3,5.4,body_axis_z-case_w/2-4,body_axis_z-case_w/2,body_axis_z-case_w/2+2.5,body_axis_z-case_w/2+1.5,
         body_axis_z+case_w/2-2.5,body_axis_z+case_w/2-1.5,body_axis_z+case_w/2,body_axis_z+case_w/2+4])
 translate([-120,-120,z-.001])cube([240,240,.002]);
}}}}
module cover_tools(){{for(q=fdm_cover_fasteners)along_x(-40,q[0],q[1],5,23.5);}}
module saddle_tool(d=2.4){{
 // Ordinary2mm AF L-key, conservative round2.4mm shaft.
 along_x(-9.6,76.2,fdm_saddle_fastener_z,d,18);
 // Filled60deg sweep, initially toward -Y, turning toward -Z.
 // Round shaft exceeds the2/sqrt(3) hex corner diameter, including sag.
 hull()for(a=[0:1:60])translate([8.4,76.2,fdm_saddle_fastener_z])
 rotate([a,0,0])rotate([90,0,0])cylinder(d=d,h=60);
}}
module nut_tool(m=0){{
 // Ordinary full-size spanner, no thin-tool dependence.
 along_x(-18.5-m,76.2,fdm_saddle_fastener_z,14+2*m,4+2*m);
 translate([-18.5-m,16.2-m,fdm_saddle_fastener_z-2-m])cube([4+2*m,60+2*m,4+2*m]);
}}
module fixed_ring(){{frame();covers();}}
module service_window(){{
 // Bounds contain both complete service motions, including the E whip.
 // Crop EACH obstacle before union: the unused circular jacket/hoop would
 // otherwise overflow OpenSCAD 2021's cache at every service station.
 translate([-45,-84,-30])cube([92,168,100]);
 translate([-45,84,20.7])cube([92,210,2]);
}}
module service_crop(){{intersection(){{children();service_window();}}}}
// Remove only the intended seating planes for the carrier/lid and saddle.
module without_contacts(){{difference(){{children();
 for(z=[3,14.5,18])translate([-130,-130,z-.001])cube([260,260,.002]);
 for(x=[-14,-13,-12.4])translate([x-.001,55,-7])cube([.002,35,40]);
}}}}
module lid_withdrawal(){{for(x=[0:-1:-25])difference(){{
 intersection(){{translate([x,0,0])roll_body()lid();children();}}
 // Initial lid/cartridge and actuator seating at X=-14 is surface contact.
 translate([-14.001,-90,-20])cube([.002,180,80]);
}}}}
// Fixed obstacles atY>=60.5 use this native crop. The0.5mm bolt-tab strip
// below it is certified separately by cavity/component/control bounds in
// assembly-bounds.json. Keep the native shell and upper components; a
// filled PCB substrate is conservative. This avoids rebuilding the 170
// lower component solids at every station without dropping an obstacle.
module upper_moving_body(){{intersection(){{
 translate([-50,60.5,-40])cube([100,240,120]);
 roll_body(){{
  enclosure();slab(-board_w/2,60.5,-pcb_t,board_w,board_h/2-60.5,pcb_t);
  for(e=component_envelopes)if(e[1][1]+e[2][1]>=60.5&&e[2][2]>0)translate(e[1])cube(e[2]);
  for(i=[0:1]){{q=pot_axes[i];
   along_x(q[0]-pot_depths[i],q[1],q[2],17,pot_depths[i]);
   along_x(q[0],q[1],q[2],7,6.5);along_x(q[0]+6.5,q[1],q[2],6,13.5);
   along_x(q[0]+12,q[1],q[2],18,12);
  }}
  cradle();battery_foam();panel_button();hatch();headphone_jack();
  slab(usb_xy[0]-4,usb_xy[1]-4.47,0,7.35,8.94,3.31);
  slab(power_xy[0]-1.25,power_xy[1]-3.25,0,2.5,6.5,3.5);
  slab(ntc_xy[0]-1,ntc_xy[1]-.6,0,2,1.2,.9);
  slab(ntc_xy[0]-2,ntc_xy[1]-2,.9,4,4,2.6);
  along_y(12,84,18,1.5,210);
 }}
}}}}
// Ring forks are UNBOLTED AND REMOVED first; cables/cartridge stay fixed.
module body_withdrawal(){{for(x=[0:1:30])intersection(){{
 translate([x,0,0])upper_moving_body();children();
}}}}
'''
    # All probes use actual native solids. Contact planes are excluded only
    # where parts deliberately mate; no functional interference is excused.
    pairs={
      'frame-key-access':('frame_key_tools();','frame();struts();components();case_lid();parts();'),
      'frame-nut-access':('frame_nut_tools();','fixed_ring();struts();max_jacket();components();case_lid();parts();'),
      'fork-key-access':('fork_key_tools();','fixed_ring();struts();max_jacket();components();case_lid();parts();'),
      'metal-mounts-plastic':('mounts_without_seating_faces();','fixed_ring();struts();case_lid();'),
      'metal-mounts-assembly':('mount_fasteners();','max_jacket();components();parts();reserved_PCB();PCB_wires();front_fasteners();E_service();J4_service();'),
      'metal-shield-gap':('all_fasteners();','shield_gap_band();'),
      'max-jackets-frame':('max_jacket();','fixed_ring();'),
      'max-jackets-forks':('max_jacket();','struts();'),
      'max-jackets-case-lid':('max_jacket();','case_lid();'),
      'max-jackets-components':('max_jacket();','components();'),
      'max-jackets-cartridge':('max_jacket();','splice_cassette();'),
      'max-jackets-saddle':('max_jacket();','entry_saddle();'),
      'cartridge-saddle':('without_contacts()splice_cassette();','entry_saddle();'),
      'cartridge-case-lid':('without_contacts()parts();','case_lid();'),
      'cartridge-components':('parts();','components();'),
      'cartridge-forks':('parts();','struts();'),
      'PCB-cartridge':('without_contacts()reserved_PCB();','parts();'),
      'PCB-components':('reserved_PCB();PCB_wires();','components();case_lid();max_jacket();'),
      'stripped-end-room':('jacket_stubs();','components();case_lid();parts();reserved_PCB();'),
      'fanout-room':('fanout_room();','components();case_lid();parts();reserved_PCB();PCB_wires();front_fasteners();E_service();J4_service();'),
      'grouped-leads-components':('output_leads();','components();parts();case_lid();'),
      'shield-return-assembly':('shield_return();','components();parts();case_lid();frame();covers();max_jacket();struts();'),
      'strain-strap-space':('tie_reserve();','components();case_lid();splice_cassette();'),
      'fasteners-components':('front_fasteners();','components();reserved_PCB();PCB_wires();max_jacket();'),
      'fasteners-plastic':('fasteners_without_seating_faces();','parts();case_lid();'),
      'saddle-hardware-strap':('saddle_fasteners();','strain_strap();'),
      'saddle-cover-fasteners':('saddle_fasteners();','cover_fasteners();'),
      'E-input-service':('E_service();','parts();max_jacket();shield_return();front_fasteners();'),
      'J4-withdrawal':('J4_service();','parts();reserved_PCB();PCB_wires();max_jacket();front_fasteners();'),
      'J4-service-margin':('J4_margin();','parts();front_fasteners();'),
      'saddle-screw-access':('saddle_tool();','parts();reserved_PCB();PCB_wires();max_jacket();shield_return();fixed_ring();tie_reserve();translate([30,0,0])components();translate([30,0,0])roll_body()enclosure();'),
      'saddle-tool-margin':('saddle_tool(3.198);','parts();reserved_PCB();PCB_wires();max_jacket();shield_return();fixed_ring();tie_reserve();translate([30,0,0])components();translate([30,0,0])roll_body()enclosure();'),
      'saddle-nut-access':('nut_tool();','parts();reserved_PCB();PCB_wires();max_jacket();shield_return();fixed_ring();tie_reserve();translate([30,0,0])components();translate([30,0,0])roll_body()enclosure();'),
      'saddle-nut-margin':('nut_tool(.399);','parts();reserved_PCB();PCB_wires();max_jacket();shield_return();fixed_ring();tie_reserve();translate([30,0,0])components();translate([30,0,0])roll_body()enclosure();'),
      'CT1-access':('roll_body()alignment_guides();','parts();reserved_PCB();PCB_wires();max_jacket();'),
      'cover-screw-access':('cover_tools();','parts();max_jacket();fixed_ring();struts();components();'),
      'battery-service':('roll_body()service_access();','parts();max_jacket();'),
      'external-connector-service':('roll_body()connector_clearances();','parts();max_jacket();'),
      'lid-removal':('lid_withdrawal();','parts();saddle_fasteners();service_crop()max_jacket();service_crop()fixed_ring();service_crop()components();'),
      # Cover screws are released first; the saddle screw/nut stay with the
      # cartridge throughout withdrawal and must also clear the moving body.
      'body-removal':('body_withdrawal();','parts();service_crop()max_jacket();shield_return();saddle_fasteners();')
    }
    def probe(item):
        name,(one,two)=item
        # Distribute intersections across service stations. Unioning every
        # moving assembly first creates a huge, unnecessary CGAL solid.
        expression=one.rstrip(';')+'{union(){'+two+'}}' if name in ['lid-removal','body-removal'] else 'intersection(){union(){'+one+'}union(){'+two+'}}'
        src=work/(name+'.scad');src.write_text(preamble+'\n'+expression+'\n')
        dst=work/(name+'.stl')
        dst.unlink(missing_ok=True)  # An empty result must not leave a stale collision mesh.
        result=subprocess.run([args.openscad,'--export-format','binstl','-o',str(dst),str(src)],env=env,text=True,capture_output=True)
        (work/(name+'.log')).write_text(result.stderr)
        assert 'WARNING:' not in result.stderr and 'ERROR:' not in result.stderr,(name,result.stderr)
        assert 'Current top level object is empty' in result.stderr,(name,result.stderr)
        print('PASS complete assembly / service:',name,flush=True)
        return name,'EMPTY'
    chosen={k:v for k,v in pairs.items() if not args.probe or k in args.probe}
    assert chosen
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        probes=dict(pool.map(probe,chosen.items()))
    if args.probe:return
    # Refreshed main enclosure/lid are mechanical prototypes, not electrical
    # fabrication files. Existing shell/control surfaces are outside this
    # local entry change; inspect new slot/holes separately below.
    outputs=[]
    for name,view in [('main-enclosure','enclosure'),('main-service-cover','lid')]:
        dst=ROOT/'build/antenna-reva-print'/(name+'.stl')
        run=subprocess.run([args.openscad,'--export-format','binstl','-D','view='+json.dumps(view),'-o',str(dst),str(MODEL)],env=env,text=True,capture_output=True)
        assert run.returncode==0 and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr,run.stderr
        m=audit.mesh(dst);assert m['closed_shell_count']==1 and abs(m['bounds_mm'][2][0])<1e-5
        outputs.append({'file':str(dst.relative_to(ROOT)),**m})
    verify_body_supports(audit,c,env,args.openscad,work)
    # Local entry surfaces: through-to-lid cut rises from local Z=-1.5 to26;
    # it cannot add a downward roof. Cover fastener holes run in print +Z.
    source=(ROOT/'mechanical/antenna-entry.scad').read_text()
    assert 'slab(-17.5,80.5,7,28.5,6,8.3)' in source
    assert 'fdm_service' not in MODEL.read_text()
    fanout={'origin_mm':[-9.5,65.5,7.4],'size_mm':[14.5,7.2,6.9],'volume_mm3':14.5*7.2*6.9,
            'status':'Solid-audited shared plenum above J4 withdrawal space and below the insulating partition; actual core dressing/insulation to fit on hardware'}
    report={'CAD_PASS':True,'baseline':c['baseline'],'direct_upper_entry':True,'external_splice_box':False,
            'nominal_routing':routing(c)[2],'maximum_OD_routing':bends,'actual_jacket_length_mm':sum(math.dist(p,q) for p,q in zip(nominal,nominal[1:])),
            'splice_PCB_reserved_mm':c['splice_PCB_reserve_mm'],'stripped_end_reserve':'Two full-jacket-size 6.5mm envelopes, Y65.5..70, plus separate fan-out plenum',
            'fanout_plenum':fanout,'partition_top_mm':15.7,'J9_component_lower_z_mm':16.7,'partition_J9_clearance_mm':1.0,
            'maximum_OD_J4_jacket_clearance_mm':bends['jacket_stripping_stations_mm'][0][2]-3.25-6.84,
            'J4_service_withdrawal_mm':7,'J4_service_status':'DESIGN ASSUMPTION; qualify purchased mating connector engagement; not manufacturer travel',
            'front_lid_service':'Support body, remove four fork parts, release two accessible A2 stainless M3 cartridge screws, retain cartridge/cables, then withdraw front lid 25mm along -X',
            'enclosure_removal':'After unplugging J4 and any crossing harnesses (J9/whip may stay with body) and removing four fork parts, move body +X30mm through the open slot; cable/card stay fixed; no jacket flex required',
            'service_path_sampling_mm':1,'swept_checks':'Native solid positions at 1mm increments; analytic clear aperture and open slot; final real harness/fastener fit still required',
            'body_roll_control_ergonomics':'UNCHANGED','entry_new_support_features':'NONE: open-to-service-face cut; vertical cover holes; new plastic parts separately facet-audited',
            'slicer_validation':'PENDING; no compatible slicer installed','solid_intersections':probes,'main_body_exports':outputs,
            'body_support_evidence':'print-support-comparison.json',
            'cell_whip_evidence':'assembly-bounds.json',
            'retained_saddle_hardware_in_body_motion':True,
            'saddle_clearance_correction':saddle_clearance(c),
            'unmeasured':'Actual cable/article tolerances, tie grip and PVC compression, stripped core dressing, splice PCB implementation, print/shrink/adhesive, service plug engagement and RF'}
    dest=ROOT/'docs/validation/antenna-enclosure-entry';dest.mkdir(parents=True,exist_ok=True)
    report.update(validation_evidence(work,probes))
    (dest/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS all direct-entry CAD checks. Slicing, actual cable/fasteners and physical assembly remain unmeasured.',flush=True)


if __name__=='__main__':main()
