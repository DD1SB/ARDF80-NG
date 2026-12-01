# Milestone 7C — Rev-A prototype fabrication release

M7C releases the **ARDF80-NG Rev A PROTOTYPE** fabrication package from the fully routed M7B baseline `44170f92d046bfc0ff0544e20b0cedc441654da7`. The native board remains **40×160×1.6 mm, two layers**, compatible with corrected-M6's **47×168×33 mm** in-loop grip and longitudinal18650. Electrical features, all placements and all M7A/M7B track geometry are frozen. Hardware has not been ordered or tested. **HARDWARE VALIDATION PENDING; production readiness and competition compliance are not claimed.**

## Evidence and change scope

**CONFIRMED BY DESIGN/DRC:** KiCad10.0.6 full ERC **0 errors/0 warnings**, full DRC **0 errors/0 warnings/0 unconnected items**, schematic/PCB parity **PASS**. No exclusions or disabled checks. Independent audit covers447 electrical pads/103 nets and all252 M7A critical pads/56 nets. All five immutable reference files and their path set are unchanged. Existing native schematic/project/library/footprint/mechanical sources remain byte-identical to M7B.

The only conductive additions are **two protected-ground through vias** around the LDO return crossovers at board-relative(24.25,124.8)/(34.4,126.4). No track, pad, footprint, mounting hole, alignment component, control or connector moves. Existing plane boundaries are preserved, zones refilled and final names assigned. Practical prototype/connector/polarity/alignment/test labels are added; the obsolete M6 “no routing or pours” drawing note is replaced. These are final stitching/legend changes, not a rerouting exception or circuit correction.

| Final statistic | Result |
| --- | ---: |
| Track segments / added in M7C | 1775 /0 |
| Track length | 3325.258 mm |
| Through vias / added in M7C | 315 /2 |
| Protected-ground vias, included above | 72 |
| F.Cu clock return fill | 100.834 mm² |
| F.Cu lower analog/charger return fill | 1119.941 mm² |
| B.Cu protected-ground fill | 4339.175 mm² |
| Filled polygons / connected ground components | 29 /1 |
| Floating polygons / global unrouted | 0 /0 |

Three zones use **BATT_PROT_N** only. B.Cu is the principal return plane; F.Cu supports clock transitions and lower analog/charger spreading. Island removal is ALWAYS; minimum fill0.20 mm. Plane apertures caused by routed signals remain; “continuous” describes one connected return system, not an unbroken sheet. The [return review](validation/m7c/return-path-review.md) records RF/QSD, I/Q, VFO, clock, V/R, headphone, LDO, USB, charger and battery paths and the LDO/control-feed conclusions. No arbitrary analog/digital ground split is created.

## Sensitive routing and copper exclusions

The tuned J4/W1/CT1 structure, RV3 RF gang, QSD/capacitor block and raw I/Q routes remain committed M7A geometry. Floating RF pot terminals retain their QSD bias; no electrical pot terminal becomes ground. VFO tank/varactor and clock damping/Johnson feedback remain unchanged; S1,S0 is **00→01→11→10**. E-input J9→D4→R58→Q3 remains short and separate from driver current. The cascode/W_VR injection polarity5*/6 and four-wire off-board J10 switch are unchanged.

The **five original B.Cu pour-only keepouts** remain:

| Keepout | Board-relative X /Y limits, mm |
| --- | --- |
| W1 spine | 8.5–9.5 /4.7–31.7 |
| W1 capacitor branch | 3.55–9.5 /26.5–27.5 |
| W1 capacitor drop | 3.55–4.55 /26.5–31.7 |
| CT2 tank branch | 9.5–22 /72.3–73.1 |
| Local tank | 20.6–26.4 /68.7–75.3 |

They limit capacitance at high-impedance copper without removing ground under the whole VFO. No extra ground via/test opening is placed at W1/tank/E-input. Clean/dry flux residue before testing those nodes. Clock/control proximity in the fixed eastern corridor remains a hardware pickup risk; existing buffered reference, tuning low-pass and source damping are retained. No speculative new filter is added.

## Power, protection, thermal and shield reviews

**CONFIRMED BY DESIGN/DRC:** raw negative is confined to J2.2/Q1.1/U2.6/C4.2. USB shell, TP4, charger EP and all receiver planes return to protected ground; common-drain and charge/discharge gate mapping pass independent audits. Mounting holes are isolated NPTH with3.3 mm-radius copper exclusion and insulating forks. J4.7 remains the only external loop-shield terminal. TP4 is a separate removable enclosure-foil contact. Foil/fasteners/cell metal must not bridge domains or form a second loop-shield return; inspect external assembly independently. See [domain audit](validation/m7c/ground-domain-review.md).

LDO input/output bypasses are connected beside their actual B.Cu pins. Added stitches reduce opposite-layer return detours; the separate R10 analog/R11 clock positive branches are retained. The [decoupling audit](validation/m7c/decoupling-audit.json) records real land distances and distinguishes local100 nF from more distant bulk capacitors. No capacitor is added. C53/C54 are switched-feed filters approximately22 mm from Q3; local driver RF return remains C55. Hardware tests must check clock-related noise, reference modulation and V/R supply transients.

**DESIGN ASSUMPTION / calculation:** unchanged RPROG3.3 kΩ gives nominal0.364 A. U1 loss at5 V/3 V is approximately0.727 W; allowing5.25 V input,2.9 V cell,IC+10% and resistor−1% gives approximately**0.949 W** before thermal regulation. Below the precharge threshold current falls, so constant full current at an empty cell is not assumed. The [selected UMW datasheet](https://www.umw-ic.com/static/pdf/f5956b63399d772bf88e62b3e89eb312.pdf) provides charging/thermal regulation and the EP package drawing. No guaranteed board/enclosure thermal resistance is available.

U1 has7.953 mm² grounded EP, four0.60/0.30 mm thermal vias, lower two-layer copper and5.1604 mm² paste openings. Vias are tented on B.Mask; tenting is not filled/capped via-in-pad and does not guarantee against paste loss. **U1 is manual assembly** with controlled paste/preheater and inspected EP wetting. Thermal copper is accepted for first-article qualification at this charge current, not guaranteed full-current operation. Measure IC heating/foldback and RT1 cell tracking in the assembled enclosure before routine charging. Receive off during charging; USB disconnected for RF tests. [Thermal data](validation/m7c/thermal-review.json) retains the arithmetic. Existing47 kΩ protection VM and NTC threshold/lag questions remain hardware gates.

## Rules, footprint and mechanical review

| Rule / copper | Final value |
| --- | --- |
| Ordinary signal / sensitive RF-clock | 0.25 /0.20–0.25 mm |
| Receiver supply / switched-LDO | 0.35 /0.40 mm |
| Charge, cell, common drain | 0.60 mm; short USB escapes0.25 mm |
| Headphone | 0.35–0.40 mm |
| Minimum clearance / zone clearance | 0.20 /0.25 mm |
| Board-edge copper / minimum filled width | 0.50 /0.20 mm |
| Via diameter / drill | 0.60 /0.30 mm, through only |
| Zone thermal gap / spoke | 0.30 /0.30 mm; explicit solid joins at narrow power lands/EP |

Ordinary two-layer FR4,1.6 mm and1 oz copper are the prototype fabrication assumptions. No blind/buried/microvias, impedance-control order or process-minimum geometry is required. ENIG is recommended for flat small DPY lands/manual rework; no supplier dependency. Final artwork/drills use the original upper-left plot datum; mounting holes are explicitly NPTH.

**CONFIRMED BY DESIGN/DRC — footprint review PASS:** manufacturer mechanical drawings, custom pattern pin numbering, drills/courtyards and insertion/shaft directions are reviewed in [footprint-review.md](validation/m7c/footprint-review.md). The original M6 USB-land trim and corrected pot-numbering are retained. DNP J3 remains on-board but unpopulated; J5/J6/J8 are excluded terminal maps; SW2 remains off-board without a phantom footprint.

**CONFIRMED BY CAD:** regenerated conservative body envelopes from the final native placement pass the frozen enclosure/cell/cradle checks. Shafts at CAD(20,52,12.5)/(20,26,12.5),18 mm knobs, USB lower-right, headphone lower-left, J10 thumb harness, insulating forks and CT1/CT2/RV2/RV4 access are unchanged. Cell/cradle collisions=0; enclosure corner-to-loop clearance16.775 mm. OpenSCAD assembly CSG and six fit-part STL exports pass; they do not redesign mechanics. Final STEP exports and reopens through OpenCascade, with all155 model-bearing fitted component instances accounted for. [Fit evidence](validation/m7c/mechanical-fit.json) and [STEP evidence](validation/m7c/step-validation.json) retain limits. Physical fit/ergonomics remain unverified.

## Release package and assembly

[hardware/fabrication/rev-a/](../hardware/fabrication/rev-a/README.md) contains separated Gerbers/drills, nine-file PCB-only ZIP, stencil paste, front/back assembly PDFs, schematic PDF, final STEP, XML/IPC netlists, BOM/CPL and reports. The Gerber archive excludes sources/reports/paste; CRC, file hashes and separate PTH/NPTH contents are checked. Editable native KiCad sources remain authoritative.

[BOM_REVA.csv](../hardware/BOM_REVA.csv) includes178 electrical entries,156 purchasing items:143 SMT candidates,12 manual on-board parts,1 off-board SW2. Eighteen test pads are PCB features, not purchased parts. DNPs are explicit. C48/C49/C50 release notes correct stale device names to U11/U9/U10 bypass respectively; values, MPNs and source schematic metadata are unchanged. Lifecycle/stock not independently verified is labeled honestly; no procurement occurs.

Generic positions include all155 fitted purchased PCB parts; SMT CPL excludes manual/DNP/off-board features. JLC files contain only the matching subset with known LCSC IDs, not guessed replacements for the whole board. Bottom-left CPL datum is X=KiCadX−100,Y=260−KiCadY; native rotation and side are checked against land coordinates. Assembly-service tape/library pin1 conventions still require a setup check. Manual placement covers U1 EP, pots, trimmers and mechanical connectors. Antenna/frame/cell/foil are separate manual construction per the unchanged mechanical BOM.

Recommended order: low-profile SMT and manual U1 EP; inspect power/protection and test with remaining stages isolated or not yet fitted; complete RF/QSD/VFO then analog/audio; fit THT controls/connectors; clean and board-only bring-up; insulated pack/NTC; loop/frame; E-whip and J10 switch; removable shielding; enclosure and installed retune. Trim tails to≤0.5 mm and avoid trapping electronics beneath adhesive foil. Detailed procedures are [BRINGUP_REVA.md](BRINGUP_REVA.md) and [ACCEPTANCE_REVA.md](ACCEPTANCE_REVA.md).

## Reproduction and remaining risks

```sh
/usr/bin/python3 scripts/finalize-m7c.py               # preview only
/usr/bin/python3 scripts/verify-m7c.py --output docs/validation/m7c
/usr/bin/python3 scripts/review-m7c.py --output docs/validation/m7c
/usr/bin/python3 scripts/release-m7c.py
/usr/bin/python3 scripts/verify-release-m7c.py
sha256sum -c docs/validation/m7c/reference.sha256
```

KiCad10 libraries, system Python pcbnew/Pillow, OpenSCAD and ImageMagick are required. `review-m7c.py --openscad PATH` accepts an installed executable; a temporary extracted OpenSCAD was used in this session, not installed into the project. Historical milestone verifiers apply to their corresponding checkouts. Export timestamps/PDF metadata may differ; native routing/placement and archive-member/source hashes are checked.

**TO BE VERIFIED ON REV-A HARDWARE:** actual loop L/Q/parasitics/CT1 coverage/coupling/loading; real I/Q/image response/noise/sensitivity/overload; pot taper/tracking/feedthrough; VFO startup/drift/tuning; clock/QSD pickup and self-radiation; E-whip phase/JFET spread/V/R rear null/pops; headphone stability/power/leakage; installed enclosure detuning; protection47 kΩ VM behavior; charge thermal foldback, NTC contact/threshold/lag; current/runtime; physical control/plug/carrier fit, grip/reach/mass/balance. The hard10 m interference test and PRX80/PRX80S/Spätzle comparative goals are acceptance tests, not achieved claims. No Rev-B work, orders or added features occur.
