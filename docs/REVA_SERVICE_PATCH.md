# Rev-A service labels and battery end clearance

This patch follows `bdd2a7eab5948d796d7e3a108d026ca0f8690a13`. It changes standalone PCB Silk/Fab text and local battery retention only. The entire non-text native PCB structure is identical: tracks, vias, filled zones, footprints, pad nets, outline and component positions. The schematic, BOMs, CPLs, copper/mask/outline Gerbers, drills, paste and STEP geometry remain byte-for-byte unchanged. Rev A remains **PROTOTYPE / HARDWARE VALIDATION PENDING**.

**CONFIRMED BY CAD:** the former 0.30 mm nominal gap was between the lower cell end at local Y=−68.25 and the PJ-324M0 body end at Y=−68.55. The battery centre, saddle and service hatch move **1.7 mm toward +Y**, from (0,−35.5,12.9) to **(0,−33.8,12.9) mm**. The cell end becomes Y=−66.55, giving **2.00 mm nominal hard clearance**, or **1.85 mm** with the jack drawing's maximum 11.8 mm body width. Neither the PCB nor J7 moves. The enclosure remains 47 × 168 × 33 mm, rigidly rolled −90° about longitudinal Y through X=0/Z=9.5; the loop, forks, winding leads, grooves and shield gap stay fixed.

The open-ended saddle has attached central insulating end stops, floor ties and stems, plus a relieved upper-left corner that clears the fixed RV2 body. Stops leave a 69.5 mm internal cell/foam pocket; their total longitudinal envelope is 71.5 mm. **Existing compliant retention is now explicitly modelled:** 2 mm nominal dielectric closed-cell end-foam pads and 0.4 mm radial padded bridge clearance. The hatch/lid recess and fastener pattern follow the battery pocket; PCB mounting/cover posts and alignment holes do not move. The 26 × 72 mm service opening admits the cell without removing the PCB, jack nut, controls or windings. Hard stops, not the jack, locate the cell. The foam is a mechanical consumable already covered by padded-retention intent, not an electrical/BOM substitution.

**DESIGN ASSUMPTION:** accept a fully insulated, pre-tabbed two-wire pack no larger than **19.0 mm diameter × 67.0 mm overall length**, including heatshrink, folded/wrapped tabs and end insulation. Measure the complete pack; a nominal “18650” designation alone does not establish its envelope. Relative axial registration/FDM/assembly tolerance is budgeted at **±0.3 mm**. Nominal cell envelope is 18.8 × 65.5 mm. At maximum pack length, jack width and adverse axial registration, hard clearance is **0.80 mm**, with **0.95 mm minimum compressed end-foam thickness**. The ≥1.5 mm requirement is a *nominal* gap; the calculated 2.00 mm nominal gap is not claimed as a worst-case tolerance gap. Select insulating foam that tolerates this compression without excessive cell/PCB loading; do not replace it with a rigid spacer. Print a fit coupon and reject/rework a pocket or pack outside these limits rather than force assembly. The 19.6 mm modelled saddle bore permits a 0.3 mm diametral FDM allowance (minimum measured bore 19.3 mm). A separate bounded check sweeps a 0.15 mm transverse centring disk and the ±0.3 mm axial offsets. Use a ≤3 mm diameter insulated alignment driver at RV2 for tolerance-envelope service; the original Ø5 mm hole and nominal Ø4 mm guide remain unchanged. Qualify the printed saddle centring/foam instead of assuming arbitrary transverse cell movement.

RT1 stays at local (0,−35.5), 1.7 mm off the new cell midpoint and still well within its contact length. The insulating thermal pad retains 2.6 mm nominal compressed thickness (3.5 mm uncompressed); maximum cell diameter/transverse position may compress it to about 2.35 mm. Cell height and grip depth do not change. **TO BE VERIFIED ON PHYSICAL PROTOTYPE:** pack dimensions, foam force/compression set, retention under running, hatch screws, FDM fit, insulation and NTC thermal response. CAD clearance is not a measured mechanical/thermal qualification.

Service legends use **B.SilkS**, readable from the rear service face after removing the rear cover while the board, battery and controls remain installed. This avoids hiding critical text under front pots/cell/ICs. New text is ≥1.0 mm except the 0.9 mm single-digit J4 pin-1 marker. Detailed connector functions are on **B.Fab**, with separate assembly pages so Fab and Silk tables do not obscure each other. Native rectangular pin-1 lands plus adjacent markers identify the manual headers; J7 pad numbering/pin-1 highlight remains visible in the enlarged assembly maps. No label is placed over a rear fitted body, PTH land, connector/mount courtyard or board edge. Existing LED cathode, polarized-capacitor positive and IC pin-1 markings are retained; no new polarity is inferred from appearance.

All labels are checked against a freshly exported frozen schematic XML and the native PCB pads:

| Connector | Pin functions / compact text |
| --- | --- |
| J2 | 1 `CELL+`; 2 **`CELL-RAW`**, never GND |
| J4 | 1 `W1•`; 2 `W1`; 3 `WRX1`; 4 `WRX2`; 5 `WVR•`; 6 `WVR`; 7 `SHLD`; 8 `NC` |
| J9 | 1 `E-ANT`; 2 `GND` (protected) |
| J10 | 1 `3V_A` = 3V0_A; 2 `VR_F` = VR_FEED; 3 `VR_W` = VR_WIND_HI; 4 `VR_3V` |
| J7 Fab | 1 `RING/GND` (including bushing); 2 `SLEEVE-NC`; 3 `SW-NC` (sleeve switch); 4 `SW-NC` (tip switch); 5 `TIP/HP` = HP_AC |

J4 dots preserve M5: W1 dot at pin1, W_VR dot at pin5, same winding circulation viewed from the same face. No W_RX polarity is invented. J4.7 remains the sole external loop-shield return. J7 sleeve remains floating; both switch contacts remain unused. J7's **3 mm foil exclusion is unchanged**, and TP4 remains the sole deliberate enclosure-foil bond. USB Fab maps identify its charging contacts, CC pins and unused data/SBU pins; J3 DNP debug-header functions and SW1 existing pin functions are also recorded. No user controls are added.

| Ref | Legend | Ref | Legend |
| --- | --- | --- | --- |
| TP1 | USB5V | TP10 | Q+ |
| TP2 | BATT+ | TP11 | Q− |
| TP3 | 3V0 | TP12 | GND |
| TP4 | GND/SHIELD | TP13 | CLK4X |
| TP5 | S0 | TP14 | TUNE |
| TP6 | S1 | TP15 | AVREF |
| TP7 | VCM | TP16 | SUM |
| TP8 | I+ | TP17 | VR_V |
| TP9 | I− | TP18 | JFET_S |

TP18 is confirmed against **Q3 source pin2**, not gate pin3. Normal controls are **RV1 TUNE / RV3 ATTEN**; alignment is **CT1 LOOP / CT2 FREQ HI / RV2 SPAN / RV4 V/R**. RV3 is never labelled volume.

**CONFIRMED BY DESIGN/DRC/CAD:** ERC 0/0, DRC 0/0, zero unrouted, independent schematic/pad/physical connectivity parity, all label mappings, raw/protected-ground separation and unchanged shield interfaces pass. Current Rev-A courtyard/height envelopes are used in CAD checks rather than stale M6 passive placements. Nominal and bounded maximum cell envelopes clear all hard parts, RV2, alignment tools, forks and hatch removal. A 0.01 mm erosion of foam validation volumes excludes intentional touching surfaces; the full contacting foam remains in the product model. Affected lid, hatch and saddle export as manifold STL; assembly CSG compiles. The unchanged STEP is independently re-imported through KiCad/OCC with all solid bodies retained and registered to the unchanged PCB placements.

Only F/B Silk Gerbers, Gerber ZIP, assembly/service drawings and their active reports/manifests are regenerated. The nine-file PCB ZIP uses the original copper, mask, outline and PTH/NPTH drill files. Old milestone/J7 reports remain historical under `docs/validation/`; the active release reports and [current evidence](validation/service-patch/) explicitly record this patch.

Reproduce from the repository root, using system Python with pcbnew/Pillow, KiCad 10, OpenSCAD, ImageMagick and Poppler:

```sh
/usr/bin/python3 scripts/label-service-reva.py --apply
/usr/bin/python3 scripts/verify-service-reva.py
/usr/bin/python3 scripts/release-service-reva.py
```

The verifier finds system OpenSCAD first, accepts `--openscad /path/to/openscad`, and uses the installed executable by default. No receiver performance, production readiness, hardware order or Rev-B work is claimed.
