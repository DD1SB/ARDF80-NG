# Milestone 6 — corrected in-loop handheld floorplan

The original M6 at `a9f047f0354ad055fcf7e5d693e06740ade33d61` used a **90 × 100 mm PCB and 98 × 108 × 56 mm enclosure**. It was rejected after ergonomic review: the enclosure must be the **one-hand grip inside the loop**, rather than a broad box or an invitation to hold the loop like a steering wheel. This correction replaces the entire placement with a **40 × 160 mm vertical PCB in a 47 × 168 × 33 mm body**. It remains M6; no receiver feature or routing is added.

**CONFIRMED BY CAD** identifies nominal geometry, connectivity, drawing-derived envelopes and exports. **DESIGN ASSUMPTION** identifies proposed dimensions, materials, allowances and masses. **TO BE VERIFIED ON PHYSICAL PROTOTYPE** covers purchased-part/FDM fit, hand reach, retention, thermal contact and all RF behaviour. CAD clearance is not measured ergonomic or antenna performance.

## Editable handoff and coordinates

[Native PCB](../hardware/kicad/ardf80-ng.kicad_pcb), [JSON constraints](../mechanical/m6-envelope.json), [OpenSCAD](../mechanical/receiver-envelope.scad), [native-derived component envelopes](../mechanical/m6-parameters.scad), [mechanical notes](../mechanical/README.md), [dimensional overview](../mechanical/m6-overview.svg), [electrical BOM](../hardware/BOM_M6.csv) and [mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv) are the editable handoff. Current [front floorplan](validation/m6-correction/floorplan-front.svg), [back floorplan](validation/m6-correction/floorplan-back.svg), [placement](validation/m6-correction/placement.csv), [STEP](validation/m6-correction/board.step) and [schematic PDF](validation/m6-correction/schematic.pdf) accompany it. Previous [M6 exports](validation/m6/) remain the historical **rejected** geometry.

PCB coordinates are mm from top-left, +X right/+Y down, native origin(100,100). CAD centres the PCB: `x=PCB_x−20`, `y=80−PCB_y`, F.Cu Z=0, B.Cu Z=−1.6. Loop/PCB plane is XY, +Y upper loop end; body rear Z=−7, cover Z=26. The **narrow longitudinal +X face is the primary control face**: both shafts point +X on one vertical line. The adjacent broad +Z face carries the offset thumb V/R button. This naming does not change the electrical loop viewing convention (+Z).

Native STEP uses drill-origin XY/+Y upwards. Centre it by X−20/Y+80 and register its front footprint anchors (nominal KiCad Z≈1.595) to CAD F.Cu Z=0. Local STEP bodies are conservative original envelopes, not complete manufacturer terminal/cosmetic models.

![Corrected envelope](../mechanical/m6-overview.svg)

[Closed grip inspection view](validation/m6-correction/closed-grip-review.png) and [native KiCad 3D view](validation/m6-correction/board-3d.png) show the current concept. The editable CAD and native PCB remain authoritative.

## Board width and loop fit

| PCB candidate | Corresponding case XY | Case-corner clearance inside208 mm ID | Assessment |
| --- | --- | --- | --- |
| 35 ×170 mm | 42 ×178 mm | 12.56 mm | Envelope comparison only |
| 38 ×164 mm | 45 ×172 mm | 15.11 mm | Envelope comparison only |
| **40 ×160 mm** | **47 ×168 mm** | **16.77 mm** | Complete populated/DRC-verified selection |

**DESIGN ASSUMPTION:**40 mm allows the real17 mm pots, separated VFO/clock columns, RF/E-input regions, mounting bosses and normal0805/SOIC assembly. Shrinking another2–5 mm sacrifices those channels for little grip benefit; this comparison does not establish35 mm impossible. Retain two layers,1.6 mm FR4,3 mm clipped corners. Internal42 ×163 mm leaves PCB side/end clearance1/1.5 mm. Case corner radius is5 mm.

**CONFIRMED BY CAD:** `sqrt(23.5²+84²)=87.23 mm` versus104 mm loop inner radius. Local frame splices intrude to radius98 mm, still outside the case. Knobs clear the ring by28.79 mm; representative headphone/USB plug envelopes by9.76/15.07 mm. Main grip **47 ×33 mm** is plausible for one hand; forks widen only end regions to about55 mm and knobs project to CAD X44. Those projections are included in assembly CAD, not grip width. Intended palm region is CAD Y−55…+20. **TO BE VERIFIED ON PHYSICAL PROTOTYPE:** youth/small-hand reach to upper knob, gloves, wet grip, rapid rotation and running retention.

## Common rotary-control line

| Item | RV1 FREQUENCY | RV3 ATTENUATION / LEVEL |
| --- | --- | --- |
| Part | **Bourns PDB181-K420K-103B** | **Bourns PDB182-K420K-103A2**, unchanged |
| Track | 10kΩ linearB0 ±20% | Dual10kΩ A2 ±20% |
| Mount | Direct PCB | Direct PCB, never RF flying wires |
| PCB anchor / KiCad rotation | **(36.4,28),−90°** | **(36.2,54),−90°** |
| CAD body-front shaft axis | **(20,52,12.5)** | **(20,26,12.5)** |
| Body reserve | Ø17 ×9.5 mm | Ø17 ×11.5 mm |
| Shaft/bushing | 6 mm18-tooth;20 mm overall;M7×0.75,6.5 mm | Same |

**CONFIRMED BY CAD/drawing:** the0.2 mm anchor-X difference compensates the3.6/3.8 mm terminal-row-to-front offsets; **shaft axes have no lateral offset**. Both point+X at X20/Z12.5,26 mm apart. Shaft tips X40; matching Ø18 ×12 mm knobs occupy X32…44 with about8 mm engagement. Body gap9 mm, knob gap8 mm, roof clearance2.5 mm. K-family uses PCB leads plus threaded bushing/panel nut, with no separate solder mounting tabs. Do not support knob forces solely on leads.

The2.5 mm panel has Ø8.5 mm openings and Ø12 mm/1 mm deep outer counterbores, leaving1.5 mm local wall; front-body clearance to inner wall1 mm and nominal exposed thread4 mm. Allow drawing axis-height tolerance±0.5 mm/FDM error; washers/nuts locate bushings. Actual knobs, washers, shaft runout and finger clearance require a mockup.

RV1's former bushingless PTV09A-4020U-B103 is replaced **only for reproducible common-face PCB mounting**. Value and1=CCW floor/2=wiper/3=CW quiet-rail connections remain. PDB181 residual≤1% falls within existing M3 residual sweeps; mechanical travel300°. J5 becomes a DNP/board-excluded historical terminal map. M3 calculations still pass; no tuning circuit or extra adjustment is added. Example sources: DigiKey2564744, Mouser652-PDB181-K420K103B, LCSC C6251250; stock is not guaranteed.

**Justified footprint correction:** existing RV3 terminal numbering was mirrored relative to the manufacturer's shaft-side/front view. Correct **pad labels1↔3 and4↔6 only**, retaining every land position/drill/size and all schematic pin functions. This preserves clockwise-to-louder taper behaviour. New RV1 uses the same correct view. RF remains nearest-shaft gang1/2/3, AF rear4/5/6; verify both CW laws on hardware. This is an explicitly identified assembly-function repair, not an attenuation redesign.

## Offset V/R button and connectors

SW2 remains **TL2230OAF140 momentaryDPDT**, now **off-board with no PCB footprint**. A removable insulating11 ×11 mm carrier on the adjacent broad thumb face locates its Ø10 mm cap at **CAD(−12,+34,+26)**, offset from rotary axes. Body7 ×7 ×7 mm starts Z12.5, actuator top about25, cap free clearance0.1 mm, travel allowance1.5 mm. Trim extension to actual switch; no rest preload/debounce/latch.

New **J10 Harwin M20-9990446**, PCB(7,48), is a passive four-wire service termination of existing nets. Harness **≤25 mm**, secured away from E-gate/clock. Nominal header/carrier height margin1.5 mm uses11 mm mated allowance; real receptacle/wire bends and carrier fixing remain fit questions.

| J10 | Existing switch/net |
| --- | --- |
| 1 | SW2.2 /3V0_A |
| 2 | SW2.3 /VR_FEED |
| 3 | SW2.5 /VR_WIND_HI |
| 4 | SW2.6 /VR_3V |

SW2.1/4 remain NC. Released/pressed topology, polarity and M5 field alignment are unchanged. Button replacement does not require PCB replacement. Thumb/index use and handedness need physical qualification.

| Interface | PCB / access position |
| --- | --- |
| J4 loop | **(13,5)**, upper end beside tuned input/CT1; serviceable paired winding header |
| J9 E antenna | **(29,7)**, upper beside D4/Q3; gate few mm;≤20 mm feed to insulated whip base CAD(12,84,18) |
| J7 headphones | **(1.7,155.5),+90°**, lower-left; mouth CAD X−23.5/Y≈−75.5/Z≈7 |
| J1 USB-C | **(36.2,146.5),+90°**, lower-right service exit Y−66.5; mouth recess≈4 mm |
| J2 cell | **(35,136),F.Cu**, keyed PH outside can projection |
| SW1 retained power | **(38,119),+90°**, recessed service slide; no added user mode |
| TP4 enclosure foil | **(30.5,153.8)**, removable protected-ground contact |

Headphone cable exits below the palm and is guided down, not across grip/loop. **J7 sleeve must stay NC** for series2×32Ω capsules: use insulating collar/foil cutback. Bottom-facing USB was rejected because84+28 mm plug=112 mm exceeds104 mm inner radius. Chosen lower-side/end-region exit clears the frame. Headphone shroud to lower fork has only0.5 mm nominal Y margin; actual plug shapes, cable bends and tolerances need mockup. Receiver off during charging; USB disconnected for receive performance.

Manufacturer drawings reviewed2026-10-08: [BournsPDB18](https://www.bourns.com/docs/Product-Datasheets/PDB18.pdf), [TL2230](https://configured-product-images.s3.amazonaws.com/Datasheets/TL2230.pdf), [J10](https://www.harwin.com/products/M20-9990446), [USB4105](https://gct.co/files/drawings/usb4105.pdf), [SJ1-353xNG](https://jp.sameskydevices.com/product/resource/sj1-353xng.pdf), [C&KJS](https://www.ckswitches.com/media/1422/js.pdf). Exact purchased suffixes and mating parts must match.

## Cell, grip-depth stack and service

Use one insulated factory/qualified-assembler pre-tabbed **18650 MolicelINR-18650-P30B**,3000mAh, not21700. [Drawing](https://www.molicel.com/wp-content/uploads/Product-Data-Sheet-of-INR-18650-P30B-80111-1.pdf):18.6 ×65.2 mm max/47g max; reserve **18.8 ×65.5 mm** including insulation. Axis longitudinalY, positive upwards, centre **CAD(0,−35.5,12.9)**. It lies over low-profile F.Cu parts, avoiding upper controls/headers; stacking behindPCB and tall pots would increase depth.

**CONFIRMED BY CAD:** cell bottom3.5 mm aboveF.Cu, top22.3 mm versus inner cover23.5 mm leaves1.2 mm. Cradle undersideZ2.6 leaves0.8 mm above1.8 mm SMD allowance. A24 ×69.5 mm padded cradle with removable clamp bridges secures the pack, without spring contacts. Only **U3/C5/C6/C7/C8** occupy B.Cu;1.8 mm height leaves1.1 mm rear-wall clearance. Native courtyard/height checks find zero cell/cradle collisions. Trim THT tails≤0.5 mm belowPCB and inspect sharp edges.

RT1 unchanged thermistor is now **F.Cu(20,115.5)** beneath cell centre. Height0.9 mm plus **2.6 mm compressed electrically insulating thermal pad** fills3.5 mm gap. Start3.5 mm uncompressed soft pad,≈26% compression,4 ×4 mm patch through cradle window. No graphite/metal foil. NTC is≈30.5 mm from charger, near the cell's lower end; charger heat isolation is **not guaranteed**. Qualify force, trip limits and thermal lag before charging hardware.

J2.1positive/J2.2raw negative; keying assumes correctly crimped polarity. Protection is not reverse-insertion protection. Insulate can/tabs/cap from protected ground/foil. Never solder onto a bare cell or rely solely on a sleeve against sharp hardware.

Component-side cover has an independent34 ×80 mm stepped battery hatch with26 ×72 mm opening. Remove four provisionalM2 hatch screws and one shared cover/PCB fastener crossing its edge; the other three retainPCB. UnplugJ2/release clamp and lift pack **without disturbing windings, knobs or loop attachment**. Four insulating cover compression posts/rear bosses supportPCB. Shared bolt lengths/captive nuts, clamp retention and foil contacts are concept interfaces needing printed fit. FullPCB removal also requires knobs/bushing nuts and antenna/button connectors. Do not trap it under adhesive foil.

**DESIGN ASSUMPTION:** cell47g, PCB22g, controls28g, other parts17g, case/foil/wires70g, frame/windings90g → **≈274g**, rough CoM **(2.55,−2.60,5.02) mm** near grip. These are not weighed ergonomics. Unchanged M5 current estimates17.23mA normal/18.96mA V/R/36.41mA conservative imply approximately131/119/62h with75% usable3000mAh. A21700 is unnecessary.

## Loop, attachment and shields

Loop electrical assumptions remain219.6 mm mean/228 mm frameOD/208 mm clearID/18 mm depth. Ten indexed grooves atR109.8, pitch1.2/width0.8 mm accept wireOD≤0.6 mm; rear→front1–6=W1,7=W_RX,8–10=W_VR. Groove stack11.6 mm fits14 mm shield. Retain relieved/ribbed C-section and nonconductive sleeve. All starts/transitions are indexed at comb; no conductive filament.

Lead exit moves mechanically to **110°** for≤55 mm paired upper-left route. Separate **6 mm foil gap stays90°**. W1dotJ4.1/W_VRdotJ4.5 have same circulation viewed+Z; reverse onlyJ4.5/6 if sense reversed. No loop electrical redesign.

Four **nonconductive removable forks** connect body tabs Y±66/Z12 to inner frame ears **65/115/245/295°**,R104.5. Brackets stay insideR108.3, away from grooves; short radial nylonM3 body clamps and nylon frame clamps resist twisting. Tabs sit outside PCB/grip. Strain-relieve upper-left winding pairs separately. Actual clamp stiffness/clearance needs coupons. No linked metal structure forms a closed turn.

Quarter joints remain45/135/225/315° with insulating dowels/splices; each fits220 mm printer bed. Index/assemble before winding, target≤0.3 mm groove discontinuity, allow normal FDM clearance. Prefer PETG/ASA,2.5 mm case walls, ribs/removable hardware. This is a reproducible fit concept, not production cosmetics or a finished printer-ready product.

Keep shields distinct: **loop foil deliberately gapped**, oneJ4.7 return; **electronics foil locally continuous**, one removableTP4 protected-ground lead. Never extend enclosure foil around annulus or bridge loop gap via brackets/hardware. Keep foil≥2 mm back from apertures and insulate raw cell. Conductive contents/operators affect antenna; align and qualify complete assembly.

## Functional placement and routing handoff

| Zone | Approximate PCB X/Y mm | Function |
| --- | --- | --- |
| A | 1–19 /1–33 | Loop/CT1/capacitors/replaceable damping |
| B | 1–40 /40–60 | RF pot/QSD/compact sampling and bypass |
| C | 19–39 /5–39 | E-input/V/R/balance |
| D | 1–28 /61–84 | Quiet VFO/tank/endpoint controls |
| E | 28–39 /67–95 | Buffer/divider/bypass/damping |
| F | 1–39 /94–124 | I/Q/phasing/reference |
| G | 1–28 /124–160 | Audio/headphone currents |
| H | 20–39 /129–160 | Charge/protection/USB |
| I | 24–39 /121–139 | BacksideLDO/bypass/front rail links |

Zone drawings are guides, not ground splits. **174 schematic board footprints plus four holes** fit without fitted courtyard overlap. Four locked Ø3.2NPTH holes **(4,4),(36,4),(4,142),(36,156)** have mechanical-only keepouts. No SW2/J5/J6/J8 board footprint remains; originalJ3 DNP reservation remains.

**Two layers retained** with a substantially continuous future B.Cu protected-ground plane, local LDO interruptions and short necessary crossings. No plane exists yet; placement is a plausible handoff, not verified RF routing. Revisit placement if routing compromises return paths.

- Keep J4/W1/CT1 nodes short (about17–20 mm). W_RX toRV3 spans≈49 mm due coherent control geometry: compact paired/guarded PCB path, no externalRF harness/adjacent clocks; measure parasitics.
- CompactU4 sampling/bypass loops, symmetrical rawI/Q pairs towards first amplifiers; avoid clock exposure.
- Clock remains right column with retained220Ω damping/ground-referenced select paths/minimal fan-out. No divider return through VFO tank, upperRF/E input or I/Q reference.
- VFO tank/bias/bypass local; E-gate extremely short; secure button wires away.
- Headphone/USB/charge currents stay lower-board; solderU1 EP with thermal copper/vias later, raw negative isolated exceptQ1.
- Planning0.25 mm signals/0.20 clearance,0.60/0.30 vias,0.50 copper-edge; final DFM/current sizing deferred. **No tracks/vias/pours/Gerbers.**

## Alignment and service access

Ø5 mm plugged cover holes align with **CT1(9,22), CT2(9,67), RV2 screw(8.955,78.65), RV4 screw(16.955,36.15)**. Old hole coordinates are discarded. Small insulated tool; RV2 access notches hatch/cradle end clear of cell. [VishayCT drawing](https://www.vishay.com/docs/28528/bfc2808-10mm.pdf) permits top/bottom access; respect limited adjustment cycle life.

User controls are exactly FREQUENCY, ATTENUATION/LEVEL, momentaryV/R and HEADPHONES; USB is service. No separate volume/RF gain. Alignment stays antenna resonance, existingVFO high/span, oneV/R balance. DampingR12, connector pins and test pads accessible cover-off; no experimental field/jumpers/potting. THT controls/connectors/trimmers/foil/pack need hand assembly; five backsideSMDs require a second assembly step.

## Validation and remaining questions

```sh
/usr/bin/python3 scripts/calculate-m6.py
/usr/bin/python3 scripts/verify-m6.py --openscad openscad
sha256sum -c docs/validation/reference.sha256
```

Outputs go to ignored `build/m6-correction/validation/`. Committed [summary](validation/m6-correction/summary.json), [calculations](validation/m6-correction/calculations.json), [ERC](validation/m6-correction/erc.rpt), [DRC](validation/m6-correction/drc.rpt), [review](validation/m6-correction/review.json) and [body audit](validation/m6-correction/model-body-audit.json) record evidence.

**CONFIRMED BY CAD:** KiCad10.0.6 native parsing, BOM/XML/PDF/STEP generation and GUI/3D opening; **ERC0errors/0warnings/0exclusions, all checks enabled**. DRC **0physical/placement,0schematic-parity,340intentional unconnected items**; every unrouted item retained, none suppressed. Pin/net/footprint/model audits pass. STEP exports without warnings; nine local component instances import solidBREP bodies. OpenSCAD assemblyCSG and separate enclosure/lid/hatch/cradle/quarter/spliceSTLs export without errors; individual concept meshes simple/manifold. Full contacting assembly is not one printableSTL. Its combined CGAL PNG rendering reports a non-manifold warning from touching/multiple inspection envelopes; this is documented rather than treating the assembly as a manufacturing mesh. Individual concept-part meshes pass.

Freeze audit compares native sheets to rejectedM6 and exported pins/values toM5. Original component values/pin nets preserved; allowed changes are mechanicalRV1 substitution, J5 DNP/exclusion, off-boardSW2 and passiveJ10. The RV3 mirrored pad-label correction is the explicit repair described above. M2–M5 calculations pass. All five reference files/path sets match SHA256; no reference file altered.

**TO BE VERIFIED ON PHYSICAL PROTOTYPE:** actual pot CW/pins/knobs and tolerances; same-hand control reach/mass/balance; fork stiffness, plug/cable clearance including headphone-fork0.5 mm margin; button carrier/J10 bends; hatch/clamps/fasteners/cell insulation and NTC lag/charger heat. All prior L/Q/coupling, VFO drift, image rejection, noise/headroom, attenuation and V/R questions remain. Ground-continuity/routing/EMC performance is not implemented. No extra receiver feature, RevB or M7 work is included.
