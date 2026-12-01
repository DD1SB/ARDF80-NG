# Milestone 7B — complete Rev-A routing, release pending

M7B completes the **136 connections left by M7A**, baseline `e094ef40b88e79c1e09c440218af19eb7e0bb917`. The native **40 × 160 × 1.6 mm two-layer** PCB has **zero global unrouted electrical connections**. **M7 is incomplete and Rev A is not fabrication-released.** M7C owns final copper/manufacturing/assembly/mechanical review and release outputs. No Gerbers, drills, fabrication ZIP, CPL, supplier release or hardware order is produced here.

## Evidence and preserved freezes

**CONFIRMED BY DESIGN/DRC:** KiCad 10.0.6 reads the native board and schematic. All-check ERC reports **0 errors/0 warnings**; full PCB DRC, including native schematic parity, reports **0 physical errors/0 warnings/0 unconnected items/0 parity violations**. No exclusions or disabled checks are used.

The independent audit checks **447 numbered electrical pads on 103 nets**, including declared NC and DNP reservations, against the exported schematic pin map and connected copper. The original **252 M7A critical pads on 56 nets** remain connected. All **569 committed M7A track segments and 181 vias** retain their UUID, net, coordinates, layer, width and drill. No M7A signal route is changed. Additional protected-ground bridges restore returns where new ordinary routing divides filled copper.

Native schematic/project/library files, every assigned footprint source and the editable corrected-M6 mechanical sources remain byte-identical to M7A. Board outline, holes, locks, control/connector/alignment positions and all existing rule-area geometries are preserved. [Nineteen unlocked passive-placement changes](validation/m7b/local-placement-changes.json) improve ordinary feedback, bypass and supply routing; no active IC or existing routed endpoint moves. R11/C10 move to the clock-supply boundary, while the B.Cu LDO capacitors move beside the actual regulator pins. Part values, pin numbering, attenuation law and receiver features are unchanged; existing BOMs remain applicable.

| Statistic | M7B addition | Final board |
| --- | ---: | ---: |
| Explicit track segments | 1206 | 1775 |
| Through vias, 0.60/0.30 mm | 132 | 313 |
| Ground vias, included above | 18 | 70 |
| Track length, all branches | 1197.801 mm | 3325.258 mm |
| Pending electrical connections | −136 | **0** |
| Copper zones | 1 new; B.Cu extended | 3, all protected ground |

Segment counts include the short collinear/45° sections of ordinary obstacle-avoiding routes; they are not counts of independent schematic connections. Sub-micron rounding stubs are omitted.

[Summary](validation/m7b/summary.json), [ERC](validation/m7b/erc.rpt), [DRC](validation/m7b/drc.rpt), [critical connectivity](validation/m7b/connectivity.json), [all-net connectivity](validation/m7b/all-net-connectivity.json), [remaining count](validation/m7b/remaining-unrouted.json), [net statistics](validation/m7b/routing-statistics.json), [XML netlist](validation/m7b/netlist.xml) and [source/reference hashes](validation/m7b/reference.sha256) retain the evidence. All five immutable reference files and their path set are unchanged.

## Routing method and audio

[route-m7b.py](../scripts/route-m7b.py) starts from the committed M7A board. Phasing, summing, headphone and important local return/bypass connections are explicit polylines. Bounded, per-net obstacle-aware assistance was used for remaining ordinary feeds, controls and charging connections, with declared corridors and widths; it never ripped up M7A copper or ran a whole-board rerouter. The reviewed [route plan](../scripts/m7b-route-plan.json) is replayed by default. Native KiCad DRC independently validates the generated geometry. The optional `--search` produces development candidates under ignored `build/`; those are not automatically installed or released.

The differential LP/HP resistor/capacitor networks use short local connections into U9, with deliberate B.Cu crossovers where component pin order requires them. First-amplifier input lands R43/R45/C42/C43 and all upstream raw I/Q copper stay fixed. Precision values and the lower-sideband summing polarity are unchanged. U10's summer and headphone feedback occupy the lower analog area; no master clock/select route enters these networks.

RV3's AF gang is connected without touching its RF gang: pad 6 receives AC-coupled audio, pad 4 the buffered reference, and pad 5 feeds the final level-controlled amplifier. The reference and wiper use the inner eastern corridor; the low-impedance audio feed needs the outer corridor around the frozen controls/clock copper. Local divider and bypass nodes remain beside U11. The long pot-reference conductor carries buffered reference, not the high-impedance divider node. **DESIGN ASSUMPTION:** low source impedance and opposite-layer protected returns limit pickup; proximity to the clock corridor remains a hardware risk, not a noise qualification.

The headphone stage uses 0.35–0.40 mm output conductors through unchanged R56/C47 to J7. Tip is AC audio, ring protected ground, sleeve NC: ordinary stereo capsules remain series-connected. The output and its plane return stay in the lower board; there is no headphone-current route through W1, the VFO tank or raw I/Q. No volume control is added.

## Supplies, charging and protection

One TPS7A20 remains the receiver regulator. C5/C6 sit at its input and C7/C8 at its output on B.Cu. The output feeds separate R10 analog and R11 clock branches. The upper M7A trees are fed at their existing supply vias; no clock load is fed through an analog bypass node. U9/C49 have a separate quiet feed from the analog tree; U10/C50 use a lower branch. U11/C48/C51 and the reference divider are local to their load. Every active IC's supply, bypass and protected return is connected; M7A bypass routes remain intact.

Receiver feeds normally use **0.35 mm**, switched/LDO paths **0.40 mm**, charge/cell/common-drain paths **0.60 mm**, ordinary signals **0.25 mm**. Fine-pitch USB escape necks use **0.20 mm CC / 0.25 mm VBUS** for short distances before widening. M7A's 0.20/0.25 mm tracks remain unchanged. Minimum clearance is 0.20 mm; pour clearance 0.25 mm; thermal gap/spoke 0.30 mm; board-edge clearance 0.50 mm. No fabrication-minimum vias, blind/buried vias or microvias are used.

USB/CC, TP4056, LEDs and protection stay in the lower power region. USB is charging-only; unused data contacts retain their original explicit NC nets. RPROG remains **3.3 kΩ / approximately 0.364 A nominal**. U1's ground/exposed pad has solid top protected-ground copper and **four thermal through vias** to bottom copper. Narrow power-region ground lands use explicit solid joins instead of starved thermal spokes; this changes copper connections, not DRC severity. **TO BE VERIFIED ON REV-A HARDWARE:** thermal regulation, enclosure heating and NTC response. M7C must review thermal-via tenting/finish and paste/assembly details before release; full nominal charge current is not thermally guaranteed by connectivity checks.

RT1/R4/R5/U1 TEMP are connected with the unchanged values and thermal-contact concept. Charging current, cell positive and the switched receiver positive stay below the sensitive circuits. The DNP J3 positive reservation is also routed, so no unfinished PCB island is hidden by its DNP status. The physical switch still controls the receiver's intended positive rail; charger connectivity does not bypass it.

The independent protection audit verifies:

- **Raw negative:** only J2.2, Q1.1, U2.6 and C4.2.
- **Protected negative:** Q1.3 and every receiver/charger/USB-ground return.
- Q1.2/5 common drains, Q1.4↔U2.3 charge gate and Q1.6↔U2.1 discharge gate retain the frozen pin map.
- Cell positive, U1 BAT, SW1, regulator VIN/EN and VM/VCC sense networks match the schematic.
- USB shell/ground lands and **TP4** are protected ground; no raw-to-protected copper bridge exists.

Use the simple insulated two-wire 1S 18650 assembly with onboard protection authoritative. Cell can/tab metal must not touch foil or mounting hardware. Connectivity/DRC proves PCB separation, not future pack insulation or external wiring. Keep receive off and disconnect charging USB for receiver qualification.

## Protected return and current-path review

B.Cu protected ground extends through relative Y159.7 mm, with **4338.450 mm²** filled after clearances. The existing F.Cu clock return remains, with **100.834 mm²** filled; ordinary control feeds reduce its fill area. A lower F.Cu zone starts at Y104 and provides **1119.297 mm²** of protected return. All filled regions are electrically connected through ground pads, existing/new vias and explicit bridges. These are one protected-ground network, not separate analog/digital islands. Final whole-board pour review remains M7C work.

All five M7A W1/CT2/tank **pour-only exclusions** are unchanged. No raw-negative zone is added. Isolated NPTH mounting holes retain their original copper keepouts. J4.7 is the sole external loop-shield terminal; TP4 is the separate electronics-foil contact. Both are protected electrically, but the external loop foil must have exactly one return and its deliberate gap. Never add another loop/frame/foil return through enclosure hardware.

The return review identifies these paths:

| Current | Intended return geometry |
| --- | --- |
| Charger/cell | Lower USB/U1 protected copper to Q1 protected source; through FETs to raw cell negative, confined to the lower region |
| Headphones | J7 ring through lower planes to the U10/C50 region; output signal stays below the first amplifiers |
| Clock | Existing local bypass drops and opposite-layer clock return, then protected plane; separate R11 positive feed |
| RF/QSD/first I/Q | Preserved local returns and western quiet corridor; added ground bridges reconnect first-amplifier pockets to lower fill |
| VFO | Preserved local filtered supply/returns and tank exclusions; a short added ground bridge connects the emitter-return pocket to C27 ground |
| Phasing/reference | Local U9/U11 bypass and lower analog return; no charger/headphone trunk is intentionally threaded through these nodes |
| V/R driver | Existing local stage/winding return and bypass, separate from its gate input; source feed completed through the analog tree |
| LDO | Explicit protected return joins its formerly enclosed B.Cu pocket and input-cap ground to the output-side protected copper |

**CONFIRMED BY DESIGN/DRC:** no return fragment is left unrouted; no high-current trace uses the RF/VFO/raw-IQ corridors. **DESIGN ASSUMPTION:** local bypassing and plane/bridge impedances sufficiently confine clock/headphone currents. DRC does not establish RF return impedance or absence of audible coupling. In particular, the narrow board needs several local return crossovers around the LDO; M7C must review these and thermal spreading rather than treating a zero ratsnest as performance evidence.

J10 and all four V/R PCB-side switch nets remain M7A copper. Use the same restrained ≤25 mm off-board harness beside the thumb exit, pairing **1/2 and 3/4** where compatible with the DPDT terminals. Keep it away from gate/W1/tank/clock routes. SW2 remains off-board; no PCB switch or filtering is added.

## Review outputs and M7C handoff

[Front copper PDF](validation/m7b/front-copper.pdf), [back ground PDF](validation/m7b/back-ground.pdf), corresponding SVG/PNG plots, [audio/power](validation/m7b/audio-power-closeup.png), [charger/protection](validation/m7b/charger-protection-closeup.png), [control feeds](validation/m7b/control-feeds-closeup.png) and [colored ground-domain review](validation/m7b/ground-domain-review.png) show the native copper. F.Fab text is review context; silkscreen/assembly readability is not finalized here.

Reproduce from repository root:

```sh
/usr/bin/python3 scripts/route-m7b.py
/usr/bin/python3 scripts/verify-m7b.py
/usr/bin/python3 scripts/export-m7b-review.py
sha256sum -c docs/validation/reference.sha256
```

Default outputs stay under ignored `build/m7b/`. The committed native PCB is authoritative. [verify-m7b.py](../scripts/verify-m7b.py) checks frozen M7A geometry, mechanical anchors, reference path/hash integrity, schematic pad parity, native DRC/ERC, all-net connectivity, protection/shell/shield domains and the unchanged Johnson sequence **00→01→11→10**. Replaying the reviewed plan reproduced the native PCB **byte-for-byte**, recorded in [reproducibility.json](validation/m7b/reproducibility.json). Checks do not mutate native sources.

M7C must preserve M7A copper and corrected-M6 controls, holes, insertion vectors and CT1/CT2/RV2/RV4 access. It still needs final ground/thermal/solder-mask/paste/silkscreen/assembly review, mechanical export/fit verification, fabrication/BOM/CPL outputs and bring-up/acceptance documents. All previous hardware questions remain: supply/protection/NTC behavior, charging heat, analog/reference noise, headphone stability/transients, pot tracking, clock coupling/self-radiation, actual loop/attenuation loading, VFO stability and V/R balance. No measured receiver performance is claimed and no Rev-B work is started.
