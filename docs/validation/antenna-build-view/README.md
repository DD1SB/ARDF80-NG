# Selected Rev-A LiYY build views

These fixed-camera previews show the active **LiYY 10 × 0.14 mm², unshielded**, narrow/deep hoop. One jacket occupies one open cradle; logical series connections give W1/W_RX/W_VR =6/1/3. There are no active ten-CuL-groove variants. [Construction guide](../../ANTENNA_REVA.md), [structural report](../../ANTENNA_REVA_STRUCTURAL.md).

| Image | Purpose |
| --- | --- |
| [A normal loop](A-normal.png) | Full10 × 17 faceted hoop, insulating structural lid and shield |
| [B transparent cable](B-all-windings.png) | Actual single jacket centreline, transparent/cutaway carrier/lid |
| [C W1](C-w1.png) | Same cable; cores1–6 in series, A 1 dot/B6 finish |
| [D W_RX](D-wrx.png) | Same cable; core7, no required polarity |
| [E W_VR](E-wvr.png) | Same cable; cores8–10 in series, circulation matches W1 |
| [F cross-section](F-cross-section.png) | Native normal section: V cradle, walls, lid/lips and jacket |
| [G lead exit](G-lead-exit.png) | Both intact jackets directly into main enclosure; all links inside |
| [H shield](H-shield.png) | Accessible faceted foil substrate and 6 mm gap at 90° |
| [I carrier print](I-carrier-print.png) |15-high carrier base down, cradle open above |
| [J lid print](J-cover-print.png) | Smooth foil face down, bevels/lips/keepers grow up |
| [K assembled receiver](K-assembly.png) | Narrow hoop on unchanged forks/body/E-whip interfaces |

Gold identifies the **single jacket**, not a selected jacket colour. Internal core packing, lay and colours are not invented. Red/blue/purple identify winding-output groups only; teal is the shield return. Arrows/labels show the A→B clockwise convention viewed from +Z, not ten independent wire grooves. Foil 0.05 and output leads 0.6 are visualization assumptions. [Fixed cameras, source and STL hashes](renders.json).

F5: `view="antenna_build"`. Controls include `show_windings`, `show_w1`, `show_wrx`, `show_wvr`, `show_shield`, `show_winding_labels`, `show_winding_direction`, `show_section_view`, `show_build_frame`, `show_build_cover`, `show_build_leads`, `show_build_shield_lead`, `build_cutaway`, transparency settings and `build_detail="exit"`, `"internal"`, `"service"`. Native geometry is default; `build_cached_frame=true` can use the audited local frame STL for rendering. Ordinary STL export of build mode is rejected.

Print modes have priority over all overlays: `frame`, `antenna_cover`, `frame_quadrant`, `antenna_cover_quadrant`, `splice`, `splice_cassette`, `entry_saddle`; `segment=0..3` selects quarters. Full carrier/lid STL bounds228×228,26 per side on the280 bed. Carrier baseZ0, lid smooth faceZ0. Native SCAD/STLs are mechanical outputs; no antenna STEP exporter is available.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/verify-antenna-entry.py --jobs 2
python3 scripts/review-antenna-structure.py --verify-exports
python3 scripts/draw-antenna-fdm.py
python3 scripts/render-antenna-build-view.py --jobs 2
```

For headless rendering, provide an OpenGL-capable X display (`--display`) or use `xvfb-run`; this renders CAD previews, not slicer output. [CAD audit](validation.json), [actual STL layer sections and OLD/NEW comparison](../antenna-fdm/README.md). **No compatible slicer is installed; toolpath validation remains pending.** Printed fit/warping, supplier tolerance, bond stiffness, foil/whip gap and normal RF alignment remain hardware checks. Electrical/fabrication/reference files are unchanged.

Additional direct-entry views: [L internal splices](L-internal-splice.png), [M full service](M-service-removal.png), [N cartridge print](N-splice-cassette-print.png), [O saddle print](O-saddle-print.png). [Complete collision/service review](../antenna-enclosure-entry/README.md).
