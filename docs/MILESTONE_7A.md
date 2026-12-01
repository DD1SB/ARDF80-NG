# Milestone 7A — critical routing, partial Rev-A layout

M7A routes the frozen receiver's sensitive circuits on the corrected M6 **40 × 160 × 1.6 mm, two-layer** board. Baseline: `c52de85667cf312ceba230919261e161faacf84b`. **M7 is not complete and this board is not fabrication-ready.** Audio/phasing, charging, battery protection and the lower-board supply feeds remain unfinished. No fabrication package or order is produced.

## Scope and evidence

**CONFIRMED BY DESIGN/DRC:** KiCad 10.0.6 parses the native board; ERC has **0 errors/0 warnings**, complete physical DRC has **0 errors/0 warnings**, and native schematic/PCB parity has **0 violations**. All checks remain enabled, with no exclusions. A separate connectivity traversal audits **252 critical pads on 56 nets**, including the local supply/ground endpoints, and finds **zero missing M7A connections**. Single-pad declared NC nets, such as the unused divider complement and J4 spare, require no tracks.

The global DRC retains **136 unconnected items** on **40 nets** for M7B. These are reported as errors by the full-board unconnected check; they are deliberately visible unfinished work, not suppressed violations. Shared supply/ground nets are audited at their M7A endpoints; their lower-board source connections and M7B consumers remain pending. The receiver cannot yet operate from its onboard power system.

[Validation summary](validation/m7a/summary.json), [ERC](validation/m7a/erc.rpt), [complete DRC](validation/m7a/drc.rpt), [pad-level connectivity](validation/m7a/connectivity.json), [remaining connections](validation/m7a/remaining-unrouted.json), [remaining counts by net](validation/m7a/remaining-unrouted.csv) and [XML netlist](validation/m7a/netlist.xml) retain the evidence. Every native schematic, project configuration, assigned footprint and mechanical source remains byte-identical to corrected M6. All five immutable reference files and their path set match [recorded hashes](validation/m7a/reference.sha256).

| Copper statistic | M7A |
| --- | ---: |
| Explicit track segments added | 569 |
| Through vias, 0.60 mm land / 0.30 mm drill | 181 |
| Ground vias, included above | 52 |
| Total track length, all trees/branches | 2127.457 mm |
| Copper zones | 2, both protected ground |
| Additional pour-only keepouts | 5 |
| Critical missing connections | 0 |
| Global pending connections | 136 |

The tracks are explicitly hand-planned polylines in [route-m7a.py](../scripts/route-m7a.py); no global autorouter or signal-path search was used. The script reproduces the native PCB byte-for-byte from the corrected-M6 commit, including deterministic copper UUIDs. It creates only a review preview by default. [Local placement audit](validation/m7a/local-placement-changes.json) records 46 permitted unlocked passive/test-pad adjustments. No active IC, mechanically locked part, connector, pot, mounting hole or alignment adjuster was moved. Component/footprint/pin parity and fitted courtyard checks pass.

## RF input and QSD

W1 is a top-layer tree from J4.1 to CT1, C11 and R12, with **zero signal vias**. Its ground returns connect locally into protected ground. The fixed connector/trimmer spacing determines the main conductor length; no noisy signals traverse this region. Small bottom-pour exclusions under the W1 conductors reduce added plane capacitance. R12 remains replaceable and CT1 access is unchanged.

W_RX uses the direct diagonal bottom-layer corridor from J4.3/4 to RV3's frozen RF gang. RV3 remains directly PCB mounted; its AF gang is left for M7B. The wiper route crosses directly to U4.7 and R15; the return goes to U4.9 and R16. There is no external RF harness or perimeter detour for this RF structure. Protected ground surrounds the corridor; the far-right clock corridor starts below the RF pot. The original attenuation values and pad numbering are unchanged.

C16/C18/C19/C17 are arranged in a row immediately above U4, following the upper-bank pin order. Corresponding sample traces use short top-layer fanout. Two explicit bottom-layer crossovers tie opposite switch banks to the appropriate phase nodes without swapping the frozen I/Q mapping. C14/C15 sit at U4's supply/enable end with local ground drops. No unrelated signal crosses the sampling interior.

[RF/QSD close-up](validation/m7a/rf-qsd-closeup.png) and [loop-input close-up](validation/m7a/loop-input-closeup.png) show both layers.

## Raw I/Q and first amplifiers

The four raw outputs use the western quiet corridor to U7/U8, away from the eastern clock column. Short layer changes pass the existing CT2/RV2 through-hole geometry and the gain-bridge connections. This corridor must remain reserved for quiet baseband in M7B; it is not spare power/audio routing space. U7/U8, R35–R40 and C35–C37 are fully connected, including local supply/ground. The first-stage output trees terminate at R43.1/R45.1/C42.1/C43.1, the existing M7B passive inputs. Nothing downstream of those pads is routed.

**DESIGN ASSUMPTION:** comparable western paths, MOS inputs and the existing approximately 413 Ω raw-node source estimate make exact trace-length matching unnecessary at audio frequencies. The frozen first-amplifier zone is approximately 50–60 mm below the QSD, so these are longer than a compact square-board implementation. They contain no adjacent clock run, but are not claimed to be noise-qualified. Aggregate copper lengths, including bank ties and test branches, are I+94.17, I−128.80, Q+111.98 and Q−133.60 mm; these are **net-tree totals**, not input-pair length/skew measurements. No artificial meanders were added. [Per-net statistics](validation/m7a/routing-statistics.json) make the tradeoff reviewable. Pickup and I/Q balance require hardware verification.

QSD_VCM remains the local R13/R14/C12/C13 infrastructure. It is not connected to the later audio reference. The first differential amplifiers retain their original common-mode behavior; no raw-node shunts or value changes were added.

## VFO and clocks

The BC847B Colpitts oscillator, varactor, C0G capacitors and CT2 are fully routed. The tank tree stays on F.Cu with **zero tank vias**. R19/C20/C21 provide the existing filtered oscillator supply. RV1 and RV2's DC tuning connections are complete. Local bias/emitter crossovers occupy B.Cu; digital routes do not pass beneath the tank. The CT2 branch has unavoidable length set by the frozen alignment position, so a narrow bottom-pour exclusion follows it instead of removing ground under the entire oscillator.

The analog pickoff leads downstream to U6. R28 remains next to the buffer output. Master clock runs directly into U5; TP13 was moved locally to **(37.5,82.5)**, directly on that trace, eliminating a long north-going test stub beside S1. R29/R30 are at the divider-output end, followed by the dedicated eastern select corridor. Necessary layer crossings are explicit; top protected-ground fill supplies an opposite-layer return for bottom-layer clock runs.

The immutable feedback/pin map is audited independently:

- U5.5 → R29 → S0 → U4.14.
- U5.9 → R30 → S1 → U4.2.
- U5.8 complement → R31 → U5.2; U5.5 → R32 → U5.12.
- Both clocks receive the same buffered master. All asynchronous inputs remain tied high.

The verified state progression is **S1,S0: 00 → 01 → 11 → 10 → 00**. Each decoded select state lasts 25% of the receive cycle. As documented in M2/M3, the double-balanced two-bank switch arrangement connects each storage capacitor during two complementary states; its capacitor connection duty is 50%. Routing changes neither relationship.

[VFO/clock close-up](validation/m7a/vfo-clock-closeup.png) records the tank, buffer, feedback, dampers and return geometry.

## E input and V/R injection

J9 → D4 → R58 → Q3 gate is entirely top-layer and has **zero signal vias**. D4 is immediately beside the interface, and R57's 1 MΩ gate return is local. No clock, VFO or switch-harness route enters the high-impedance input area. Clean away flux and handling contamination around D4/R58/Q3/R57; coating must be chosen with leakage and capacitance in mind during prototype evaluation, not added as an assumed cure.

Q3 follower, C52/bias, Q4 driver, Q5 cascode, RV4 and the local switched rail are complete. Driver/current paths remain separate from the gate input. J4.5 is **W_VR HI/dot**, J4.6 is **W_VR LO**; neither is grounded or reversed to simplify routing. Frozen M5 winding polarity remains authoritative. J10 stays at (7,48), and SW2 remains off-board:

| J10 | Existing connection |
| --- | --- |
| 1 | 3V0_A supply for switch |
| 2 | VR_FEED, switched stage feed |
| 3 | VR_WIND_HI, winding contact |
| 4 | VR_3V, switched rail/winding contact |

Use the corrected-M6 short, restrained four-wire side-button harness. Pair 1/2 and 3/4 where compatible with the switch terminals; keep it beside the western button exit, away from J9/gate, W1 and clock lines. Do not drape it across the PCB. The internal switch/harness remains a hardware EMC risk; no debounce or speculative filtering was added.

[E-antenna/V-R close-up](validation/m7a/e-antenna-vr-closeup.png) shows injection and harness branches.

## Protected return and keepouts

Both pours connect solely to **/BATT_PROT_N**. The provisional B.Cu plane covers relative **X0.3–39.7, Y0.3–124 mm**; about **3636.37 mm²** is filled after clearances/keepouts. A local F.Cu ground zone covers the clock corridor **X30.5–39.7, Y66–101.8**, about **183.97 mm²** filled. Local pad returns plus three additional clock-area stitches join both layers. The two pours are one protected-ground network, not split analog/digital grounds. A short top ground bridge around the W1 exclusions prevents an isolated resonator return; the C31 return lands in connected ground rather than a small isolated bottom pocket.

Bottom-pour-only exclusions, board-relative millimetres:

| Region | X | Y | Purpose |
| --- | --- | --- | --- |
| W1 spine | 8.5–9.5 | 4.7–31.7 | High-impedance resonant conductor |
| W1 capacitor branch | 3.55–9.5 | 26.5–27.5 | CT1/C11 branch |
| W1 capacitor drop | 3.55–4.55 | 26.5–31.7 | Fixed-capacitor lead |
| CT2 tank branch | 9.5–22 | 72.3–73.1 | Long frozen alignment connection |
| Local VFO tank | 20.6–26.4 | 68.7–75.3 | Collector/LC/feedback junction |

These rules exclude **zone fills**, not the necessary analog crossovers; the independent audit additionally rejects clock routes in the sensitive regions on either layer. M7B must preserve both the quiet regions and actual return continuity. The lower plane boundary is provisional, with **no lower-board pour or global supply routing frozen yet**. Some existing B.Cu LDO-cap ground lands at that boundary touch the pour incidentally; their power circuit remains unrouted.

Raw negative **/01 Power/BATT_RAW_N** is still only Q1.1/U2.6/J2.2/C4.2, below Y124. It has no new track, via or zone. All physical shorts/clearances are checked; no raw/protected bridge exists in the routed board. Mounting holes remain isolated NPTH with the original copper keepouts. J4.7 remains the sole loop-shield termination; J4.8 remains NC. A PCB check cannot prove future external foil/wiring construction: never bridge the loop shield gap or add another foil/frame return. The enclosure shield remains a separate protected-ground contact at TP4, whose lower-board connection belongs to M7B.

## Rules, review and handoff

Sensitive tracks use 0.20 mm, other local branches 0.25 mm; minimum electrical clearance is 0.20 mm, ground-fill clearance 0.25 mm, thermal gap/spoke 0.30 mm, and ordinary through vias 0.60/0.30 mm. Existing mounting keepouts and board-edge rules are retained. No fabrication minima, blind/buried vias or microvias are used. The many explicit crossovers reflect the narrow, mechanically frozen two-layer geometry; via count alone is not a noise/performance validation.

[Front copper PDF](validation/m7a/front-copper.pdf), [back ground PDF](validation/m7a/back-ground.pdf), corresponding SVG/PNG files and the close-ups are native copper plots. Black denotes copper; the front review also includes F.Fab body/reference graphics. Crowded fabrication-layer text is not finalized assembly/silkscreen labeling. No Gerber, drill, CPL, fabrication ZIP or manufacturing BOM was generated.

Reproduce/check from repository root:

```sh
/usr/bin/python3 scripts/route-m7a.py
/usr/bin/python3 scripts/verify-m7a.py
/usr/bin/python3 scripts/export-m7a-review.py
sha256sum -c docs/validation/reference.sha256
```

Default outputs stay under ignored `build/m7a/`. Validation never changes native sources. The native PCB is the review authority; preview files from the aborted full-M7 attempt are not inputs.

M7B must preserve:

- Locked corrected-M6 positions, access to CT1/CT2/RV2/RV4, the 18650 envelope and all control/harness geometry.
- W1/RF attenuation/sample copper, I/Q fanout and quiet western corridor; no headphone/charging current through these returns.
- VFO tank exclusions and protected local return; no clock beneath it or beside E input.
- Source dampers, divider polarity/state map and clock-corridor return fill/stitches.
- Raw-cell separation, single loop-shield return and isolated mounting hardware when extending ground into the power section.
- Visible unfinished nets. Route lower source feeds, reference/phasing/audio, charger/protection and TP4 deliberately, then re-run complete DRC/parity and the targeted M7A audit. Do not bypass missing connections with exclusions.

**TO BE VERIFIED ON REV-A HARDWARE:** RF-path/loop parasitics and attenuation law, sampling artifacts/I-Q balance and first-stage pickup, VFO startup/tuning/drift/pulling, clock feedthrough/self-radiation, E-input leakage/static protection, V/R injection phase/null/transients, and the effect of the complete ground/foil/battery/hand geometry. No measured RF, sensitivity, rejection, directional or self-radiation performance is claimed. M1–M5 electrical feature freeze and corrected M6 mechanics remain intact; no Rev-B work is started.
