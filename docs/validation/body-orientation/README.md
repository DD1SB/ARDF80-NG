# Rev-A body orientation and winding-exit review

The body roll and control positions below remain current. The individual-wire Ø5.6 port, 110° lead exit and external-route checks are historical and are superseded by the [direct LiYY enclosure-entry review](../antenna-enclosure-entry/README.md).

This mechanical correction follows electrical fabrication release `2b8505129a79ad33fd0c54518243f75789cc4927`. It changes the assembly orientation, insulating attachment forks and winding exit representation. Native PCB, schematic, routing, footprints, BOM, fabrication outputs and reference material remain byte-for-byte unchanged. Historical M6/M7C reports describe the earlier orientation.

**CONFIRMED BY CAD:** the entire electronics/body group rolls −90° around Y through `(0,0,9.5)` mm. Local `(x,y,z)` maps to `(9.5−z,y,9.5+x)`; there is no in-plane Z rotation. The body centre and long axis stay fixed. Its intrinsic47×168×33 mm dimensions give a33×168×47 mm assembly envelope. RV1/RV3 shaft axes are+Z at `(−3,52,29.5)` / `(−3,26,29.5)` mm body-front centres. V/R remains−X, USB+Z and headphones−Z. The battery, PCB, component positions, cover access holes and openings share the same rigid transform.

The old opening on the rolled opposite side caused a58.16 mm straight external span. The new cover port near J4 is local `(−5.73,79,26)` / world `(−16.5,79,3.77)` mm. Seven separately identified insulated leads fan through this Ø5.6 mm chamfered opening to the unchanged110° frame comb. The loop winding paths and6 mm shield gap at90° are unchanged. The insulating sleeve gains one small bore for the sole J4.7 shield-return wire; the copper foil gains no new gap or return.

| Nominal check | Result |
| --- | --- |
| Maximum external straight span |34.36 mm |
| Maximum external routed length |35.16 mm |
| External length plus3 mm service reserve |38.16 mm; original55 mm allowance retained |
| Complete winding-pair path plus reserve |≤54.38 mm; includes wiring inside the body |
| Complete single shield-return path plus reserve |57.13 mm; longer internal path, external allowance unchanged |
| Bend radius |≥2.5 mm |
| Cover upper edge web including chamfer |1.7 mm |
| Opening clearance around each nominal wire |≥0.3 mm radially |
| Conductor separation |No centreline intersections; nominal Ø0.6 mm jackets have about0.04 mm minimum gap |
| Body/knob projected clearance to loop inner radius |18.40 /41.83 mm |
| USB/headphone plug projected clearance |30.55 /23.15 mm |
| E-whip clearance above frame thickness |11.75 mm |

`review.json` contains exact lengths, all seven conductor identities/endpoints, pair-separation results, source hashes, reference hashes and freeze checks. The ten OpenSCAD intersection logs verify fork/plug/tools, fork/body interior, fork/cable clearance, frame/cables, winding grooves/cables, sleeve/cables, alignment/cables, battery/cables, V/R-button/cables and battery-lift/forks. The cable clearance volumes include0.5 mm radial margin around nominal wires. Own winding-end joints are omitted from the winding-groove intersection check within a0.7 mm radius; actual neighbouring winding geometry remains checked.

The fork body tabs follow the roll while frame attachment points stay fixed. Their bridges pass outside the case; the lower+Z bridge doglegs toward Y−54 mm to clear USB insertion. All frame grooves, splices, windings, loop foil and electrical geometry retain the release definitions. No additional metal attachment or loop-shield return is introduced.

[Normal view](normal.png) shows physical parts and winding leads with the existing open service cover. [Open-side GUI view](normal-open-side.png) also exposes PCB/cell. [Debug view](debug.png) adds plug clearances, battery service volume, cable margins and screwdriver guides. The four independent flags default false: `show_clearances`, `show_service_access`, `show_cable_envelopes`, `show_alignment_guides`. They do not control physical-part visibility. `show_access` remains a legacy plug/tool shortcut, also false. `render-review.json` records image validation, renderer warnings and image hashes.

Reproduce the geometry/freeze checks:

```sh
python3 scripts/verify-body-orientation.py --openscad openscad
```

Regenerate only mechanical lead coordinates after an intentional exit-parameter change with `--update-paths`. Review renders use:

```sh
openscad --render --autocenter --viewall \
  --camera 0,0,0,65,0,135,1100 --projection o --imgsize 1920,1080 \
  -o docs/validation/body-orientation/normal.png mechanical/receiver-envelope.scad
openscad --render --autocenter --viewall \
  --camera 0,0,0,65,0,135,1100 --projection o --imgsize 1920,1080 \
  -D show_clearances=true -D show_service_access=true \
  -D show_cable_envelopes=true -D show_alignment_guides=true \
  -o docs/validation/body-orientation/debug.png mechanical/receiver-envelope.scad
```

Both full-assembly CGAL renders completed successfully and reported that the combined object may not be a valid2-manifold. The assembly represents contacting/separate parts and overlapping debug volumes; this is an inspection render, not a printable assembly STL. All ten clearance checks returned empty intersections without geometry warnings. Export/qualify individual printed parts separately.

**DESIGN ASSUMPTIONS:** wire diameter, bend radius, service reserve, FDM tolerances and component body envelopes. **TO BE VERIFIED ON PHYSICAL PROTOTYPE:** cover/strain-restraint details, actual wire dressing and insulation, plugs, fasteners, fork stiffness, battery servicing, same-hand control reach, rotated grip comfort and RF/enclosure effects. Disconnect J4 for cover removal and retain winding labels/dots. The electrically frozen Rev-A remains a prototype requiring hardware validation.
