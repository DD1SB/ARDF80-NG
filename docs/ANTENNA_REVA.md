# ARDF80-NG Rev-A antenna construction and alignment

**Rev-A PROTOTYPE — hardware validation pending.** This guide preserves the Rev-A electrical system and incorporates the authorized support-free frame redesign and [structural carrier/lid review](ANTENNA_REVA_STRUCTURAL.md). Winding geometry from `907f7fe886c5f4221430bcff8d7b67a9392e4ee3` is retained exactly; taller walls and a bonded structural lid provide stiffness. Enclosure/PCB interfaces, counts, polarity and electrical/fabrication files are unchanged. The 19.1 × 3.2 mm flat plate was a **rejected intermediate structural geometry**, not an accepted physical design. The implemented carrier/lid at `71517a72a4cea4d1f3978da6430422990267a1db` remains the individual-CuL fallback during the [multicore feasibility comparison](ANTENNA_REVA_MULTICORE_EVALUATION.md). Build all three windings **and the E antenna**. The windings alone cannot resolve front/rear ambiguity.

Status labels used throughout:

- **CONFIRMED BY FROZEN REV-A DESIGN:** defined electrical connectivity and winding assignments; this does not mean measured performance.
- **CONFIRMED BY CAD (AUTHORIZED REV-A MECHANICAL REDESIGN):** current nominal plastic/winding geometry, not measured manufacturing or RF performance.
- **DESIGN ASSUMPTION:** a material, electrical parameter or assembly allowance used by the repository's model/BOM, without hardware confirmation.
- **TO BE VERIFIED ON REV-A HARDWARE:** a physical fit or RF result that must be measured on the prototype.
- **TO BE FINALIZED BEFORE PRODUCTION BUILD:** an incomplete material specification, termination or construction detail. Do not fill these gaps with an arbitrary wire or foil product.

## 1. Complete antenna system

**CONFIRMED BY FROZEN REV-A DESIGN:** the system consists of a printed air-core frame, six-turn W1, one-turn W_RX, three-turn W_VR, a separate flat insulating winding cover, a gapped copper loop shield, seven leads to J4, and a separate E antenna at J9. The receiver's existing V/R electronics and momentary SW2/J10 harness complete the direction-sensing path.

| Element | Function | Interface |
| --- | --- | --- |
| W1 | Main magnetic/resonant loop winding | J4.1/J4.2; parallel C11, CT1 and R12 on PCB |
| W_RX | Receiver coupling winding | J4.3/J4.4; RF attenuation and QSD input |
| W_VR | V/R injection winding | J4.5/J4.6; switched V/R current driver |
| E antenna | Electric-field auxiliary antenna; required for V/R | J9.1, with J9.2 protected ground/counterpoise |
| Loop shield | Gapped electrostatic shield around winding region | **One physical return at J4.7 only** |
| Enclosure shield | Electronics shielding inside the grip | Separate removable physical connection through TP4 |

```text
E antenna -> J9 -> V/R electronics (RV4; powered while SW2 pressed)
                               |
                           J4.5 / J4.6
                               |
                         W_VR, 3 turns
                               || magnetic coupling / injection
                         W1, 6 turns <-> C11 + CT1 + R12
                               || magnetic coupling
                         W_RX, 1 turn
                               |
                           J4.3 / J4.4
                               |
                         RF attenuation -> QSD -> receiver audio

Gapped loop shield -> J4.7     Enclosure shield -> TP4
```

W1, W_RX and W_VR are separate conductors, magnetically coupled through air. Do not join them electrically at the frame. Their PCB connections are defined below.

## 2. J4 pin map and polarity

**CONFIRMED BY FROZEN REV-A DESIGN:** J4 is a Harwin M20-9980446, ordinary 2×4 header at 2.54 mm pitch. These assignments were checked against a fresh export of the native schematic, the released XML netlist, native PCB pads and current service labels. Net names below omit the hierarchical sheet prefix.

| J4 pin | Current PCB label | Connect this wire | PCB net / function |
| --- | --- | --- | --- |
| 1 | `W1•` | W1 start/dot | `LOOP_W1_P`; tuned circuit upper end |
| 2 | `W1` | W1 finish | `BATT_PROT_N`; tuned circuit return |
| 3 | `WRX1` | W_RX end 1 | `RF_P`; RF attenuator hot end |
| 4 | `WRX2` | W_RX end 2 | `RF_N`; floating receiver return, **not ground** |
| 5 | `WVR•` | W_VR start/dot | `VR_WIND_HI`; SW2 connects to locally bypassed `VR_3V` while pressed |
| 6 | `WVR` | W_VR finish | `VR_WIND_LO`; Q5 collector |
| 7 | `SHLD` | Sole loop-shield return | `BATT_PROT_N`, protected receiver ground |
| 8 | `NC` | Nothing | Explicit unconnected spare; leave unwired |

```text
J4, viewed from PCB COMPONENT side, loop/top end of PCB up:

     square pin-1 pad
          |
       1 W1•     2 W1
       3 WRX1    4 WRX2
       5 WVR•    6 WVR
       7 SHLD    8 NC
```

The rear service view mirrors left/right. Identify the actual pin-1 land/marker before wiring a mating connector; do not copy a rear-view picture as a component-side pin map. The current rear Silk/Fab maps are in the [service-label assembly PDF](../hardware/fabrication/rev-a/assembly/ARDF80-NG_RevA_service-labelling.pdf). Exact mating receptacle, contacts and termination method are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

The dots indicate relative magnetic polarity: **W1 start at J4.1 and W_VR start at J4.5 must circulate in the same direction when viewed from the same face**, the loop's CAD +Z face. The repository does not prescribe an absolute clockwise/counterclockwise choice. Record the W1 start and circulation, then copy that circulation for W_VR from its marked start. Never change which W1 end is the grounded finish to correct V/R sense.

W_RX has **no required dot/polarity in frozen Rev-A**. Keep its end-1/end-2 identity for service. Reversing it reverses both received contributions downstream of W1 and is not the V/R correction. Its pair remains floating/DC-biased in the receiver; never ground either lead.

J4.7 is the **ONLY defined electrical connection of the loop shield**. J4.2 and J4.7 share protected ground on the PCB; that is not permission to add a second physical shield bond. Never use raw cell negative (`BATT_RAW_N`, J2.2) as an antenna/shield return.

## 3. Support-free frame, winding placement and groove map

**CONFIRMED BY CAD (AUTHORIZED REV-A MECHANICAL REDESIGN):** the current antenna geometry is defined by [antenna-fdm.json](../mechanical/antenna-fdm.json), its generated [SCAD data](../mechanical/antenna-fdm-parameters.scad), and [receiver-envelope.scad](../mechanical/receiver-envelope.scad). The old M6 circular side channels and C-section are superseded. The enclosure and native PCB interfaces remain unchanged.

The preferred part is **one complete ring**, flat in XY on the QIDI Q2's 280 × 280 mm bed, PETG, 0.4 mm nozzle, **support material NONE**. Physical export views place the flat underside at Z=0. Grooves face upward. All functional surfaces are printed without a roof or bridge; wires are installed afterward.

| Feature | Current defined geometry, mm |
| --- | --- |
| Frame OD / true XY bounding box | **228 / 228 × 228**, including joint ears and lead tray |
| Centred bed margin | **26 on each side**, before any optional skirt/brim |
| Ordinary radial body width / clear ID | **19.1 / 189.8**; quarter-joint ears extend inward to R90 |
| Base / carrier / assembled height | **3.2 / 7.2 / 8.4**; carrier has one flat bed-contact face |
| Raised walls | **0.8 normal / 1.1 inner wall near fallback joints**; approximately 0.96 remaining beside joint bores; rise 4.0 above grooves |
| Assembly position | Bottom Z3.0, groove top Z6.2, wall top Z10.2, lid top Z11.4; existing fork-pad Z3 face |
| Grooves | **Ten top-open rectangular U grooves, 0.6 wide × 0.6 deep** |
| Normal groove pitch / web / outer land | **1.4 / 0.8 / 0.8** |
| Floor thickness | **2.6** below ordinary grooves; **1.8** below lead tray |
| Wire centre / installation | All centres Z5.8 with the Ø0.4 preview wire; place from +Z |
| Inner-path detours | G6 shifts inward by up to **4.3** at 65°/115°/245°/295°, over ±12°; G7–G10 are successive **1.4 normal offsets**, retaining 0.8 webs around bends |
| Local minimum groove-to-mount-hole plastic | **0.7** at G5; the intergroove webs remain 0.8 |
| Fixed body attachment | Ø3.6 axes at **R104.5**, 65°/115°/245°/295°; original enclosure tabs/hole coordinates and fork end pads retained |
| Lead exit | **110°**, top-open radial tray **8 wide × 1.4 deep**, with **0.4 × 0.4, 45°** upper-edge chamfers |
| Structural insulating cover | Separate **1.2 thick** plate with 1.2 × 2.0 overlap lips, four keepers and bolt collars; R94.9–114; bond after winding tests |
| Shield | Adhesive foil on insulated top, vertical outside and flat underside; inner face open; **one 6 mm gap at 90° through all three faces** |
| Shield sole return | Open tray at 110°, through unchanged service-cover port, to **J4.7 only** |

The previous **18 mm-high, 10 mm-wide C-section** had side-facing groove roofs and an unsupported upper flange. The intermediate FDM redesign removed them with a 3.2 base, but that flat plate was rejected for inadequate structural depth. The current **7.2-high open U-carrier plus separately printed lid, 8.4 assembled**, preserves that base and all groove positions while adding stiffness. Both parts print without support by design; the lid prints smooth foil face down, with lips, keepers and collars upward. See the [structural comparison](ANTENNA_REVA_STRUCTURAL.md) for the conditional **16.69× local out-of-plane stiffness** of the bonded section and outstanding bond/physical checks.

![Historical overhanging section and rejected intermediate flat plate at the same scale](validation/antenna-fdm/old-new-section.png)

The two forks approaching from +Z descend inside the clear aperture before reaching the widened frame. This local plastic clearance change preserves their body tabs, bolt axes, frame-side pads and mating planes. It avoids interference with the new ring. The two other fork approaches retain their old shape. All actual clamp/fastener fits remain **TO BE VERIFIED ON REV-A HARDWARE**.

Angles run from +X toward +Y, viewed from loop +Z. The complete electronics/grip remains rolled −90° about Y; the loop stays in XY. G1 is now the **outermost** groove and G10 the **innermost**. The preserved groove identities are turns of three windings, not ten electrically independent coils.

### Winding placement and groove map

| Groove / CAD index | Winding / turn | Normal centre R / diameter, mm | Direction | Start/end relationship at 110° tray |
| --- | --- | --- | --- | --- |
| G1 / 0 | W1 / 1 | 112.9 / 225.8 | Same circulation from W1 dot* | **W1• start → J4.1**, then G2 |
| G2 / 1 | W1 / 2 | 111.5 / 223.0 | Same as G1 | G1 → G2 → G3 |
| G3 / 2 | W1 / 3 | 110.1 / 220.2 | Same as G1 | G2 → G3 → G4 |
| G4 / 3 | W1 / 4 | 108.7 / 217.4 | Same as G1 | G3 → G4 → G5 |
| G5 / 4 | W1 / 5 | 107.3 / 214.6 | Same as G1 | G4 → G5 → G6 |
| G6 / 5 | W1 / 6 | 105.9 / 211.8; local detours | Same as G1 | From G5; **W1 end → J4.2** |
| G7 / 6 | W_RX / 1 | 104.5 / 209.0; offsets G6 | Either; no required polarity | Ends → **J4.3 / J4.4** |
| G8 / 7 | W_VR / 1 | 103.1 / 206.2; offsets G6 | Same as W1 from W_VR dot* | **WVR• start → J4.5**, then G9 |
| G9 / 8 | W_VR / 2 | 101.7 / 203.4; offsets G6 | Same as G8 | G8 → G9 → G10 |
| G10 / 9 | W_VR / 3 | 100.3 / 200.6; offsets G6 | Same as G8 | From G9; **W_VR end → J4.6** |

*CW in the pictures is a drawing convention viewed from +Z, not a new electrical requirement. Mark W1's start and circulation; copy that circulation from the W_VR start. W_RX remains without a dot. Round markers denote dotted starts; other ends use squares. These markers are enlarged annotations.

Lay W1 into G1–G6 first, W_RX into G7 second, and W_VR into G8–G10 third. Follow the molded inward detours; do not shortcut them across mounting holes. At the tray, continue each winding from one groove's finish to the next groove's start. The seven smooth crossover paths in CAD join the five W1 transitions and two W_VR transitions without adding turns. Six external winding ends, plus one shield lead, reach J4. There are twenty local ends of the ten interrupted groove paths; fourteen are joined by those seven crossovers.

![All ten top-open winding paths](validation/antenna-build-view/B-all-windings.png)

![Current normal radial section](validation/antenna-build-view/F-cross-section.png)

### Winding diameters and changes

The 219.6 mm target applies primarily to **W1**. It is not the required arithmetic mean of all ten paths. For 228 OD, 0.8 outer land, 0.6 openings and 1.4 pitch, the outer centre is `114 − 0.8 − 0.3 = 112.9`; the six normal W1 centres average **109.4**, giving **218.8 mm** mean diameter.

The mounting-hole detours mean the five inner paths are not exact circles. To avoid hiding this difference, the table also gives twice the mean sampled radial distance over each complete closed centreline. This is a geometric descriptor, not an electrically measured effective diameter. For G1–G6 it averages **218.609 mm**, **0.991 mm (0.45%) below** the previous 219.6 mm. The open tray and crossovers are accounted for separately in wire lengths.

| Winding | Normal-section diameters / mean, mm | Whole-path mean radial diameters / mean, mm | Change from previous 219.6 mm geometry |
| --- | --- | --- | --- |
| W1, six turns | 225.8, 223.0, 220.2, 217.4, 214.6, 211.8 / **218.8** | Mean **218.609** including G6 detours | Normal mean **−0.8**; whole-path mean **−0.991** |
| W_RX, one turn | **209.0** | **207.870** | Normal **−10.6**; whole-path **−11.730** |
| W_VR, three turns | 206.2, 203.4, 200.6 / **203.4** | 205.088, 202.306, 199.525 / **202.306** | Normal mean **−16.2**; whole-path mean **−17.294** |

All windings now share one axial plane. Previously W1's axial mean was Z−2.4, W_RX Z1.8 and W_VR Z4.2; the Ø0.4 preview centres now lie at Z5.8. The small W1 diameter reduction, radial spreading, coplanar coupling windings and changed shield capacitance can change inductance, Q, coupling and CT1/RV4 balance. **TO BE VERIFIED ON REV-A HARDWARE:** no numerical inductance or coupling change is claimed; the former 22.5 µH/Q150 assumptions are not measured results or guaranteed predictions for this frame. Keep the electrical components and 6/1/3 turns unchanged and measure/alignment-check the prototype.

### Lead exit and shield installation

The circular paths stop at the tray's tangent offsets ±4 mm. Crossovers lie above the external service leads in the 1.4-deep open tray. The external routes retain the native J4 fan-out and existing upper cover port: local **(−5.73,79,26)**, world **(−16.5,79,3.77)**, **Ø5.6**. The frame-side portions follow the new endpoints. The single shield return attaches at the cover's inner edge at 110°, without a printed bore or second foil gap.

![Open lead tray and unchanged service interface](validation/antenna-build-view/G-lead-exit.png)

Exact jacket clearance, enamel-to-insulated-lead transition, strain relief, bends and termination are **TO BE VERIFIED ON REV-A HARDWARE / TO BE FINALIZED BEFORE PRODUCTION BUILD**. Routes in CAD are assembly guidance, not qualified harness manufacturing instructions. Use the selected enamelled wire in the grooves; any extra service-lead sleeves/jackets must stop in the open tray before the groove entries. The Ø0.6 service-lead preview is an envelope, not permission to force Ø0.6 wire into the Ø0.6 opening. Dry-route all three pairs, preserve separate identities and the 3 mm service reserve per end, and release strain relief before unplugging/removing the receiver's service cover. The prior ≤55 mm external-route allowance remains; actual installed routes need checking.

Fit the **separately printed structural insulating lid** only after wire and insulation checks. Dry-fit all keeper/collar feet, then bond both 2 mm overlap lips using the qualified insulating adhesive; nominal radial bond clearance is 0.2. Keep squeeze-out away from windings/tray. The 16.69× section calculation requires load-transferring bonds; dry lips and four bolts alone do not establish it. Re-check windings after cure. Apply shaped flat annular foil pieces on the lid and underside, plus an outer-wall band, before mounting the ring to the forks. Connect all foil faces electrically as one shield and continuity-check them to the sole return; do not assume foil adhesive conducts. Foil must stay continuous at 110° while the insulated leads leave underneath the lid at its inner edge. Exact structural adhesive and retention/cure process are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

![Separate three-face shield and six millimetre gap](validation/antenna-build-view/H-shield.png)

**NEVER BRIDGE THE SHIELD GAP.** The new model defines 6 mm as a tangential straight width centred at 90° across every shield face; this replaces the old 6 mm circumferential arc definition on the cylindrical sleeve. The difference between chord and arc at these radii is less than 0.002 mm. Preserve the full opening through top, outer wall and underside. The enclosure shield remains a separate concept bonded through TP4 only.

### Print/export and build-preview modes

Use **`view="frame"; build_view=false`** (or `view="winding_carrier"`) for the one-piece carrier. **All physical part selections take priority over build flags**, so dummy wires, labels, arrows, foil and section helpers never enter the frame STL. `view="antenna_cover"` exports the structural lid **inverted**, smooth foil face at Z0 and lips/keepers/collars upward. Do not print the lid in its assembled orientation.

| Generated working output | Selection / use |
| --- | --- |
| `build/antenna-reva-print/frame.stl` | Full U-carrier, 7.2 high; preferred QIDI Q2 print |
| `build/antenna-reva-print/insulating-cover.stl` | Structural lid, already inverted; smooth face Z0, tallest collar Z5.2 |
| `build/antenna-reva-print/frame-quadrant-0.stl` through `-3.stl` | `view="frame_quadrant"; segment=0..3`; fallback only |
| `build/antenna-reva-print/splice.stl` | `view="splice"`; four flat underside splice plates for fallback |

The fallback remains four quarters at **45°/135°/225°/315°**, assembled in segment order 0→1→2→3 and closed with joint 315°→45°. The former C-channel splices are replaced by flat 8 × 24 × 2.4 plates mating underneath the new integral ears. Registration axes move to R92.8, retaining tangent positions ±3.5 for Ø3.4 dowel holes and ±9 for Ø3.6 nylon M3 holes. These are quarter-joint registration features, not the frozen body attachment points at R104.5. Join and check groove continuity before winding one continuous coil per winding; do not wind separate quarter coils. One-piece builds do not need splice plates. Fastener lengths/fit remain TBD.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/render-antenna-build-view.py --jobs 2
python3 scripts/draw-antenna-fdm.py
python3 scripts/review-antenna-structure.py
```

On a machine with OpenSCAD on PATH:

```sh
mkdir -p build/antenna-reva-print
openscad -D 'view="frame"' -D 'build_view=false' -o "$PWD/build/antenna-reva-print/frame.stl" "$PWD/mechanical/receiver-envelope.scad"
openscad -D 'view="antenna_cover"' -o "$PWD/build/antenna-reva-print/insulating-cover.stl" "$PWD/mechanical/receiver-envelope.scad"
```

For F5 build previews use `view="antenna_build"`. `show_windings`, `show_w1`, `show_wrx`, `show_wvr`, `show_shield`, `show_winding_labels`, `show_winding_direction`, `show_section_view`, `show_build_frame`, `show_build_cover`, `show_build_leads`, and `build_detail="exit"` remain independent. `show_build_shield_lead=true` shows the sole shield return without overlaying the foil. Frame/cover/shield alpha values control transparency. `build_cutaway` is optional; top-open grooves need no cutaway to install wire. `build_cached_frame=true` optionally reads the audited local STL for faster image rendering; ordinary GUI use defaults to native geometry. Build-mode STL export is rejected explicitly.

See [ten build/print views](validation/antenna-build-view/README.md), [OLD/NEW comparison and carrier/lid CAD layer sections](validation/antenna-fdm/README.md), and [validation results](validation/antenna-fdm/validation.json). **SLICER VALIDATION PENDING:** no compatible slicer is installed. The complete wall-support footprint must pass; the STL audit rejects resolvable roofs/overhangs above 45°, with any ≤0.0001 mm numerical interface slivers recorded explicitly. Section drawings are CAD evidence, not slicer screenshots or a qualified PETG profile. Before printing, inspect both parts with supports disabled for intact 0.8 walls/webs, open grooves, lid features and continuous base perimeters with no bridge/support paths. Physical groove fit and print quality remain hardware-verification items.

## 4. What each winding does

### W1 — main magnetic/resonant loop winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **six turns**, one per groove 1–6, starting at groove 1/110° comb and finishing at groove 6/comb. Mark the start permanently as **W1•**, record its circulation viewed from +Z, and connect start to **J4.1**, finish to **J4.2**.

W1 receives the magnetic component of the radio signal and resonates with the PCB's **C11=56 pF C0G/NP0** and **CT1=5.5–65 pF**. **R12=18 kΩ** is the fixed parallel damping resistor. CT1 is the construction resonance adjustment, not the operator's frequency control. W1 alone gives the normal approximately bidirectional figure-eight response, with a 180° direction ambiguity.

**DESIGN ASSUMPTION:** M2 uses **22.5 µH nominal W1 inductance**, an initial **20–25 µH** range, **unloaded Q=150** and **2–8 pF** additional capacitance. Its capacitance tolerance calculation also checks **18–27 µH corners**; these are calculation bounds, not measured or accepted hardware limits. **TO BE VERIFIED ON REV-A HARDWARE:** actual W1 inductance, unloaded/loaded Q, self/shield capacitance, losses, resonance and alignment coverage with all windings and receiver attached.

### W_RX — receiver coupling winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **one turn in groove 7**, with both ends at the 110° comb, and connect to **J4.3/J4.4**. It magnetically couples W1's tuned signal into the receiver through the RF attenuator and QSD. It is **not the V/R winding**. There is no additional PCB transformer.

Keep it insulated from W1, W_VR and shield. No relative polarity is required; label its ends WRX1/WRX2 without a dot. The six-to-one turns ratio is defined; ideal voltage/impedance transformation assumes a coupling coefficient that has not been measured. Coupling, detector loading and useful receive bandwidth are **TO BE VERIFIED ON REV-A HARDWARE**. Historical alternative winding suggestions are not the frozen Rev-A build: use one turn.

### W_VR — V/R injection winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **three turns in grooves 8–10**, starting at groove 8/comb and finishing at groove 10/comb. Mark start **WVR•**, use the **same circulation as W1 viewed from +Z**, and connect start to **J4.5**, finish to **J4.6**. It shares the loop axis, occupies the inward G8–G10 paths documented above, and has no direct electrical connection to the other windings or shield at the frame.

While SW2 is pressed, the V/R stage drives current through W_VR from J4.5 toward J4.6. That current magnetically injects the signal obtained from the E antenna into the W1 loop system. Both the original magnetic signal and injected contribution then pass through W1 resonance and W_RX to the receiver. Released, the switch opens the winding return and stage supply.

**W_VR by itself does NOT create front/rear discrimination.** Direction information comes from combining the **magnetic-loop signal + electric-field antenna signal**. W_VR is only the coupling/injection winding introducing that E-field path. The M5 estimates L_VR≈5.625 µH and mutual inductance≈9 µH at assumed coupling 0.8 are **DESIGN ASSUMPTION**, not measurements or winding acceptance values.

## 5. V/R principle and intended front/rear

With W1 alone, opposite magnetic-lobe directions produce opposite RF phase/sign but similar magnitude. Conceptually, in the chosen field convention:

```text
magnetic response ~ cos(theta)

                magnetic only           with suitably balanced E contribution
front, theta=0       +H                          +H + E  -> reinforcement
side, theta=90        0                               E
rear, theta=180      -H                          -H + E  -> cancellation

Loop only:    (rear lobe) -- nulls to sides -- (front lobe)   figure-eight
V/R pressed:  rear minimum ------------------ (strong front) cardioid-like
```

The short E antenna's contribution is approximately omnidirectional for this purpose. Adding it with suitable amplitude and phase makes one direction stronger and the opposite direction a minimum. In the ideal conceptual case `D(theta)=cos(theta)+1`, front magnitude is 2 and rear 0. Rev-A hardware is not an ideal mathematical cardioid: ground, environment, antenna geometry, operator, phase and alignment determine the real result. **Actual rear-null depth: TO BE VERIFIED ON REV-A HARDWARE.**

Here “front/rear” refers to the two **magnetic-lobe directions**, not the figure-eight side minima. Do not balance RV4 while pointing a normal magnetic null at the transmitter. No fixed physical front-arrow location is specified in the current frame CAD; the durable arrow/marking is **TO BE FINALIZED BEFORE PRODUCTION BUILD**. Establish and record the intended lobe directions during field alignment.

This inherits the DF1FO Spätzle principle: an electric auxiliary antenna signal is switched into a magnetic antenna through an auxiliary winding to remove the ambiguity. The original [reference document](../reference/fjrx80dc.doc) was inspected read-only for that principle and field alignment. Its ferrite antenna, 5 V circuit, 10 cm tape-strip E antenna and shield wiring are not Rev-A construction specifications. Rev-A implements the M5 3 V follower/current-driver/cascode path and uses the air-core geometry here.

## 6. Required E antenna and J9

**CONFIRMED BY FROZEN REV-A DESIGN:** J9 is a Harwin M20-9990246, 1×2/2.54 mm header. Its rectangular pin-1 land identifies **J9.1 `E-ANT`**, net `E_ANT`; **J9.2 `GND`** is `BATT_PROT_N`, protected receiver ground/counterpoise. J9.2 must never connect to raw cell negative. Do not add an unspecified external counterpoise structure.

The high-impedance path is J9.1 → low-capacitance D4 static clamp → R58 → Q3 gate. Q3 is the MMBF4393 source follower; C52 couples its output to Q4, with Q5 providing the cascode current output to W_VR. RV4 sets injection amplitude. This path operates while the momentary V/R button is held; its antenna input is not a 50 Ω feed.

**DESIGN ASSUMPTION:** M5 specifies a short whip in the **20–22 cm class**. Current CAD/BOM represent an **insulated flexible 210 mm whip, about Ø1.5 mm envelope**, extending along +Y from the grip's upper end. The local base is **(12,84,18)**; after the current whole-body roll it is world **(−8.5,84,21.5)**. The Ø4 base passage is shown in CAD. The whip lies ahead of the loop thickness, with about **9.3 mm nominal clearance** to the structural lid/foil Z11.45 envelope. This is placement/clearance evidence, not a specified conductor material or measured effective height.

Keep the **J9-to-base feed ≤20 mm**, as defined by the mechanical interface, directly connected and restrained near the high-impedance input. Do not introduce long coax or a long feed. Exact feed route/cut length is not modelled. Conductor material, flexible construction, insulation, base fitting and contacts are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

M5's **0.10–0.11 m effective height** and **3–8 pF antenna capacitance** are **DESIGN ASSUMPTION**. Actual E pickup, phase, operator/body/ground effects and the resulting balance range are **TO BE VERIFIED ON REV-A HARDWARE**. A missing E antenna cannot be compensated by the three loop windings.

## 7. Wire and shield materials

### Prototype wire selection; production specification not yet frozen

**DESIGN ASSUMPTION:** select the available **CuL Ø0.35 mm copper** for this prototype. The conductor's enamelled finished OD must be measured and **≤0.45 mm** for the 0.6 mm opening; CAD previews use **Ø0.4 mm**, not a claimed measured coating thickness. Hand insertion/removal must work without scraping enamel or relying on a force fit. No specific enamel grade/build, adhesive or termination product is selected.

| Available conductor | Consequence for this frame |
| --- | --- |
| CuL Ø0.35 | Selected prototype copper diameter; 0.6-wide groove leaves clearance for measured enamel within the ≤0.45 limit; robust 0.8 webs at 1.4 pitch |
| CuL Ø0.63 | Does **not fit the frozen current 0.6 opening**, even before enamel. A comparison geometry with 0.9 openings and 0.8 webs would require 1.7 pitch and wider/deeper paths; six outer turns would average about 217.0 mm before detours. It is not implemented and must not be forced into this frame |

The old M6 BOM's approximately 0.5 mm bare/≤0.6 finished wire describes the superseded side-channel frame. Hardware/BOM files remain unchanged historical artifacts. Current prototype wire is selected from the user's available stock. Actual finished OD, copper tolerance, insulation integrity, retention/removal and separate service-lead jackets are **TO BE VERIFIED ON REV-A HARDWARE**. Complete production wire specification, adhesive/retention method, enamel stripping and solder/crimp termination are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

**DESIGN ASSUMPTION:** PETG, 0.4 nozzle, nonconductive dowels and nylon M3 hardware. The 0.8 webs correspond to two nominal 0.4 extrusion widths; actual slicer line widths and print quality must be reviewed. **DESIGN ASSUMPTION — starting print settings, not a qualified profile:** flat XY orientation, support disabled, 0.2 mm layers, nominal 0.4 mm extrusion widths and 100% infill for the thin ring/cover so functional floors do not bridge sparse infill. Check that the slicer retains two nominal extrusion widths in the 0.8 webs. Start with a groove/exit fit coupon or the full evaluation ring. The lead preview uses Ø0.6, but exact harness construction and bend/strain-relief qualification remain TBD.

### Copper foil and insulation

**Copper foil exact width/thickness not yet frozen.** The new U-shaped shield covers top / outer wall / underside; its nominal developed cross-section is **19.1 + 8.4 + 19.1 = 46.6 mm**, before real edge-connection/adhesive allowances. Cut shaped annular top/bottom pieces and an outer-wall band; join them as one shield while retaining the gap through every face. Final joining process is TBD. This is a geometric coverage requirement, not a selected foil product or final cut width. The 0.05 mm thickness in visualization is a **DESIGN ASSUMPTION**, inherited for rendering only; the old 14 mm-wide sleeve strip is not the new build specification.

The separate **1.2 mm nonconductive structural lid** separates copper from the windings. Verify that its material/assembly provides isolation. The outer-wall foil crosses the open 110° tray mouth: provide a qualified dielectric backing there so foil cannot sag into wiring; keep the inner lead exit clear. Exact backing material/thickness/attachment is **TO BE FINALIZED BEFORE PRODUCTION BUILD**, with insulation and clearance **TO BE VERIFIED ON REV-A HARDWARE**. Do not apply bare copper to enamel. Final foil temper, width/thickness tolerances, adhesive, fold/retention method and single lead attachment remain open production details.

Apply foil on the accessible exterior faces, preserve the 6 mm gap through all faces, and use only one insulated return to J4.7. No foil overlap across the gap and no second enclosure/hardware bond. Top/bottom foil edges are at different radii, so their circumferential lengths differ: do not treat an outer-edge arc estimate as a universal flat-strip cut length. Fit and trim the actual material without closing the gap.

## 8. Loop electrostatic shield: never close the turn

The loop shield reduces unwanted electric-field pickup by the magnetic loop. It is conductive around almost the whole winding region, with a deliberate break that prevents it acting as a shorted secondary turn.

> **NEVER BRIDGE THE SHIELD GAP.** Preserve the complete 6 mm opening through the full foil width. Overlapped foil, a conductive adhesive bridge, solder, a wire or mounting hardware across the gap can make the antenna ineffective.

```text
Loop viewed from +Z; +Y is up; angles are from +X toward +Y.

                         90° / +Y
                       < 6 mm arc >
                       foil      foil
                    .-'              '-.
110° comb/lead -->  /                    \
   exit + one      |                     |       +X / 0° -->
   shield tail     |                     |
                    \                   /
                     '-----------------'
                 Conductive C-shaped strip;
                 top gap remains physically open.
```

The gap is **6 mm tangential width, centred at 90°**, across top, outside and underside. Keep foil continuous at the 110° lead tray; the single insulated tail leaves at the cover's inner edge. Frame joints and insulating hardware must not bridge the gap or provide another bond.

| Shield | Construction / physical return |
| --- | --- |
| **Loop shield** | Deliberately open/gapped; one return **J4.7 only**; no bond through brackets, frame hardware or enclosure foil |
| **Enclosure shield** | May be locally continuous; separate electronics shielding with one removable **TP4** connection |

Both return to protected ground on the PCB, but their physical shields and return paths remain distinct. Do not solder the loop foil/tail to enclosure foil. Do not use mounting hardware as either an extra loop-shield return or an extra enclosure-foil bond. Retain enclosure-foil cutback at openings, including the current **≥3 mm exclusion around the complete J7 body/barrel/nut**, and clearance from the winding cover port and raw cell metal.

**Important inspection limit:** a DMM across the two gap edges can read continuity through the rest of the C-shaped strip. That reading cannot establish whether the gap has been bridged. Inspect the entire gap and trace every possible conductive path; no specialist RF instrument is needed for this construction inspection.

## 9. CAD-derived wire-length estimates

**CAD-derived estimate, not measured cut length.** The current generator sums the actual interrupted turn polylines, the seven smooth tray crossovers, and the external/internal lead centrelines. It no longer assumes every turn is π × 219.6. Source values are in [geometry.json](validation/antenna-fdm/geometry.json) and the [build CSV](ANTENNA_REVA_BUILD_DATA.csv).

| J4 lead | CAD path, mm | Separate service reserve, mm |
| --- | ---: | ---: |
| 1 | 52.52 | 3 |
| 2 | 44.70 | 3 |
| 3 | 44.24 | 3 |
| 4 | 43.76 | 3 |
| 5 | 45.07 | 3 |
| 6 | 42.83 | 3 |
| 7 | 43.58 | 3 |

| Element | Turns + CAD crossovers, mm | Lead paths, mm | Separate service reserve, mm | CAD subtotal, mm | Final cut length |
| --- | ---: | ---: | ---: | ---: | --- |
| W1 | 4117.67 | 97.22 | 6.0 | **4220.88** | TBD |
| W_RX | 648.79 | 87.99 | 6.0 | **742.78** | TBD |
| W_VR | 1909.71 | 87.89 | 6.0 | **2003.6** | TBD |
| Loop shield return | — | 47.45 | 3 | **50.45** | TBD |

The retained **3 mm reserve per external lead** is a DESIGN ASSUMPTION. Actual jackets, connector terminations, enamel stripping/splices, bend dressing and retention consume additional length that is **TO BE FINALIZED BEFORE PRODUCTION BUILD**. These are provisional path budgets, not guaranteed minimum cut lengths. Dry-route from stock before cutting and retain service slack. The required E feed is still ≤20 mm, but its cut length is not modeled; the whip itself remains a separate 210 mm CAD envelope.

The shield's nominal developed coverage is 46.6 mm across its three faces. Circumferential lengths differ by radius; the outer wall has about 710.28 mm of open arc, but this is not a reliable flat-strip cut length for top/bottom faces. Final foil cutting/folding method and assembly allowance remain TBD. Never add overlap allowance across the 6 mm gap.

## 10. Practical build sequence

1. Print and inspect the complete U-carrier base down and structural lid smooth foil face down, lips/collars/keepers upward, with supports disabled. Use quarters/splices only as fallback; join and fit-check them before winding. The repository targets **≤0.3 mm groove discontinuity** at joints as a **DESIGN ASSUMPTION**; actual printed registration/rigidity is **TO BE VERIFIED ON REV-A HARDWARE**.
2. For a one-piece ring, dry-fit the fixed fork interfaces; for fallback, index/join the quarters with flat underside splices and insulating hardware. Confirm ten top-open grooves, smooth mounting detours and the open tray at 110°. Locate and mark the shield gap at 90° separately.
3. Identify the loop +Z viewing face and groove 1. Leave sufficient stock for the defined lead route and service reserve. Wind **W1 six turns** through grooves 1–6; make transitions only at the comb. Mark start W1• and record circulation viewed from +Z.
4. Wind **W_RX one turn** in groove 7. Label both ends WRX1/WRX2 without a dot.
5. Wind **W_VR three turns** in grooves 8–10, circulating from its start in the **same direction as W1**. Mark start WVR•; label finish separately. Inspect insulation at all joints/transitions.
6. Route three identified pairs toward the enclosure along the defined lead paths, keeping forks/fasteners clear. Preserve service reserve, avoid sharp bends and qualify the actual wire/jacket bend dressing before forcing it into the tray. Do not cut the leads until the complete connector route has been dry-fitted.
7. With J4 disconnected, check continuity of each winding and isolation between windings. Do not add electrical junctions between them.
8. Flip the printed **nonconductive structural lid**, align its lip openings to the 110° tray, and dry-fit after checking insulation and wire height. Confirm keeper/collar seating, bond both overlap lips using the qualified adhesive, cure, then repeat winding checks. Apply foil over the lid, around the outside and onto the underside before mounting the ring. Preserve the full-width **6 mm gap at 90°**; no overlap, metal clip or conductive bridge. Keep the foil continuous at the 110° comb.
9. Attach one shield-return lead using an insulated, mechanically sound termination. Route through the open tray/inner cover edge and unchanged enclosure cover port; keep it clear of winding insulation. Exact attachment/retention is an open production detail. Check all windings isolated from foil.
10. Fit the seven identified leads through the smooth Ø5.6 cover port with removable insulated strain restraint. Terminate to J4: W1•/finish 1/2, WRX1/WRX2 3/4, WVR•/finish 5/6, shield 7, **8 empty**. Verify mating orientation from pin 1.
11. Install the E antenna at the CAD upper-end position/orientation. Connect its short feed to **J9.1**, protected counterpoise/return to **J9.2** according to the frozen interface. Keep the feed ≤20 mm and away from clock/VFO and button-current wiring.
12. Inspect the existing momentary SW2/J10 harness: J10.1→SW2.2, .2→SW2.3, .3→SW2.5, .4→SW2.6; SW2.1/.4 unused. Keep the defined **≤25 mm** harness restrained, pairing 1/2 and 3/4 where compatible with switch terminals. Do not preload or latch the button.
13. Mount the frame/grip with insulating forks. Connect the separate enclosure foil through **TP4 only**, retaining opening/jack/cell exclusions. Check that no hardware, cable or foil forms an unintended closed turn or extra loop-shield return.
14. Complete the checks below before power-up. The receiver board must separately pass its [staged bring-up](BRINGUP_REVA.md) before live-pack operation; an antenna continuity check does not qualify the power/protection circuit.
15. Align CT1 in normal magnetic mode, then RV4 in the intended holding position. Repeat installed checks after closing the enclosure and fitting the qualified insulated battery.

## 11. Pre-power multimeter and visual checklist

Disconnect USB and battery; **unplug J4 and J9 from the receiver PCB** for antenna-only resistance/isolation tests. On the connected PCB, W1 finish and shield intentionally share ground, W_RX has bias/attenuator paths and J9 has protection/gate-return paths; those are not winding insulation tests. No exact winding DC-resistance limit is defined.

| Check | Expected result / method |
| --- | --- |
| W1 continuity | J4 harness contacts 1–2 conduct through six-turn winding; no open/intermittent lead |
| W_RX continuity | Contacts 3–4 conduct through one-turn winding |
| W_VR continuity | Contacts 5–6 conduct through three-turn winding |
| W1 isolated from W_RX | No continuity between either W1 end and either W_RX end on disconnected assembly |
| W1 isolated from W_VR | No continuity between either W1 end and either W_VR end |
| W_RX isolated from W_VR | No continuity between either W_RX end and either W_VR end |
| All windings isolated from shield | No continuity from contacts 1–6 to foil/return contact 7 |
| Shield return | Continuity from the foil to contact 7; trace **one physical return only** |
| Shield is not closed around loop | **Visual/path inspection:** full-width 6 mm gap, no foil overlap, adhesive/solder/wire/hardware bridge; DMM across edges alone cannot prove this |
| Shield has no extra bond | No foil contact to enclosure shield, forks or mounting hardware; inspect with removable returns detached as needed |
| J4.8 remains NC | Empty harness contact, no added wire; PCB pin remains explicit NC |
| E antenna/feed | Continuity to J9 harness contact 1; no short to contact 2/protected ground on disconnected antenna assembly |
| J9 orientation | Pin 1 E-ANT, pin 2 protected GND; no raw-negative wire |
| Turns and dots | Visually count 6/1/3 and trace W1•/WVR• starts; a DMM cannot establish turns or magnetic polarity |
| Service/insulation | No pinching at tray/flat cover, no enamel abrasion, no conductive frame path, strain restraint releases without pulling windings |

After reconnecting, verify pin identities and sole physical shield returns once more. Continuity between loop and enclosure shields through PCB protected ground is expected; it does not prove an unwanted direct physical bond exists. Inspect the external assembly independently of PCB checks.

## 12. CT1 loop-resonance alignment

**CONFIRMED BY FROZEN REV-A DESIGN:** the alignment frequency is **near 3.56 MHz**, from M2 and current [bring-up stage 19](BRINGUP_REVA.md). CT1 is an internal construction alignment through its existing Ø5 access hole. It is not an operating tuning control.

1. Complete receiver board bring-up and normal frequency alignment first. Fit all three windings, gapped shield and normal receiver connections. Use the intended holding/configuration, a qualified battery supply and **USB disconnected**. Leave SW2/V/R **released**.
2. Use a **weak carrier near 3.560 MHz**, preferably from a generator through a loose coupling loop with recorded placement. Tune RV1 for the approximately 1 kHz wanted beat: the fixed lower-sideband receiver requires LO above the carrier. A distant weak transmitter can also be used.
3. Set RV3 fully CW for maximum sensitivity as specified by bring-up; keep the source weak enough to avoid clipping. Adjust **CT1 for maximum small-signal audio response**. Received-noise maximum is a coarse fallback where no known weak signal is available; nearby interference/self-generated tones can mislead it. A generator/coupling fixture is preferable for a reproducible check.
4. Respect CT1's documented **180° travel and limited ten-cycle adjustment life**; do not force an end stop or repeatedly sweep it. Record its final position, fixture and assembly state.
5. Check receive coverage at **3.500, 3.560 and 3.620 MHz**, and response at representative attenuated settings. Repeat after enclosure foil, battery and covers are installed, and log any shift.

An end-stop peak or inability to peak indicates actual loop L/total C/loading differs from the assumptions. Check turn count, shorts, shield gap, foil/wire construction, lead routing and connections; record actual L/resonance if equipment is available. **Investigate construction before changing receiver design.** Historical component/winding substitution discussions do not authorize such changes to this frozen Rev-A build.

## 13. RV4 V/R field alignment and reversal

**CONFIRMED BY FROZEN REV-A DESIGN:** RV4 is the internal **1 kΩ balance rheostat**, controlling injection amplitude; maximum resistance gives minimum injection. No phase adjustment or front-panel polarity switch exists. Follow the M5 procedure:

1. Align CT1 in normal mode first. Confirm ordinary magnetic figure-eight minima with SW2 released. Connect the E antenna and verify the momentary button/harness. Start **RV4 at maximum resistance**, minimum injection; determine resistance/setting without assuming an undocumented screw rotation direction.
2. Use a stable, sufficiently distant transmitter in an open area away from nearby conductive objects/buildings. The inherited **≥100 m** recommendation is a useful starting point, **not a guarantee of far-field conditions**. USB stays disconnected; hold the receiver at its normal orientation/height with a charged, qualified cell.
3. Tune a comfortable approximately 1 kHz beat and choose an unclipped audio level with RV3. Identify the magnetic-lobe axis and record the intended front/rear lobe directions.
4. Point the intended **rear lobe direction toward the transmitter**, press/hold V/R, and reduce RV4 resistance until audio reaches its deepest rear minimum. Keep grip, height and orientation steady. Minimize actual audio rather than attempting to set a calculated resistance or ideal equal amplitudes.
5. Turn through 180° to check the intended front: pressing should reinforce reception there. If the sense is reversed, **release V/R, power off, and swap only W_VR leads at J4.5/J4.6**, then repeat alignment. Keep the original winding-start identity labels so this correction is recorded.
6. Release V/R and verify the original figure-eight/minimum is retained. Repeat at nearby frequencies, ordinary hand positions and representative signal levels. Record switching pops, pressed/released resonance changes and rear-minimum repeatability.

Do not swap W1 ground/shield, W_RX, QSD select order or switch-harness pins to reverse sense. An analyzer is not required for ordinary alignment. A shallow rear minimum can arise from phase, environment, geometry or loading even when RV4 has enough amplitude range. **Achieved rear-null depth and V/R ratio: TO BE VERIFIED ON REV-A HARDWARE.**

## 14. Rev-A antenna measurements to record

All result fields below are intentionally unfilled: **TO BE VERIFIED ON REV-A HARDWARE**. Record board/source revision, actual wire/foil/whip materials and dimensions, turn/dot checks, instruments, fixture geometry, temperature, transmitter, height/grip, RV3 position, shield/enclosure/battery state and repeatability. Distinguish unloaded winding Q from installed/receiver-loaded Q.

| Measurement | Record / method | Rev-A result |
| --- | --- | --- |
| W1 measured inductance | Frequency, fixture and shield state; disconnect PCB tuning network for winding-only measurement | TBD |
| W1 measured Q, if equipment available | Test frequency and unloaded versus loaded state | TBD |
| CT1 final position / effective capacitance, if available | Position, measurement method and remaining adjustment margin | TBD |
| Loop resonance frequency / bandwidth | Normal mode; weak documented coupling; band edges and RV3 settings | TBD |
| Installed-enclosure resonance shift | Before/after enclosure foil and cover, otherwise identical setup | TBD |
| Installed-battery resonance shift | Before/after installed battery with comparable powered test setup; avoid changing fixture at the same time | TBD |
| W_RX/W_VR coupling behaviour | Loading, transfer/bandwidth and available mutual/coupling measurements; no assumed unity coupling | TBD |
| Received sensitivity comparison | Repeatable field/fixture and audio SNR; compare PRX80/PRX80S/Spätzle under comparable conditions | TBD |
| V/R trimmer final setting | RV4 resistance/position, grip and field setup; note any J4.5/.6 swap | TBD |
| Achieved rear-null behaviour | Pressed/released polar response, depth/ratio if measurable, repeatability and several frequencies/levels | TBD |
| Operator hand/body effect | Resonance, magnetic minima and V/R null with normal grip changes | TBD |
| E-antenna influence | Actual dimensions/construction, pickup/phase/balance and nearby-object sensitivity | TBD |
| Pressed/released loading and transients | Resonance/noise changes, released figure-eight retention and audible pops | TBD |
| Self-radiation observations | Complete installed receiver; mandatory repeatable **10 m** audible-interference comparison from acceptance plan | TBD |
| Physical construction/service | PETG flatness/warping, measured groove/web dimensions and wire removal, insulation, joints/forks, cover/foil retention/gap, port/strain relief and connector access | TBD |

The current [hardware acceptance plan](ACCEPTANCE_REVA.md) defines the wider receiver tests and 10 m procedure. No measured inductance, Q, V/R ratio, sensitivity or competition compliance is claimed here.

## 15. Troubleshooting

| Symptom | Checks supported by the frozen design |
| --- | --- |
| No or very weak receive | Inspect for closed/overlapped loop shield; check six W1 turns, J4.1/.2, continuity and winding-to-shield shorts; confirm CT1 can peak; check W_RX/J4.3/.4 and normal receiver/QSD bring-up |
| CT1 peaks only at end stop | Check construction/lead/shield capacitance, wrong turns or shorts; measure L/resonance if possible and record the finding before any design change |
| No V/R effect | Check required E antenna/J9 feed and ground, momentary SW2/J10 wiring, W_VR continuity/J4.5/.6, RV4 range and V/R-stage bring-up; a missing E path cannot be fixed by loop turns alone |
| V/R works backwards | Power off and swap **only J4.5/J4.6**; repeat RV4 rear-minimum alignment |
| V/R minimum shallow | Recheck RV4 in normal grip/height and unclipped distant field; inspect W_VR geometry/polarity, E-antenna placement and nearby conductive objects; phase, ground/environment/operator and loading can limit cancellation |
| Released magnetic pattern changes noticeably | Check unwanted closed shield/extra physical bonds and winding wiring; record inactive-stage loading, detuning or pickup for first-hardware investigation |

## 16. Source checks and remaining construction decisions

The electrical topology, J4/J9 assignments, 6/1/3 turns, relative dots, required E antenna, 6 mm shield gap at 90° and exit at 110° are retained. **The plastic frame and winding placement intentionally supersede the old M6 geometry.** W1 remains close to its 219.6 mm target as quantified in section 3; the auxiliary windings move inward under the user's clarification. No PCB, electrical fabrication or reference files are modified.

Use the current [FDM JSON](../mechanical/antenna-fdm.json), [generated SCAD geometry](../mechanical/antenna-fdm-parameters.scad), build views and validation report for antenna manufacture. M6 parameters/BOM and prior mechanical audit images retain historical geometry and must not be used as this frame's dimensions or wire cut list. Old body-orientation lead-regeneration commands must not overwrite the current antenna paths; use `scripts/antenna_fdm.py`. Frame/cover retention, fastener lengths, lead/foil termination and all RF/physical qualification remain open as marked above.

| Source | Authority used in this guide |
| --- | --- |
| [Native antenna schematic](../hardware/kicad/02_antenna_rf.kicad_sch), [root hierarchy](../hardware/kicad/ardf80-ng.kicad_sch), [PCB](../hardware/kicad/ardf80-ng.kicad_pcb), [released netlist](../hardware/fabrication/rev-a/reports/netlist.xml) | Actual J4/J9 pin nets, C11/CT1/R12, active V/R path and PCB labels |
| [Interfaces](../hardware/INTERFACES.md), [service patch](REVA_SERVICE_PATCH.md), [release/assembly documentation](../hardware/fabrication/rev-a/README.md) | Current connector labels, ground/shield separation and service access |
| [Current mechanical notes](../mechanical/README.md), [SCAD](../mechanical/receiver-envelope.scad), [parameters](../mechanical/m6-parameters.scad), [constraints](../mechanical/m6-envelope.json), [lead paths](../mechanical/winding-leads.scad) | Historical M6 frame; frozen rolled-body and whip placement; current antenna dimensions use the FDM sources above |
| [Mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv), [orientation review](validation/body-orientation/README.md) and [numeric audit](validation/body-orientation/review.json) | Historical material/lead assumptions, superseded for the antenna by the FDM build geometry |
| [M2](MILESTONE_2.md), [M5](MILESTONE_5.md), [M6](MILESTONE_6.md), [Design](DESIGN.md) | Resonance assumptions, relative polarity, E/H combination, frame assignments and historical limits |
| [M7A](MILESTONE_7A.md), [M7B](MILESTONE_7B.md), [M7C](MILESTONE_7C.md) | Completed RF/V/R routing, single shield returns, final assembly and hardware-verification boundary |
| [Bring-up](BRINGUP_REVA.md), [acceptance](ACCEPTANCE_REVA.md) | Actual 3.56 MHz CT1 procedure, RV4 field alignment and unmeasured prototype checks |
| [Immutable DF1FO reference](../reference/fjrx80dc.doc) | Inherited V/R operating principle and distant-transmitter alignment only |

**TO BE FINALIZED BEFORE PRODUCTION BUILD:** exact winding/lead conductor and insulation specification; wire/foil tolerances and adhesive/retention; comb-transition dressing; mating connectors/crimps/terminations and resulting final cut lengths; shield-lead attachment; E-whip conductor/material/base/contacts; durable front/rear marking; print/fastener/strain-restraint production details. Use the documented prototype assumptions without presenting them as finalized specifications.

**TO BE VERIFIED ON REV-A HARDWARE:** printed/mechanical fit, winding insulation/service slack, actual L/Q/parasitics/coupling, CT1 coverage and installed detuning, sensitivity/loading, E-antenna/operator/environment influence, RV4 range/phase/rear-null behaviour, switching effects and self-radiation. Record failures; this guide does not authorize redesign or alteration of frozen design files.
