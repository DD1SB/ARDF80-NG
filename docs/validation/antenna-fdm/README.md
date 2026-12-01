# Selected Rev-A LiYY hoop: support-free geometry evidence

**CAD checks passed only when [validation.json](validation.json) reports `CAD_PASS: true`.** Selected material is **LiYY 10 × 0.14 mm², unshielded**. Slicer toolpaths and physical qualification remain pending; no compatible QIDI/Orca/Prusa/Cura/Slic3r executable is installed. The section drawings below are actual STL geometry, not slicer screenshots or G-code.

![OLD and NEW at the same scale](old-new-section.png)

The original10×18 section had side-facing circular grooves, a C-section relief and continuous upper flange. Its roofs and flange underside projected above empty air when printed flat. The old section from `3e1b513d62bcdc0319e47f95513b81631adca82c` is retained in [old-cross-section.png](old-cross-section.png). Watertightness alone did not establish printable surfaces.

The active model is a narrow/deep **10 × 17 hoop**:15-high open carrier plus 2-high separately printed lid. A 1.6 floor and 45° V cradle grow from a flat bed-contact base; two 0.8 lower chamfers transition into vertical walls. The **single6.8-wide channel** is open to the top, V depth 3.4, with no printed roof. The outer wall 0.8 is geometrically constrained by fixedOD228/centreline219.6; the inner wall 2.4, lid 2 and 1.2 × 2 bond lips add structure. Print the carrier base down and lid foil face down so all lips/keepers grow upward. [Structural review](../../ANTENNA_REVA_STRUCTURAL.md).

Cable centreline **Ø219.6**, jacket nominal 6.1, maximum fit 6.5 **DESIGN ASSUMPTION**, not supplier tolerance. LAPP 0028210,10 × 0.14, is actually5.2 nominal; exact procurement article remains TBD. Measure the supplied cable and printed fit before bonding. One physical pass yields6/1/3 electrical turns via sevenB→A series links, preserving relative polarity. [Construction/splice guide](../../ANTENNA_REVA.md), [geometry and lead lengths](geometry.json).

Full carrier and full lid each have actual **X/Y −114..114 mm** bounds, including all local features:228×228,26 per side on a centred280 bed before brim/skirt. Exported printZ heights are15.0/7.35 respectively. Quarter outputs remain fallback at45/135/225/315 planes with qualified adhesive joints/curved lap strips. Full rings are preferred. Exports are local under ignored `build/antenna-reva-print/`, outside electrical fabrication.

| Actual exported-STL section | Height above bed, mm | Inspect |
| --- | ---: | --- |
| [Carrier first](layer-first.png), [SVG](layer-first.svg) |0.10| Full bed contact, bosses and mounting holes |
| [Lower](layer-lower.png), [SVG](layer-lower.svg) |0.60|45° lower expansions; no underside concavity |
| [Service/floor](layer-tray-floor.png), [SVG](layer-tray-floor.svg) |2.10| Open upper cable mouths and low V-floor region |
| [Cradle](layer-grooves.png), [SVG](layer-grooves.svg) |4.00| **One** widening V void, not ten grooves; mounting transitions |
| [Half](layer-half.png), [SVG](layer-half.svg) |7.50| Vertical open walls and integrated gussets |
| [Upper](layer-upper.png), [SVG](layer-upper.svg) |14.95| No channel roof; paired upper cable mouths and walls |
| [Lid first](layer-cover-first.png), [SVG](layer-cover-first.svg) |0.10| Smooth foil face on bed; bevel grows from it |
| [Lid lips](layer-cover-lips.png), [SVG](layer-cover-lips.svg) |2.10| Supported overlap lips/keepers |
| [Lid upper](layer-cover-upper.png), [SVG](layer-cover-upper.svg) |7.30| Four keeper tops, no long bridge |

The historical filename `layer-grooves` is retained for links; it now depicts the single cable cradle. [Section index](layer-sections.json).

The auditor checks every real STL triangle: downward faces at Z0 are bed contact; above-bed unsupported slope must be≤45° from vertical. Real roofs/bridges and degenerate triangles fail. Explicit submicron round-off slivers, if present, are recorded separately with a maximum allowed facet altitude of 0.0001 mm; this is not allowance for a printable overhang. Binary STL avoids misleading six-significant-digit ASCII rounding. All current full/quarter/lap/cartridge/saddle exports are closed single-shell meshes with no support-dependent functional surface.

Native solid-intersection checks verify empty carrier/fork/body, lid/carrier/fork/body, jacket/carrier/lid and grouped-lead/carrier/lid overlaps. They exclude±0.001 around the intentionalZ3 andZ18 contact planes, to distinguish seating from material overlap. Native controls/PCB, fork arms and mounting axes, electrical/fabrication/reference files, body parameters and J4 anchors remain unchanged. Local fork nut/tool spotfaces and inner body-wall nut pockets adapt the existing joints to standard M3 hardware. Upper enclosure slot/service-cover fastening are authorized mechanical changes; see [complete direct-entry/service checks](../antenna-enclosure-entry/README.md). The cable-fit calculation checks nominal and maximum assumed jacket seating/crown below the keepers. The shield remains6 mm gapped at 90°, sole J4.7, paired upper main-enclosure entry. Print modes are independent of debug overlays.

**Support material: NONE by geometric design. SLICER VALIDATION PENDING.** Before printing, slice both full STLs in the actual QIDI Q2/0.4 mm/PETG profile with support disabled. Review the layers above plus the local lead exit. Confirm zero support paths, continuous two-extrusion outer walls, no missing/fused features, no unsupported circumferential lines, usable cradle and tie slots, continuous structural perimeters and lid seating surfaces. Save real layer screenshots/profile evidence when that tooling is available. CAD facet/section checks do not establish actual extrusion width, PETG adhesion or dimensional accuracy.

**Physical checks:** suppliedOD, channel/lip fit, lid keeper clearance, standard A2 M3 heads and full nuts, foil/whip clearance under flex, bond shear/peel/creep, whole-ring flatness and handling stiffness. Record normal first-Rev-A L/Q/resonance, coupling/CT1 coverage and RV4/V/R behaviour; cable choice is not a separate pre-production laboratory gate.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/verify-antenna-entry.py --jobs 2
python3 scripts/review-antenna-structure.py --verify-exports
python3 scripts/draw-antenna-fdm.py
python3 scripts/render-antenna-build-view.py --jobs 2
```

Sources: [FDM constraints](../../../mechanical/antenna-fdm.json), [native model](../../../mechanical/receiver-envelope.scad), [generated profiles/path](../../../mechanical/antenna-fdm-parameters.scad), [build views](../antenna-build-view/README.md). The rejected 19.1 × 3.2 plate and historical 71517 CuL carrier/lid remain Git history, not active frame variants. No antenna STEP exporter is available; SCAD/STLs are the supplied mechanical geometry.
