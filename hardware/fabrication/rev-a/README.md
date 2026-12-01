# ARDF80-NG Rev A — PROTOTYPE release

**HARDWARE VALIDATION PENDING.** These files release the frozen first-article design for fabrication, not production or measured RF performance. No hardware has been ordered or supplier submission made. Source history and reviews are in [MILESTONE_7C.md](../../../docs/MILESTONE_7C.md). This active package includes the controlled **J7 XKB PJ-324M0 / C2884986** substitution; current verification is [the J7 review](../../../docs/J7_PJ324M0_REVA.md) and `docs/validation/j7-pj324m0/`. The current [service-label/battery patch](../../../docs/REVA_SERVICE_PATCH.md) and `docs/validation/service-patch/` supersede the earlier cell-end clearance and service artwork only.

| Output | Purpose |
| --- | --- |
| `ARDF80-NG_RevA_Gerbers.zip` | PCB-only: seven normal artwork layers +separate PTH/NPTH Excellon drills, nine files; no source/report/stencil files |
| `gerbers/` | Individual final Gerbers and KiCad job description |
| `drill/` | PTH/NPTH drills and PDF drill maps |
| `assembly/stencil/` | F/B paste Gerbers; separate from PCB ZIP |
| `assembly/ARDF80-NG_RevA_front-assembly.pdf` | Four enlarged component-side placement maps plus rear Silk/Fab service pages |
| `assembly/ARDF80-NG_RevA_back-assembly.pdf` | Mirrored component-side map plus rear Silk/Fab pages; only U3/C5–C8 fitted on back |
| `assembly/ARDF80-NG_RevA_service-labelling.pdf` | Rear-face service Silk and full connector Fab maps |
| `assembly/ARDF80-NG_RevA_schematic.pdf` | Complete hierarchical schematic |
| `mechanical/ARDF80-NG_RevA.step` | Final component/board STEP; exported and re-import checked |
| `bom/BOM_REVA.csv` | Frozen per-reference purchasing/assembly/DNP metadata; same as `hardware/BOM_REVA.csv` |
| `position/positions-all-fitted.csv` | All155 fitted purchased on-board parts, including manual parts |
| `position/CPL-SMT.csv` |143 SMT candidates only; excludes manual/off-board/DNP/PCB features |
| `bom/BOM_JLCPCB.csv`, `position/CPL_JLCPCB.csv` | Supplemental matching subset with known LCSC identifiers only; not a complete turnkey order |
| `reports/` | ERC/DRC, XML/IPC connectivity, statistics, drill report, reference hashes and release manifest |

Use **two-layer FR4,40×160×1.6 mm, nominal1 oz copper**, soldermask both sides. ENIG is recommended for the flat tiny DPY lands and rework; no impedance-controlled stack or exotic vias are required. Actual minimum routing clearance0.20 mm; sensitive tracks0.20 mm, ordinary0.25 mm, supplies0.35–0.40 mm, charge/cell0.60 mm with short USB necks. Through vias0.60/0.30 mm; zone clearance0.25 mm. Maintain the drawn localized copper keepouts. J7 pads alone use an explicit 0.25 mm copper-to-edge rule beside the frozen lower corner; all other pads retain 0.5 mm. Four mounting holes are **isolated3.2 mm NPTH**, not plated or grounded. No panel outline or enclosure-driven changes are authorized by this package.

U1's grounded exposed pad has four plated through thermal vias, tented on the bottom. They are **not filled/capped via-in-pad**; U1 is assigned manual assembly with controlled preheater/paste and EP inspection. Stencil windows total5.1604 mm² over7.953 mm² EP. Do not assume tenting prevents all solder loss or that the unmeasured enclosed thermal path sustains nominal charge current. Verify actual paste print/reflow and charge temperatures on the first article.

Generic CPL uses the **board lower-left** datum,+X right,+Y up: X=KiCadX−100,Y=260−KiCadY. Gerbers/drills retain the original **upper-left** plot origin,+Y up, so CPL Y=Gerber Y+160 mm. Native KiCad rotations are modulo360; bottom X is not negated. Side is explicit. Recorded pin/cathode land coordinates provide orientation spot checks; the assembly service must confirm its library/tape zero before loading reels, especially D1/D2,D3,D4,Q1,U2,U3 and custom patterns. Never guess missing supplier IDs or silently substitute pinout/package variants.

Assembly categories:

- **A — SMT candidates (143):** normal low-profile passives/ICs, plus tiny DPY D4. Assembly service optional; microscope/manual assembly remains possible with suitable tools.
- **B — manual board assembly (12):** U1 exposed pad; RV1/RV3; CT1/CT2/RV2/RV4; J2/J4/J7/J9/J10. J1 and SW1 are SMT candidates with through-hole mechanical stakes/pegs requiring process inspection. U3/C5–C8 are backside SMT candidates.
- **C — off-board/manual wiring:** SW2 momentary DPDT, four restrained J10 wires, insulated two-wire18650 assembly/thermal contact and removable enclosure foil. No old M6 PCB switch is present.
- **D — antenna/frame:** unchanged indexed6/1/3 windings, gapped loop copper shield with one J4.7 return, short E-whip and insulating attachment forks. Use the [current LiYY frame construction guide](../../../docs/ANTENNA_REVA.md) for wire and fasteners.

J3 is intentionally on-board DNP; J5/J6/J8 are DNP board-excluded terminal maps. Bare test pads are not purchase/CPL items. No accidentally unpopulated required part is intended. The generated `KiCad-source-BOM.csv` metadata is included for traceability; `BOM_REVA.csv` is the assembly/purchasing authority and corrects three stale bypass-description device names only. Stock/lifecycle not independently verified is labeled; verify exact sourced parts when procurement is later authorized.

Recommended assembly sequence: low-profile SMT and manual U1 EP; inspect/test charger/protection/LDO before connecting a real cell; complete RF/QSD/VFO then analog/audio; remaining THT/control/connectors with appropriate staged power access; clean and perform board-only bring-up; install insulated pack/NTC, loop/frame, E antenna/J10; connect removable foil at TP4 and close grip; repeat alignment and installed tests. See [bring-up](../../../docs/BRINGUP_REVA.md) and [acceptance](../../../docs/ACCEPTANCE_REVA.md). Keep receiver off while charging; USB disconnected during RF acceptance.

Cell can/raw negative must not touch enclosure foil or hardware. Mounting forks are insulating; trim THT tails≤0.5 mm. J7 PJ-324M0 pin5=HP_AC, pin1=protected ground and threaded bushing, pin2=sleeve floating, pins3/4=unused NC switches. Keep foil at least3 mm from its complete body/barrel/nut: TP4 must remain the sole deliberate enclosure-foil bond. Loop foil gap and single physical return remain distinct from continuous enclosure foil at TP4. Pair J10 harness1/2 and3/4 where compatible, ≤25 mm, mechanically restrained away from E-gate/W1/tank/clock. Normal controls remain frequency, attenuation/level, momentary V/R and headphones.

The release manifest hashes individual files; the Gerber archive manifest independently checks archive contents/CRC. Editable KiCad and mechanical sources remain in their original directories. No Rev-B work or performance certification is part of this release.

J7 remains manual assembly, present in all-fitted positions and excluded from SMT/JLC CPL. Use the recessed1.2 mm plastic panel seat (6.6 mm hole,14 mm recess), nut≤10 mm OD/≤2 mm thick, no added washer. Check real supplied nut/thread fit and the corrected nominal2.00 mm cell-end gap before assembly; remove the nut for board service. Procurement BOM is provided at `bom/BOM_PROCUREMENT_REVA.csv`. The original service artwork/assembly refresh used `label-service-reva.py`, `verify-service-reva.py` and `release-service-reva.py` against private Git baselines. Use the [public export and check commands](../../../docs/VERIFICATION.md) to reproduce the board artwork and drills. Measure the complete insulated/tabbed pack (≤19.0×67.0 mm); install compliant end foam, never rigid spacers. The PCB/NTC and all jack/foil geometry remain fixed.

The board artwork and population in this package correspond to the service-labelled Rev A. The subsequent LiYY frame changes affect the enclosure and windings. In this public package, `reports/source.sha256` covers the electrical project and libraries. The archived [service-patch source hashes](../../../docs/validation/service-patch/source.sha256) include the mechanical files as they existed at that milestone. The exported XML uses a repository-relative schematic path. [Current verification commands](../../../docs/VERIFICATION.md)
