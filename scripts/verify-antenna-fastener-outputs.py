#!/usr/bin/env python3
"""Export locally corrected native forks and compare inherited support footprints.

The carrier/cassette/saddle support-free print audit is separate. This check
covers the existing fork geometry, including its inherited steep surfaces.
"""
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess

from antenna_fdm import published_revision, load

ROOT=Path(__file__).resolve().parents[1]


def support_footprint(audit,path):
    polygons=[]
    for tri in audit.triangles(path):
        p,q,r=tri;u=[q[k]-p[k] for k in range(3)];v=[r[k]-p[k] for k in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        magnitude=math.sqrt(sum(x*x for x in n))
        if n[2]>=-1e-10 or max(t[2] for t in tri)<1e-5:continue
        angle=math.degrees(math.asin(min(1,-n[2]/magnitude)))
        altitude=magnitude/max(math.dist(a,b) for a,b in [(p,q),(q,r),(r,p)])
        if angle<=45.01 or altitude<.0001:continue
        polygons.append('polygon('+json.dumps([list(t[:2]) for t in tri])+');')
    return 'union(){'+''.join(polygons)+'}'


def main():
    c=load();spec=importlib.util.spec_from_file_location('audit',ROOT/'scripts/verify-antenna-build-view.py')
    audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
    source=(ROOT/'mechanical/receiver-envelope.scad').read_text()
    prior=subprocess.check_output(['git','show',published_revision(c['baseline'])+':mechanical/receiver-envelope.scad'],cwd=ROOT).decode()
    before,after=audit.modules(prior),audit.modules(source)
    for name in ['roll_body','slab','along_x']:assert before[name]==after[name]
    work=ROOT/'build/antenna-fasteners';work.mkdir(parents=True,exist_ok=True)
    out=ROOT/'build/antenna-reva-print';out.mkdir(parents=True,exist_ok=True)
    executable=shutil.which('openscad') or 'openscad'
    env=dict(os.environ,QT_QPA_PLATFORM='offscreen')
    preamble=f'include <{ROOT}/mechanical/m6-parameters.scad>\n$fn=72;body_roll_deg=-90;body_axis_z=(rear_z+front_z)/2;\n'
    helpers='\n'.join(after[n] for n in ['roll_body','slab','along_x'])+'\n'
    def export(name,solid,dest=None,empty=False):
        src=work/(name+'.scad');src.write_text(preamble+helpers+solid+'\n')
        dest=dest or work/(name+'.stl');dest.unlink(missing_ok=True)
        r=subprocess.run([executable,'--export-format','binstl','-o',str(dest),str(src)],env=env,text=True,capture_output=True)
        (work/(name+'.log')).write_text(r.stderr)
        assert 'WARNING:' not in r.stderr and 'ERROR:' not in r.stderr,r.stderr
        if empty:assert 'Current top level object is empty' in r.stderr,r.stderr
        else:assert r.returncode==0,r.stderr
        return dest
    # Both assemblies translated so the lowest native face is Z0. This
    # comparison does not invent a new print orientation or qualify forks
    # with inherited steep faces as support-free.
    old=export('forks-before',before['struts']+'\ntranslate([0,0,18])struts();')
    new=export('forks-current',after['struts']+'\ntranslate([0,0,18])struts();')
    footprint='linear_extrude(height=1)difference(){'+support_footprint(audit,new)+'offset(delta=.01)'+support_footprint(audit,old)+'}'
    export('fork-support-footprint-difference',footprint,empty=True)
    outputs=[]
    for s in [-1,1]:
        for t in [-1,1]:
            name=f'fork-{s:+d}-{t:+d}-native'
            selected=after['struts'].replace('for(s=[-1,1],t=[-1,1])',f'for(s=[{s}],t=[{t}])')
            dest=export(name,selected+'\nstruts();',out/(name+'.stl'))
            m=audit.mesh(dest);assert m['closed_shell_count']==1
            outputs.append({'file':str(dest.relative_to(ROOT)),**m})
            print('PASS local M3 fork mesh:',name,flush=True)
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    report={'CAD_PASS':True,'baseline':c['baseline'],'new_fork_support_footprint':False,
            'method':'Native difference of XY projections of all above-bed downward facets >45.01deg; current footprint contained in baseline with0.01mm float allowance. Existing fork steep surfaces remain inherited; no new support locations, no slicer qualification.',
            'carrier_and_entry_support_free_evidence':'../antenna-fdm/validation.json',
            'body_pocket_support_evidence':'print-support-comparison.json',
            'local_fork_change':'D9.4 underside nut/tool spotfaces terminating at existing Z-3 pad underside; arm profiles, all mounting axes and Z3 mating faces retained',
            'body_nut_pockets':'Standard M3 full nuts recessed1.0 into body inner walls,1.5 wall remaining;45deg pocket roofs; external2.5mm screw drive accessible',
            'assembly_mesh_before_sha256':digest(old),'assembly_mesh_current_sha256':digest(new),
            'model_sha256':digest(ROOT/'mechanical/receiver-envelope.scad'),
            'footprint_probe_sha256':digest(work/'fork-support-footprint-difference.scad'),
            'footprint_log_sha256':digest(work/'fork-support-footprint-difference.log'),
            'native_fork_outputs':outputs}
    dest=ROOT/'docs/validation/antenna-enclosure-entry/fastener-outputs.json'
    dest.write_text(json.dumps(report,indent=2)+'\n')
    print('PASS no added native fork support footprint; four fork outputs refreshed.',flush=True)


if __name__=='__main__':main()
