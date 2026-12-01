#!/usr/bin/env python3
"""Generate only the reviewed PJ-324M0 footprint and conservative STEP envelope.

XKB X-PJ-324M0 A1 (2024-09-10), top-view datums in millimetres.
Electrical identities are the user's manufacturer/contact verification, not
inferred from the unlabelled contact sketches. No existing board is saved.
"""
import importlib.util
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'Jack_3.5mm_XKB_PJ-324M0_Threaded'
PINS = {'1': (1.7, .3, 1.0, 2.0), '2': (9.6, -5.2, 2.0, 1.0),
        '3': (8.6, -2.6, 2.0, 1.0), '4': (13, 4.1, 1.0, 2.0),
        '5': (4.2, 4.6, 2.0, 1.0)}


def ring_x(start, end, outer, inner, z=3, n=72):
    points = [(x, r*math.cos(a*2*math.pi/n), z+r*math.sin(a*2*math.pi/n))
              for x in (start, end) for r in (outer, inner) for a in range(n)]
    faces = []
    for i in range(n):
        j = (i+1) % n
        faces += [(i, j, 2*n+j, 2*n+i), (n+j, n+i, 3*n+i, 3*n+j),
                  (j, i, n+i, n+j), (2*n+i, 2*n+j, 3*n+j, 3*n+i)]
    return points, faces


def main():
    footprint = f'''(footprint "{NAME}"
 (version 20260206) (generator "pcbnew") (layer "F.Cu")
 (descr "XKB PJ-324M0; X-PJ-324M0 A1. Origin: body front / barrel axis. Pin1 RING+bushing,2 SLEEVE,3 SLEEVE_NC,4 TIP_NC,5 TIP. Slots enlarged from rectangular lead sections for assembly.")
 (tags "audio TRS threaded M6 manual through-hole")
 (property "Reference" "REF**" (at 8 -7.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness .15))))
 (property "Value" "PJ-324M0" (at 7 7.5) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
 (attr through_hole)
 (fp_rect (start 0 -5.75) (end 14.2 5.75) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))
 (fp_rect (start -3.55 -3) (end 0 3) (stroke (width .1) (type solid)) (fill none) (layer "F.Fab"))
 (fp_rect (start -.25 -6.35) (end 14.45 6) (stroke (width .05) (type solid)) (fill none) (layer "F.CrtYd"))
 (fp_line (start 1.1 -5.87) (end 8.05 -5.87) (stroke (width .12) (type solid)) (layer "F.SilkS"))
 (fp_line (start 11.15 -5.87) (end 14.32 -5.87) (stroke (width .12) (type solid)) (layer "F.SilkS"))
 (fp_line (start 14.32 -5.87) (end 14.32 3) (stroke (width .12) (type solid)) (layer "F.SilkS"))
 (fp_text user "PLUG <" (at 7 0) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))
'''
    for pin, (x, y, dx, dy) in PINS.items():
        footprint += f' (pad "{pin}" thru_hole oval (at {x} {y}) (size {dx+.6} {dy+.6}) (drill oval {dx} {dy}) (layers "*.Cu" "*.Mask") (remove_unused_layers no))\n'
    footprint += ' (model "${KIPRJMOD}/ardf80-ng.3dshapes/Jack_XKB_PJ324M0_Envelope.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    (ROOT/'hardware/kicad/ardf80-ng.pretty'/f'{NAME}.kicad_mod').write_text(footprint)
    spec = importlib.util.spec_from_file_location('envelope', ROOT/'scripts/generate-m6-models.py')
    envelope = importlib.util.module_from_spec(spec); spec.loader.exec_module(envelope)
    solids = [envelope.box((0,-5.75,0),(14.2,5.75,6.45)), ring_x(-3.55,0,3,1.8)]
    # Leads follow the XKB rectangular terminal sections; +modelY = -padY.
    for pin,(x,y,_,_) in PINS.items():
        dx,dy = ((.8,1.5) if pin in ('1','4') else (1.5,.8) if pin=='5' else (1.5,.6))
        solids.append(envelope.box((x-dx/2,-y-dy/2,-3),(x+dx/2,-y+dy/2,0)))
    # Nut is enclosure hardware, deliberately not part of the PCB STEP model.
    # The assembly SCAD uses a conservative <=10mm OD, <=2mm thickness.
    envelope.step('Jack_XKB_PJ324M0_Envelope', solids)


if __name__ == '__main__':
    main()
