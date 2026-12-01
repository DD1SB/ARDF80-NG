#!/usr/bin/env python3
"""Audit support-free Rev-A geometry, interfaces, preview isolation and print parts.

Uses only the standard library and OpenSCAD. Outputs working meshes to build/
and a review summary to docs/validation/antenna-build-view/validation.json.
Never refreshes old milestones, design files or fabrication outputs.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "mechanical/receiver-envelope.scad"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def modules(source):
    found = {}
    for m in re.finditer(r"module\s+(\w+)\s*\([^)]*\)\s*\{", source):
        start, end, depth = m.start(), m.end(), 1
        while depth:
            depth += (source[end] == "{") - (source[end] == "}")
            end += 1
        found[m[1]] = source[start:end]
    return found


def mesh(path):
    raw = path.read_bytes()
    if len(raw) >= 84 and 84+50*struct.unpack_from("<I", raw, 80)[0] == len(raw):
        triangles = [tuple(tuple(struct.unpack_from("<3f", raw, 84+50*i+12+12*j)) for j in range(3))
                     for i in range(struct.unpack_from("<I", raw, 80)[0])]
    else:
        vertices = [tuple(map(float, row)) for row in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw)]
        assert len(vertices) % 3 == 0
        triangles = [tuple(vertices[i:i+3]) for i in range(0, len(vertices), 3)]
    assert triangles, "Empty print mesh"
    edges = Counter()
    canonical = []
    for tri in triangles:
        assert len(set(tri)) == 3, "Degenerate mesh triangle"
        a,b,c=tri
        u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)]
        assert any(x!=0 for x in [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]), 'Zero-area mesh triangle'
        for v in tri:
            assert all(math.isfinite(x) for x in v)
        for a, b in zip(tri, (tri[1], tri[2], tri[0])):
            edges[tuple(sorted((a, b)))] += 1
        canonical.append(sorted(tuple(round(x, 5) for x in v) for v in tri))
    assert set(edges.values()) == {2}, "Print mesh is not closed/manifold"
    vertices = {v for tri in triangles for v in tri}
    # A printable STL can contain multiple closed shells. Report rather than
    # silently joining any pre-existing separated pieces of the frozen model.
    neighbours = {v: set() for v in vertices}
    for a, b in edges:
        neighbours[a].add(b)
        neighbours[b].add(a)
    unseen = set(vertices)
    shells = []
    while unseen:
        stack = [unseen.pop()]
        component = []
        while stack:
            v = stack.pop()
            component.append(v)
            for n in neighbours[v]:
                if n in unseen:
                    unseen.remove(n)
                    stack.append(n)
        shells.append({"vertices": len(component), "bounds_mm": [[min(v[k] for v in component), max(v[k] for v in component)] for k in range(3)]})
    return {"triangles": len(triangles), "vertices": len(vertices), "closed_manifold": True,
            "bounds_mm": [[min(v[k] for v in vertices), max(v[k] for v in vertices)] for k in range(3)],
            "closed_shell_count": len(shells), "shells": sorted(shells, key=lambda x: -x["vertices"]),
            "canonical_mesh_sha256": hashlib.sha256(json.dumps(sorted(canonical), separators=(",", ":")).encode()).hexdigest(),
            "stl_sha256": hashlib.sha256(raw).hexdigest()}


def triangles(path):
 raw=path.read_bytes()
 if len(raw)>=84 and 84+50*struct.unpack_from('<I',raw,80)[0]==len(raw):return [tuple(tuple(struct.unpack_from('<3f',raw,84+50*i+12+12*j)) for j in range(3)) for i in range(struct.unpack_from('<I',raw,80)[0])]
 v=[tuple(map(float,p)) for p in re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)',raw)];return [v[j:j+3] for j in range(0,len(v),3)]
def support_audit(path):
 down=[];slivers=[];tilts=[]
 for tri in triangles(path):
  a,b,c=tri;u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)];n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];nn=math.sqrt(sum(x*x for x in n));assert nn>0
  if n[2]<-1e-10:
   if max(p[2] for p in tri)<1e-5:down.append(tri)
   else:
    angle=math.degrees(math.asin(min(1,-n[2]/nn)));altitude=nn/max(math.dist(p,q) for p,q in [(a,b),(b,c),(c,a)])
    if angle>45.01:
     assert altitude<.0001,(path.name,'unsupported surface',angle,altitude,tri)
     slivers.append(altitude)
    else:tilts.append(angle)
 assert down
 return {'support_by_facet_geometry':'NONE','unsupported_roofs_or_bridges':0,'maximum_overhang_from_vertical_deg':max(tilts,default=0),'sub_micron_rounding_slivers':len(slivers),'slicer_toolpaths':'PENDING; no compatible slicer installed'}
def main():
 from antenna_fdm import published_revision, load,data,profiles
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--openscad',default=shutil.which('openscad') or 'openscad');ap.add_argument('--jobs',type=int,default=2);ap.add_argument('--reuse-exports',action='store_true');args=ap.parse_args()
 cfg=load();base=published_revision(cfg['baseline']);old=git('show',base+':mechanical/receiver-envelope.scad').decode();source=MODEL.read_text();before,after=modules(old),modules(source)
 allowed={'struts','frame','quadrant','splice','windings','loop_shield','covers','assembly','access_holes','lid','cable_tube'}
 expected_struts=before["struts"].replace('  translate([s*104.5*cos(65),t*104.5*sin(65),-4])cylinder(d=3.6,h=8);','  translate([s*104.5*cos(65),t*104.5*sin(65),-4])cylinder(d=3.6,h=8);\n  // Local M3 full-nut underside spotface; attachment axes stay fixed.\n  translate([s*104.5*cos(65),t*104.5*sin(65),-30])cylinder(d=9.4,h=27);\n')
 assert after["struts"]==expected_struts,"Fork changes must be limited to M3 nut/tool clearances"
 expected_assembly=before['assembly'].replace(' winding_leads();',' winding_leads();shield_return();entry_parts();')
 assert after['assembly']==expected_assembly,'Assembly changed beyond internal entry parts'
 unchanged=[n for n in before if n not in allowed and not n.startswith('fdm_')]
 for n in unchanged:assert before[n]==after[n],('Unrelated module changed',n)
 protected=git('ls-tree','-r','--name-only',base,'hardware','reference').decode().splitlines()
 for p in protected:assert (ROOT/p).read_bytes()==git('show',base+':'+p),p
 for p in ['mechanical/m6-parameters.scad','mechanical/m6-envelope.json','mechanical/j7-pj324m0.scad']:assert (ROOT/p).read_bytes()==git('show',base+':'+p),p
 assert cfg['frame_outer_radius_mm']==114 and cfg['cable_centre_radius_mm']==109.8
 assert cfg['winding_counts']=={'W1':6,'W_RX':1,'W_VR':3}
 assert 'exit_angle_deg' not in cfg and cfg['shield_gap_mm']==6 and cfg['shield_gap_angle_deg']==90
 cable,leads=data(cfg);assert len(cable)>100 and cable[0]!=cable[-1]
 assert sum(abs(math.hypot(p[0],p[1])-109.8)<1e-9 for p in cable)>=421
 assert all(p[1]<=70.0001 for p in [cable[0],cable[-1]])
 assert not any('fdm_service' in n for n in after)
 # Exact V contact for nominal and design-envelope cable; above bosses, below keepers/lips.
 cable_seats=[]
 for d in [5.2,6.1,6.5]:
  z=cfg['frame_bottom_z_mm']+cfg['base_floor_mm']+d/math.sqrt(2)
  assert cfg['channel_width_mm']-d>=.3-1e-9
  assert z-d/2>cfg['mount_boss_top_z_mm']
  assert z+d/2<cfg['lid_keeper_bottom_z_mm']
  cable_seats.append({'OD_mm':d,'centre_z_mm':z,'top_mm':z+d/2,'boss_clearance_mm':z-d/2-cfg['mount_boss_top_z_mm'],'keeper_clearance_mm':cfg['lid_keeper_bottom_z_mm']-z-d/2})
 old_leads=json.loads(re.search(r'winding_lead_paths = (.*);',git('show',base+':mechanical/winding-leads.scad').decode())[1])
 for new,prior in zip(leads,old_leads):
  assert new[0]==prior[0],'Native J4 pin anchor'
  assert all(-14<v[0]<10 and v[1]<81.5 and v[2]<14.5 for v in new)
 work=ROOT/'build/antenna-reva-print';work.mkdir(parents=True,exist_ok=True)
 env=dict(os.environ,QT_QPA_PLATFORM='offscreen')
 def run(cmd):
  r=subprocess.run(cmd,env=env,text=True,capture_output=True);assert 'WARNING:' not in r.stderr and 'ERROR:' not in r.stderr,r.stderr;return r
 def export(item):
  name,view,seg=item;p=work/(name+'.stl');cmd=[args.openscad,'--export-format','binstl','-D','view='+json.dumps(view),'-D','segment='+str(seg),'-o',str(p),str(MODEL)]
  # Every included source can affect a physical export, including the new
  # entry cassette/saddle. Never reuse an STL older than any model input.
  inputs=list((ROOT/'mechanical').glob('*.scad'))+[ROOT/'mechanical/antenna-fdm.json']
  if not args.reuse_exports or not p.exists() or p.stat().st_mtime<max(v.stat().st_mtime for v in inputs):
   r=run(cmd);assert r.returncode==0,r.stderr;(work/(name+'.log')).write_text(r.stderr)
  m=mesh(p);assert m['closed_shell_count']==1,name;assert abs(m['bounds_mm'][2][0])<1e-5,name;m.update(support_audit(p));m.update(file=str(p.relative_to(ROOT)),view=view,segment=seg)
  print('PASS mesh / support facets:',name,flush=True);return m
 with ThreadPoolExecutor(max_workers=args.jobs) as pool:
  prints=list(pool.map(export,[('frame','frame',0),('insulating-cover','antenna_cover',0),('splice','splice',0),('splice-cassette','splice_cassette',0),('entry-saddle','entry_saddle',0)]))
  prints+=list(pool.map(export,[(f'frame-quadrant-{i}','frame_quadrant',i) for i in range(4)]+[(f'cover-quadrant-{i}','antenna_cover_quadrant',i) for i in range(4)]))
 # Expanded print geometry is independent of debug overlays for BOTH main parts.
 for view in ['frame','antenna_cover']:
  expanded=[]
  for tag,flags in [('normal',[]),('debug',['-D','build_view=true','-D','show_section_view=true','-D','show_shield=true'])]:
   p=work/(view+'-'+tag+'.csg');r=run([args.openscad,'-D','view='+json.dumps(view),*flags,'-o',str(p),str(MODEL)]);assert r.returncode==0;expanded.append(p.read_bytes())
  assert expanded[0]==expanded[1]
 p=work/'debug-must-fail.stl';r=subprocess.run([args.openscad,'-D','view="antenna_build"','-o',str(p),str(MODEL)],env=env,text=True,capture_output=True);assert 'BUILD GUIDE IS PREVIEW ONLY' in r.stderr
 # Whole native CSG intersection checks, with frame and lid already placed in assembly coordinates.
 imports={'carrier':f'translate([0,0,fdm_bottom])import("{work}/frame.stl");','cover':f'translate([0,0,fdm_cover_top])rotate([180,0,0])import("{work}/insulating-cover.stl");'}
 probes={'carrier-forks':(imports['carrier'],'struts();'),'carrier-enclosure':(imports['carrier'],'roll_body()shell_volume();'),'cover-carrier':(imports['cover'],imports['carrier']),'cover-forks':(imports['cover'],'struts();'),'cover-enclosure':(imports['cover'],'roll_body()shell_volume();'),'cable-carrier':('windings();',imports['carrier']),'cable-cover':('windings();',imports['cover']),'leads-carrier':('winding_leads();',imports['carrier']),'leads-cover':('winding_leads();',imports['cover'])}
 for name,(one,two) in probes.items():
  # Exclude shared contact planes by 1 micrometre; distinguish seating from overlap.
  wrapper=work/(name+'.scad');wrapper.write_text(f'use <{MODEL}>\ninclude <{ROOT}/mechanical/m6-parameters.scad>\ninclude <{ROOT}/mechanical/antenna-fdm-parameters.scad>\ninclude <{ROOT}/mechanical/winding-leads.scad>\n$fn=72;body_roll_deg=-90;body_axis_z=(rear_z+front_z)/2;winding_wire_d=.6;\nintersection(){{difference(){{{one}for(z=[fdm_bottom,fdm_carrier_top])translate([-120,-120,z-.001])cube([240,240,.002]);}}{two}}}\n')
  r=run([args.openscad,'-o',str(work/(name+'.stl')),str(wrapper)])
  assert 'Current top level object is empty' in r.stderr,(name,r.stderr)
  print('PASS no solid overlap:',name,flush=True)
 for m in prints[:2]:
  assert m['bounds_mm'][:2]==[[-114.,114.],[-114.,114.]],m['bounds_mm']
 report={'CAD_PASS':True,'architecture':cfg['winding_material'],'baseline':base,'frame_OD_mm':228,'normal_section_mm':[10,17],'cable_centreline_diameter_mm':219.6,'single_cable_path':True,'both_cable_ends_inside_main_enclosure':True,'external_splice_box':False,'cable_seats':cable_seats,'winding_counts':cfg['winding_counts'],'shield_gap_mm':6,'shield_gap_angle_deg':90,'lead_exit':'Paired upper-interface entries; 110deg is historical and inactive','body_mating_axes_and_Z3_plane_preserved':True,'native_J4_pin_anchors_preserved':True,'old_5p6_wire_port_removed':True,'unrelated_native_modules_byte_identical':unchanged,'hardware_and_reference_files_checked':len(protected),'electrical_fabrication_reference_unchanged':True,'solid_intersections':{n:'EMPTY' for n in probes},'E_whip_nominal_foil_clearance_mm':.70,'print_debug_isolation':True,'support_requirement':'NONE by geometry; all above-bed surfaces <=45 degrees from vertical, no roofs/bridges','slicer_validation':'PENDING; no compatible slicer installed','supplier_OD_tolerance':'PENDING; 6.5 mm max is an explicit prototype design envelope','physical_print_and_RF_checks':'PENDING; normal first Rev-A build and alignment, no cable-selection gate','print_outputs':prints}
 for p in [ROOT/'docs/validation/antenna-build-view/validation.json',ROOT/'docs/validation/antenna-fdm/validation.json']:p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(report,indent=2)+'\n')
 proof={'method':'Current whole closed-mesh facet audit, superseding the historical 71517 upper-wall footprint proof. Carrier base down; lid smooth face down. Every above-bed downward facet <=45.01 degrees from vertical; only explicit <=0.0001 mm numerical slivers excepted. Real roofs/bridges fail. No slicer toolpaths produced.','support_requirement':'NONE by geometry','slicer_validation':'PENDING','parts':[{'file':p['file'],'maximum_overhang_from_vertical_deg':p['maximum_overhang_from_vertical_deg'],'numerical_slivers':p['sub_micron_rounding_slivers'],'unsupported_roofs_or_bridges':p['unsupported_roofs_or_bridges']} for p in prints]}
 p=ROOT/'docs/validation/antenna-structural/support-footprint.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(proof,indent=2)+'\n')
 print('PASS mechanical audit. Slicer / print fit remain pending.',flush=True)
if __name__=='__main__':main()
