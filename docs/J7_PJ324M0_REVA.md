# Rev-A threaded headphone jack substitution

This controlled Rev-A change replaces Same Sky SJ1-3533NG at J7 with **XKB PJ-324M0, LCSC C2884986** for panel support. It does not change the receiver architecture, audio values, 64 ohm series-headphone load, controls, loop, board outline or critical routing. Rev A remains **PROTOTYPE / HARDWARE VALIDATION PENDING**.

## Contact verification

**CONFIRMED BY MANUFACTURER/CONTACT VERIFICATION supplied by the project owner:**

| Physical pin | Contact | Rev-A connection |
| --- | --- | --- |
| 1 | RING and threaded metal bushing | Protected receiver ground, `/BATT_PROT_N` |
| 2 | SLEEVE | Floating; explicit schematic NC; isolated PCB pad |
| 3 | SLEEVE normally closed contact | NC; opens from pin 2 with plug inserted |
| 4 | TIP normally closed contact | NC; opens from pin 5 with plug inserted |
| 5 | TIP | HP_AC |

The manufacturer's unlabelled contact sketch and the distributor CAD sketch were insufficient to establish these identities independently; implementation was held until the owner completed verification. The verified mapping above takes precedence over inference from those sketches. No normally closed contacts are used. Stereo headphone capsules connect in series through their common, floating sleeve; sleeve must never be grounded.

## Footprint and local PCB patch

**CONFIRMED BY DRAWING/CAD/DRC:** the project-local `ARDF80:Jack_3.5mm_XKB_PJ-324M0_Threaded` uses [XKB drawing X-PJ-324M0 A1, 2024-09-10](https://datasheet.lcsc.com/datasheet/pdf/eefa0619a0ce1477276391a20adcc6f1.pdf?productCode=C2884986). Dimensions are millimetres; the footprint origin is the plastic body front at the barrel axis, viewed from the component side, plug entering from the left. Body is 14.2 × 11.5 × 6.45; total length including M6 thread is 17.75. Barrel axis is 3.0 above the seated PCB surface. Five electrical terminals provide board retention; no additional mechanical pins are specified.

| Pin | Local X | Local Y | Finished plated slot | Copper land |
| --- | --- | --- | --- | --- |
| 1 | 1.7 | 0.3 | 1.0 × 2.0 | 1.6 × 2.6 |
| 2 | 9.6 | −5.2 | 2.0 × 1.0 | 2.6 × 1.6 |
| 3 | 8.6 | −2.6 | 2.0 × 1.0 | 2.6 × 1.6 |
| 4 | 13.0 | 4.1 | 1.0 × 2.0 | 1.6 × 2.6 |
| 5 | 4.2 | 4.6 | 2.0 × 1.0 | 2.6 × 1.6 |

The drawing recommends rectangular openings 1.50 × 0.80 (1/4/5) and 1.50 × 0.60 (2/3). The 2.0 × 1.0 oval slots accommodate those rectangles and the specified thinner stamped terminals, with 0.3 nominal annulus. The LCSC-associated CAD data corroborates the datums, including the **1.0 mm offset between pins 2 and 3** and **0.3 mm offset of pin 1 from the barrel axis**. CAD evidence: [LCSC component API](https://easyeda.com/api/products/C2884986/components?version=6.4.19.5), JLCEDA/EasyEDA Official Library ([JLCEDA](https://lceda.cn/), [EasyEDA](https://easyeda.com/)). The local footprint/model are original geometry derived from dimensions, not an unreviewed CAD import.

Native KiCad J7 origin moves from (101.7,255.5), 90° to **(99.75,254.3), 0°**, with the new datum. Relative to the board's upper-left it is (−0.25,154.3). This keeps the left/lower cable exit; the body overhangs the PCB by 0.25 mm. All other footprints remain fixed. Only the final HP_AC segment is replaced by three 0.30 mm F.Cu segments. No vias are added; pin 1 has a local protected-ground plane connection. All other tracks retain UUIDs, nets, endpoints, widths and layers.

A **J7-pad-only 0.25 mm edge-clearance rule** allows the new lower pads beside the frozen chamfered board corner. The actual limiting clearance is checked by DRC; the original 0.5 mm requirement still applies everywhere else. This is an explicit manufacturable connector constraint, not a DRC exclusion. All original ground-zone boundaries, thermal settings, RF/VFO keepouts, mounting holes and 40 × 160 × 1.6 two-layer outline remain intact; fills are regenerated around the new pads. The final refill uses the frozen native project settings. An independent polygon XOR confirms upper critical copper is unchanged; all fill changes lie in the lower J7 region (native Y≥247.27 mm). A detached temporary-board refill initially produced unrelated lower-region differences and was replaced before release.

## Enclosure, shielding and service

**CONFIRMED BY CAD:** the −90° Y roll about (0,0,9.5) remains unchanged. The new barrel centre before roll is **(−20.25,−74.3,3.0)**; after roll it is **(6.5,−74.3,−10.75)** and plug insertion remains **−Z**. RV1/RV3 still point +Z, V/R −X, USB +Z. Enclosure bounds, battery position, loop/frame/windings/gap, forks and alignment holes remain unchanged.

The local headphone hole is **6.6 mm diameter**. An outer **14 mm access recess** and **16 mm support seat** leave **1.2 mm panel thickness**, with seat outer plane X=−21.45. The M6 thread is only 3.55 mm long; a full 2.5 mm wall would leave insufficient practical nut engagement. The conservative nut envelope is **10 mm OD × 2 mm thick**. Do not add a metal washer to the assumed stack. Nominal usable thread after the panel is 2.35 mm; drawing tolerance and ±0.2 mm panel error leave approximately 1.95 mm. The STEP model is a conservative body/barrel/lead envelope, deliberately without invented thread cosmetics. Nut and panel are in editable SCAD.

Only the cradle corner within the new jack's body-clearance box is relieved; cell/clamps and battery access are preserved. Nominal jack-to-cell end clearance is 0.30 mm, reducing to 0.15 mm with the drawing's maximum body-width allowance and the existing conservative cell envelope. This tight fit must be checked on the first physical assembly before forcing the board or cell into place.

Although the bushing is protected ground, **do not bond it to enclosure foil**. Keep copper foil **at least 3 mm from the complete jack body, barrel, nut and any washer metal**. `jack_foil_keepout()` defines the exclusion volume; the local foil stencil is clipped by it and the debug clearance view displays it. This allowance tolerates ordinary foil-placement error and is larger than sub-millimetre positioning. Use printed plastic as insulation; do not bridge the recess with conductive adhesive, foil tape or a metal bracket. **TP4 remains the only deliberate enclosure-shield connection.** Loop foil remains distinct, gapped, with sole return J4.7.

Remove the headphone plug and retaining nut first, then the existing removable covers/PCB fasteners; the PCB is not trapped. The nut/tool envelope clears the loop and forks, so loop windings and other controls need not be removed. Apply foil only outside the marked exclusion and keep it off removable board hardware. Clean and inspect NC pads 2/3/4 for solder or foil bridges.

**TO BE VERIFIED ON PHYSICAL PROTOTYPE:** actual supplied nut OD/thickness, thread engagement, panel print tolerances, jack seating, remaining cell-end clearance, plug compatibility and service access. Incoming PJ-324M0 must agree with the owner's verified mapping; check with an inserted TRS plug before soldering.

## Release artifacts and assembly

J7 is **manual board assembly**, retained in generic all-fitted positions and excluded from SMT/JLC automated CPL. Engineering and procurement BOMs retain every unrelated row and use XKB PJ-324M0 / C2884986. Order individual pieces, not a mandatory 100-piece factory tray.

The active `hardware/fabrication/rev-a/` Gerbers, PTH/NPTH drills, ZIP, assembly PDFs, schematic PDF, BOMs, positions, STEP and reports are regenerated together. Historical M1–M7C validation remains historical; current substitution validation is `docs/validation/j7-pj324m0/`. Reproduce with `scripts/verify-j7-substitution.py`, `scripts/review-j7-substitution.py`, `scripts/release-j7-substitution.py` and `scripts/verify-release-j7-substitution.py` using distribution Python with KiCad bindings. The release wrapper reuses procurement aggregation/spare checks and rejects any changed purchasing line except J7; the scope audit rejects unrelated source changes. No hardware order or Rev-B work is included.

## Validation result

ERC and complete DRC have **0 errors / 0 warnings**, with **0 unrouted items**; independent schematic/PCB parity, raw/protected-ground and loop-shield checks pass. Excellon drill centres, five plated-slot lengths/orientations and archive CRC/member hashes pass. STEP export and independent OCC re-import pass. All nine targeted SCAD intersection checks are empty; normal and debug previews generate. There are 1,777 track segments and 315 vias (72 protected-ground vias); the only routing delta is +2 segments at J7. BOM coverage remains 156 fitted purchased references / 73 purchasing lines, with only J7 replaced and J7 excluded from automated CPL. No hardware fit or RF performance is claimed.

The subsequent [service-label/battery patch](REVA_SERVICE_PATCH.md) supersedes only the historical 0.30 mm battery gap above: 2.00 mm nominal clearance with a local +1.7 mm battery-pocket/hatch shift and explicitly modelled compliant retention. This J7 substitution record and its original validation remain historical. Jack placement, wiring, panel and 3 mm foil exclusion are unchanged.
