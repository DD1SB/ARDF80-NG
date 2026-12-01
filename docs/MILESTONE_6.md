# Milestone 6 — electromechanical integration and PCB floorplan

M6 implements placement and reproducible mechanical interfaces for the **existing M5 electrical feature freeze**. The enclosure sits **inside** the loop; there is no extended handle below a top-mounted loop. The board has **no tracks, vias or copper pours**. This is not a fabrication release or a production enclosure.

**CONFIRMED** means manufacturer drawing information, native connectivity or conditional geometric arithmetic. **DESIGN ASSUMPTION** identifies proposed dimensions, materials and mass estimates. **TO BE VERIFIED ON PHYSICAL PROTOTYPE** includes actual part fit, FDM tolerances, handling, thermal coupling and all RF performance. A successful geometric export does not measure antenna inductance, loss or receiver interference.

## Primary configuration and editable sources

| Item | M6 decision / nominal dimensions |
| --- | --- |
| PCB | 90 × 100 mm, 1.6 mm FR4, two copper layers, 3 mm clipped corners |
| Enclosure | 98 × 108 × 56 mm; 2.5 mm walls; 6 mm outer corner radius |
| Primary battery | One insulated, factory/pre-tabbed 18650 pack; keyed JST-PH lead |
| Cell candidate | Molicel INR-18650-P30B, 3000 mAh; reserve 18.8 × 65.5 mm including wrapper |
| Loop | 219.6 mm winding mean diameter; 228 mm frame OD; 208 mm nominal clear ID; 18 mm axial depth |
| Controls | Upper-edge tuning and attenuation shafts; front-face momentary V/R thumb button |
| Service connections | Headphones lower left; USB-C and existing recessed power switch at bottom; battery rear |

The [JSON specification](../mechanical/m6-envelope.json), [OpenSCAD source](../mechanical/receiver-envelope.scad) and [generated parameters](../mechanical/m6-parameters.scad) are editable. The component envelopes derive from the **actual native placement**, rather than a second independent placement list. [Native KiCad board](../hardware/kicad/ardf80-ng.kicad_pcb), [front floorplan](validation/m6/floorplan-front.svg), [rear floorplan](validation/m6/floorplan-back.svg), [placement table](validation/m6/placement.csv), and [STEP board](validation/m6/board.step) provide the electronic/mechanical handoff. STEP local models are original, conservative body envelopes; they do not reproduce cosmetic details or complete terminal shapes. Stock KiCad models cover the other packages.

![M6 front and side integration envelope](../mechanical/m6-overview.svg)

PCB coordinates in this report are millimetres from its **top left**, +X right, +Y down. Native origin is (100,100). Mechanical coordinates centre the PCB at (0,0), +Y towards knobs, +Z towards the operator/front cover. F.Cu is Z=0; B.Cu is Z=−1.6. Case front is Z=27, rear Z=−29. Dimensions are assembly design assumptions until the first fit mockup.

The exported STEP uses the PCB drill origin with +Y upwards and KiCad's stackup/model Z datum. For importing it into the centred envelope, translate X by−45 mm and Y by+50 mm; register its front footprint-model anchors (currently Z=1.595 mm) with the envelope's Z=0 assembly datum. KiCad includes small model standoffs; use exact stackup/drawings when completing the tolerance stack. The SCAD board is a conservative1.6 mm envelope, not a replacement for the native PCB STEP.

## Battery, grip and serviceability

**CONFIRMED:** [Molicel's P30B drawing](https://www.molicel.com/wp-content/uploads/Product-Data-Sheet-of-INR-18650-P30B-80111-1.pdf) specifies 18.6 mm maximum diameter, 65.2 mm maximum length, 47 g maximum mass and 3000 mAh nominal capacity. Its documented charging temperature is 0–60 °C. The original M1 charging network and approximately 0.364 A charge current are unchanged; temperature trip accuracy must still be qualified.

**DESIGN ASSUMPTION:** compare a 21700 planning envelope of 21.7 × 70.5 mm and approximately 70–75 g with the selected 18650. The larger cell needs about 2.9 mm more depth and 5 mm more length, adds roughly 25 g, and offers runtime which this receiver does not require. It is **not** a second pack qualified in this enclosure. M5 estimates already give a 3000 mAh cell approximately 131 h typical normal listening /119 h continuously V/R pressed /62 h at the conservative current allowance, assuming 75% usable capacity. These are design estimates, not measured runtime.

The cell axis is vertical in the loop plane, centred behind the PCB at (0,0,−13), positive end towards the knobs. This puts its mass near the rotational centre and avoids an asymmetrical can near one loop edge. Nominal cell clearance to the rear inner wall is 4.1 mm. The cradle envelope is 25 × 76 × 23 mm, with insulated padded end stops and removable retaining caps. Two captive-nut ears attach it to the independent rear hatch; unplug J2 before removing the pack. No spring electrical contacts are used. Use an insulated pre-tabbed pack from the cell manufacturer/qualified pack assembler, strain-relieved into the keyed JST-PH housing, rather than soldering directly to a loose cell.

J2 on B.Cu is at (67,74), outside the cell-can projection. Keying prevents connector reversal **only when the harness is assembled correctly**: J2.1 positive, J2.2 raw cell negative. The protection circuit does not provide reverse-insertion protection. Verify harness polarity before mating. Keep the can, welded tabs and positive cap fully insulated. The cell's raw negative/can must never touch protected PCB/enclosure ground.

RT1 is at (45,50) on B.Cu, centred against the cell. A 0.9 mm component-height allowance and the selected cell position leave **1.1 mm** for the compressed electrically insulating thermal pad. A nominal 1.5 mm compliant pad compresses approximately 27%. The cradle has a local thermal-contact window. Specify a soft thermally conductive **electrically insulating** pad, not conductive graphite/metal foil. Trim every THT lead under the cell to **≤0.8 mm below the PCB** and inspect for sharp tips; the nominal nearest can-to-tail gap is 1.2 mm before the pack sleeve. Never use the sleeve as the sole defence against an abrasive solder tail.

The case is the grip: rear face rests in the palm, thumb reaches the front V/R button, and thumb/index finger reach the two upper knobs without moving the whole hand. Knob axes are 46 mm apart, allowing two ≤18 mm knobs and 28 mm edge-to-edge spacing. Rough mass planning is about **280 g**, with considerable uncertainty in printed parts, shields and controls. A simple central-mass model puts Z centre of mass about −2.2 mm, towards the hand; this is not a weighed model. Upper knobs/whip shift Y centre of mass slightly upwards. **TO BE VERIFIED ON PHYSICAL PROTOTYPE:** youth/small-hand reach, fast rotation, running retention, wet gloves, fatigue, actual mass/balance and cable snagging. Physical handling qualification is required before final enclosure detail.

## Controls and connector drawings

| Part | PCB / assembly position | Verified mechanical interface and clearance |
| --- | --- | --- |
| RV3 PDB182-K420K-103A2 | PCB (22,3.8), shaft towards upper edge | Direct PCB mount; 17 mm body diameter /11.5 mm depth, axis 12.5 mm above PCB; 6 mm 18-tooth shaft, 20 mm length; M7×0.75 bushing, 6.5 mm length |
| RV1 PTV09A-4020U-B103 | Panel carrier, shaft X=+23 /Z=12.5; J5 (57,10) | Original **rear-mount, bushingless** variant; 6 mm 40-tooth shaft, 20 mm length; reserve 11.4 ×6.8 ×11.4 mm body; three DC wires ≤30 mm |
| SW2 TL2230OAF140 | PCB (52,22); case front X=+7,Y=+28 | Momentary OA variant, DPDT; 7 ×7 mm body, 12.5 mm overall actuator-height envelope; captive insulating Ø10 mm plunger, 1.5 mm travel allowance |
| J7 SJ1-3533NG | PCB (1.7,80), 90°; insertion towards left | Body 8.2 ×14 ×12.5 mm; Ø6 mm/4 mm lip; jack axis about Z=7, Y=−30.9; Ø8 mm case opening tolerates axis offset |
| J1 USB4105-GF-A | PCB (76,96.2), insertion towards bottom | 8.94 mm body width, 7.35 mm depth, 3.31 mm height; 12 ×8 mm case access, socket mouth 3.8 mm behind outside wall |
| SW1 JS102011SAQN | PCB (35,98), bottom | Retained power switch; recessed nonconductive service slider, not an added control |
| J4 loop | PCB (5,16), upper left | Mated 2×4 header/harness allowance; paired loop leads through left insulating strut, **≤80 mm** path including bends |
| J9 E antenna | PCB (45,7), top centre | Short ≤20 mm feed to insulated whip base at mechanical (0,54,18); connector/lead kept away from clocks |
| J2 pack | B.Cu (67,74) | Existing JST B2B-PH-K-S; allow 10 mm mated height and strain relief; accessible through rear hatch |

**CONFIRMED drawing sources:** [Bourns PDB18](https://www.bourns.com/docs/Product-Datasheets/PDB18.pdf), [Bourns PTV09](https://www.bourns.com/docs/Product-Datasheets/PTV09.pdf), [E-Switch TL2230](https://configured-product-images.s3.amazonaws.com/Datasheets/TL2230.pdf), [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf), [Same Sky SJ1-353xNG](https://jp.sameskydevices.com/product/resource/sj1-353xng.pdf) and [C&K JS](https://www.ckswitches.com/media/1422/js.pdf). Drawings were reviewed on 2026-10-08. Body envelopes include stated nominal dimensions/explicit height allowances; drawing dimensions alone do not establish assembled tolerance stacks.

RV3's RF gang uses pads1/2/3 nearest the shaft; the AF gang uses pads4/5/6. Its tabs are retained in the footprint. **No flying RF wires, J6/J8 headers or external attenuation pot are permitted.** Body-to-inner-roof clearance is nominally 3.5 mm. A 1 mm exterior bushing spotface leaves 1.5 mm local panel thickness and about 3.5 mm exposed thread for washer/nut. Use ≤18 mm diameter, ≤12 mm axial-length, 6 mm bore clamp/set-screw knobs compatible with each different knurled shaft; exact purchased knobs must be checked before the fit mockup.

The RV3 drawing's20 mm overall shaft projection is measured from the body front: it includes the6.5 mm bushing, leaving13.5 mm free shaft. The envelope's knob engages about8 mm of free shaft; RV1's bushingless projection is also20 mm from its body front.

RV1 is intentionally retained off-board: its suffix denotes a rear-mount bushingless construction, rather than the right-angle PCB variant. A captive two-piece PETG carrier, 14.4 ×9.8 ×14.4 mm, supports the body and shaft without loading the electrical leads. Its panel position and PCB keepout are defined; the short J5 harness carries DC only. Carrier fastening/split detail and purchased knob fit require the printed mockup, not a change to RV1's electrical type or tuning law. The carrier body reserve is represented in CAD; it is not a tolerance-qualified printable pot socket.

SW2 is physically local to the V/R stage. Its actuator requires a removable insulating extension to the front lid: no rest preload, about 0.1 mm nominal free clearance at the switch top, and provision to trim extension length. Verify full travel/return with the actual button; CAD's 1.5 mm travel reserve is not a manufacturer-guaranteed operating stroke. Nothing latches and no debounce electronics is added.

The headphone plug envelope is Ø10 ×25.5 mm extending to X=−74, and the USB plug shroud extends 28 mm downwards to Y=−82. Both clear the ring and struts in the envelope model. Keep headphones routed down/away from the E-whip. USB is a service connector; **receive operation during charging is unsupported: power off and unplug USB before reception**. Charger location is bottom right, far from loop and E-input nodes.

## Loop/frame construction interface

**DESIGN ASSUMPTION:** ten indexed axial grooves on one circular winding radius of 109.8 mm. Groove width 0.8 mm, pitch 1.2 mm, finished wire OD ≤0.6 mm (initial wire about 0.5 mm bare enamelled copper). The 11.6 mm groove stack fits inside the 14 mm shield width. Viewed from +Z/front, number grooves from rear to front:

| Groove | Assignment |
| --- | --- |
| 1–6 | Six successive W1 turns, connected as one winding |
| 7 | One W_RX turn |
| 8–10 | Three successive W_VR turns |

The frame uses a relieved/ribbed nonconductive C-section: 2 mm winding wall, 2 mm flanges, twelve ribs and outer retaining lips. Separate insulating cover quarters/sleeves keep foil off enamelled wire. The common lead comb is at **160°**, away from the shield gap and joint planes. Feed the **three paired windings** plus single shield return through the left strut's 4 mm conduit into the case's Ø5 mm entry near Y=35/Z=0. Protect bends and strain-relieve the pairs. The deterministic path before bend slack is about 63 mm; cap the finished run at 80 mm. Do not extend this into a general RF harness. Actual harness capacitance is part of antenna alignment/qualification.

W1 start/dot remains J4.1; W_RX J4.3/4; W_VR start/dot J4.5, finish J4.6; shield J4.7; pin8 NC. W1 and W_VR have the same circulation viewed from the same face. Label groove assignments and starts in the construction drawing; reverse only W_VR leads if front/rear sense is reversed. Winding transitions occur at the comb, never at random frame points.

The copper shield is a separately installed **0.05 mm foil /14 mm width** design assumption over an insulating sleeve at radius111.2 mm. Leave a **6 mm gap at90°**, about3.09°. Cut foil before application, visually inspect the gap, and keep conductive adhesive, screws and shield-ground lead from bridging it. Only one protected-ground connection, J4.7, is allowed. The sleeve may be continuous insulating PETG; the conductor must not be continuous. Do not fold foil over joints to make an annular conductor. Use PETG/ASA, never conductive filament.

Four frame quarters join at45/135/225/315°, clear of the comb and foil gap. Each fits a normal220 mm printer bed. Separate inner splice blocks (10 ×24 ×13.2 mm) use two3 mm insulating registration dowels and two nylon M3 clamps per joint. Drawing hole allowances are3.4 mm for dowels /3.6 mm for screws; start with0.2–0.3 mm FDM mating clearances and adjust by a small joint coupon. Join and index all quarters **before winding**. Use nylon fasteners, trim protruding tails and maintain ≤0.3 mm groove discontinuity at joints. Inner splice intrusion reaches radius98 mm locally; even that leaves >25 mm case-corner clearance. The nominal 208 mm clear ID excludes these small local joint intrusions.

The two symmetric upper struts plus a central lower insulating brace attach case to frame. The left upper strut alone carries the winding bundle. Fasten removable case/frame brackets with insulating hardware; do not build a connected metal frame or bond foil across struts. Bracket fastener/insert detail remains a printed-fit item; their geometry and cable corridor are fixed in the envelope. Covers/clips and mechanical wire strain relief are needed in the prototype, not adhesive potting of the winding/electronics. Quarter/sleeve fit should be tested before printing the full frame.

**TO BE VERIFIED ON PHYSICAL PROTOTYPE:** actual inductance, unloaded/loaded Q, parasitic capacitance, shielding loss, coupling and useful tuning range with this complete geometry. The existing22.5 µH/Q150 electrical model is **not a measurement**. All M2 tuned-circuit values and M5 winding counts are retained. Align with battery, shielding, case, all windings and final cables installed.

## PCB floorplan, ground and routing handoff

| Zone | Region (PCB X/Y mm) | Placement intent |
| --- | --- | --- |
| A | 0–16 /13–45 | J4, tuned W1 capacitors/trimmer and replaceable damping |
| B | 13–35 /0–29 | Direct-mount RF pot; compact U4 QSD and four sampling capacitors |
| C | 58–88 /14–51 | VFO tank, transistor, varactor, quiet tuning supply and endpoint controls |
| D | 56–88 /51–72 | Buffer/divider, local decoupling and output damping |
| E | 15–36 /29–74 | Symmetric first I/Q amplifiers, gain networks and phasing |
| F | 0–55 /48–97 | Audio/reference, headphone driver and capacitor/jack |
| G | 64–89 /72–100 | USB, charger and cell protection |
| H | 47–64 /74–100 | Main LDO and separate analog/clock distribution links |
| I | 35–58 /0–43 | E-input protection/follower, switched injection and V/R control |

Zone outlines on Dwgs.User are planning aids, **not ground splits**. The full fitted placement has no courtyard overlaps. Four locked3.2 mm NPTH mounting holes at(4,4),(86,4),(4,96),(86,96) match case posts and front cover. Hole boss copper keepouts and the tuning-carrier top-side keepout are native rule areas. A B.Fab cell outline specifies the backside restriction; RT1 is the only fitted backside component within the cell projection. There is no second PCB or experimental area.

**Two layers selected.** Package pitch and available90 ×100 mm area support ordinary two-layer manufacture. Reserve B.Cu as a substantially continuous **protected-ground** plane; keep signal/supply routing mostly F.Cu, with short bottom crossings, close stitching and no long slots in return paths. Four layers are not justified before trying this floorplan. The board's appearance in 3D does not represent an already implemented plane. If subsequent routing cannot retain continuous returns without crowding, re-review placement instead of assuming the floorplan guarantees RF performance.

Routing requirements remain open work, explicitly outside M6:

- Short J4→tank/coupling→RV3 RF gang→QSD path; no RF trace to external controls. Keep high-impedance E_ANT gate path very short and free of planes/clock traces immediately under it where excessive added capacitance would result.
- U4 sampling capacitors and bypasses must form compact loops; route raw I/Q to the adjacent symmetric amplifiers with matched exposure to clocks.
- Place/route QSD select lines from the right-side clock zone across a defined quiet corridor; they will be roughly60 mm, not zero length. Retain220 Ω damping at the drivers, adjacent protected-ground returns and minimal fan-out. Do not route beside the tuned input or E-whip feed.
- Keep VFO resonator currents local and separate from divider currents; do not send digital returns through the VFO tank. Retain quiet RC supply filtering and local bypassing.
- Keep headphone and charger output/return loops in their lower-board zones; no headphone/charge current return through RF/common-mode/reference areas. USB is disconnected during receive use.
- The charger exposed pad needs proper ground/thermal vias and solder access; raw cell negative remains isolated from protected return except through the protection FET. No thermal vias, fills or tracks are present yet.
- Typical planning rules:0.25 mm signal traces/0.20 mm clearance,0.60/0.30 mm vias,0.50 mm copper-to-edge; broaden charge/headphone feeds as needed. Board fabrication remains deferred; no Gerbers are generated.

The enclosure may have electrically continuous internal copper foil connected by **one short removable wire from existing TP4 at(58,92)** to its foil/ground lug. TP4 is a2 mm protected-ground pad; strain-relieve its lead. Keep foil away from raw battery terminals, the cell can, connector pins and shaft mechanisms, with an insulating battery-bay lining. Lid/hatch foil may overlap local enclosure foil through designated ground contacts, but must not connect to loop foil at multiple points or extend around the annulus. The small central electronics shield and the deliberately gapped **loop electrostatic shield are different structures**. Avoid conductive case-to-frame hardware forming a large closed turn. No added shielding can or electronic function is introduced.

Set foil back at least2 mm from connector/control apertures and uninsulated hardware; do not obtain accidental extra foil-ground connections through their shells. In particular **J7 sleeve stays electrically floating** for the series-headphone arrangement: neither plug barrel/sleeve nor its jack contact may touch enclosure foil. The plastic jack lip and insulating aperture clearance are deliberate. Check sleeve-to-ground isolation with the actual inserted headphone plug during assembly.

PCB plane, metal battery, potentiometers, jack/plug, screws and case foil will affect loop L/Q/pattern to some extent. Their geometry is reproducible and broadly centred; their effect is **not assumed zero**. Antenna alignment may absorb tuning changes, but cannot establish loss/pattern acceptability without measurements.

## Alignment, fabrication and repairs

Front-lid removable Ø5 mm access plugs are aligned with CT1(8,36), CT2(77,24), RV2's **actual screw centre**(64.955,25.15) and RV4's actual screw centre(46.955,39.15). Standard3296W screw centre is offset(+0.955,+1.15) from footprint pad1; it is not centred on the reference position. Use a small insulated alignment tool. CT1 antenna resonance, CT2/RV2 VFO endpoints and RV4 field balance remain the only alignment tasks. Internal test pads are reachable with front cover removed and are not extra external controls. Leave R12, sampling capacitors and coupling contacts reworkable; no jumper farm is added.

The [Vishay drawing](https://www.vishay.com/docs/28528/bfc2808-10mm.pdf) identifies **BFC280832659 as Fig.1,5×10 mm pattern, top/bottom adjustable**. The earlier top-only/Fig.2 text was inaccurate; M6 corrects the footprint description, retains all existing pads and uses front/top adjustment. Its limited adjustment-cycle rating remains relevant.

Use PETG or ASA, approximately0.2 mm layers, at least four perimeters in frame/struts, and ordinary0.2–0.3 mm mating allowance. Print quarters and joint coupon flat; front lid and rear hatch separately; drill/clear small horizontal openings after printing if needed. The relieved frame avoids a heavy solid ring and support-heavy winding geometry. The CAD provides fit meshes, not approved production print profiles. Check hoop rigidity/drop resistance and joint alignment on the physical mockup. Use removable screws/captive nuts rather than permanent adhesive; typical case bolts M3×55, hatch/cradle bolts M3×10, insulating frame bolts trimmed to suit. Fastener heads and caps must not chafe wires or join shield foil.

Remove rear hatch/pack first, disconnect battery and antenna plugs, remove knobs/pot nut and four case/PCB fasteners to service the board. The loop winding remains untouched. Front cover lifts away from the free V/R plunger; foil contacts must unplug rather than tear. Replace controls by desoldering their ordinary THT joints. U1 exposed pad, USB fine-pitch contacts and particularly D4's1 ×0.6 mm DPY package may benefit from stencil/hot-air assembly; all are accessible for rework. All other ICs use ordinary SOIC/SOT packages; THT controls, jack, headers, trimmers and cell harness need hand assembly even if SMD assembly is outsourced. No BGA or new leadless package is introduced.

## Footprint corrections and electrical preservation

All M5 **values, MPNs, component count and pin nets are identical**. Four schematic files and all symbol libraries are byte-for-byte preserved; the power/audio sheets change only J1/J7 footprint fields.

1. `ARDF80:USB_C_Receptacle_GCT_USB4105_M6` copies the standard/manufacturer pattern but shortens only four outer ground pad lengths from1.15 to1.10 mm. Their centres, widths, shell stakes, holes and signal pads are unchanged. This raises worst NPTH-to-copper spacing from about0.194 to0.219 mm, clearing the ordinary0.20 mm requirement in [JLCPCB's capability table](https://jlcpcb.com/capabilities/pcb-capabilities). The0.025 mm trim at each end retains the tail overlap; inspect the first assembled connector.
2. `ARDF80:Jack_3.5mm_SameSky_SJ1-3533NG_M6` preserves every pad/body dimension and moves only overhanging front-lip silk to F.Fab so it does not clip the board edge.
3. Five existing local footprints gain STEP bodies. RV3/SW2 explanatory text moves from silk to fabrication layer to keep pads clear; no land/hole geometry changes. Exact U1/SW1/J7 body models missing in the installed standard libraries are provided as original local envelopes. All nine local model instances independently re-export as real solids, preventing a successful but empty STEP import from passing validation.

There is no antenna, attenuation, battery-management or receiver circuit redesign.

## Validation and remaining questions

[Validation summary](validation/m6/summary.json), [ERC](validation/m6/erc.rpt), [DRC](validation/m6/drc.rpt), [fit calculations](validation/m6/calculations.json), [body import audit](validation/m6/model-body-audit.json), [BOM](../hardware/BOM_M6.csv), [schematic PDF](validation/m6/schematic.pdf) and [mechanical review](validation/m6/review.json) record the checks.

KiCad10.0.6 schematic/PCB editors opened the native design. ERC: **0 errors,1 intentional warning**, all checks enabled, no exclusions. The warning is RV1's empty board footprint: it is a purchasing item in its defined off-board carrier connected through J5. Assigning a phantom PCB footprint would misrepresent that construction; no warning is suppressed.

Board DRC with all checks and schematic parity enabled: **0 physical/placement violations,0 parity violations,340 unconnected items**. The latter remain error-class routing work, intentionally present because M6 has no copper. They are not ignored, excluded or represented as a fabrication-ready pass. All fitted courtyards, hole/copper clearances, footprint-library matches and native pin/net coverage pass. There are178 footprints:174 schematic board components (including test pads and DNP J3), plus four board-only mounting holes. RV1/J6/J8 are off-board/excluded.

Native STEP export succeeds without warnings; isolated local models import as solids. OpenSCAD compiles the assembly CSG and renders enclosure, lid, hatch, cradle, frame quarter and splice as manifold meshes. Full assembly is a multi-material fit representation with touching volumes, **not a single printable STL**. Exact PCB STEP plus conservative courtyard/height envelopes, access volumes and arithmetic establish nominal fit; they do not constitute a full tolerance/strain analysis. All5 immutable reference paths and SHA256 hashes match. M2–M5 deterministic electrical calculations pass unchanged. No final routing, filled copper, vias or fabrication files exist.

Reproduce using KiCad10, its standard footprints/models, distribution `pcbnew`, and OpenSCAD2021.01 or later:

```sh
/usr/bin/python3 scripts/calculate-m6.py
/usr/bin/python3 scripts/verify-m6.py --openscad openscad
sha256sum -c docs/validation/reference.sha256
# Optional deliberate placement regeneration; defaults to ignored build/ output:
/usr/bin/python3 scripts/generate-m6-floorplan.py
# After intentionally updating the native placement:
/usr/bin/python3 scripts/export-m6-parameters.py
openscad -o build/m6/assembly.csg mechanical/receiver-envelope.scad
```

Validation outputs go to ignored `build/m6/validation`; selected review evidence is committed outside `reference/`. The model generator `scripts/generate-m6-models.py` reproduces the original STEP envelopes. The floorplan generator refuses to overwrite a routed board. Historical milestone verifiers intentionally enforce their old scopes and should be used on their historical checkouts, not on M6.

**TO BE VERIFIED ON PHYSICAL PROTOTYPE:** actual package/shaft/nut/plug and trimmer-tool fit; button free travel; carrier fastening/knobs; printed quarters, clips/brackets and groove registration; battery restraint, harness and NTC thermal response at both temperature limits; installed loop L/Q/coupling/parasitics; shield/ground/cell effects on pattern and sensitivity; clock/VFO/headphone feedthrough; all M1–M5 startup, drift, gain/noise/rejection, strong-signal, headphone and V/R qualification items. No measured RF or mechanical performance is claimed. Subsequent routing must respect the above handoff constraints; no additional receiver features are planned before prototype hardware.
