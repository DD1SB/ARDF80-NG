# ARDF80-NG Rev-A antenna construction and alignment

**Rev-A PROTOTYPE — hardware validation pending.** This guide consolidates the frozen antenna system at source commit `933366bcbbb2d4670d314d911ea5cf8edad996bc`. It does not change the electrical design, winding counts, polarity, frame, enclosure or fabrication package. Build all three windings **and the E antenna**. The windings alone cannot resolve front/rear ambiguity.

Status labels used throughout:

- **CONFIRMED BY FROZEN REV-A DESIGN:** defined connectivity, winding assignments or nominal CAD geometry; this does not mean measured performance.
- **DESIGN ASSUMPTION:** a material, electrical parameter or assembly allowance used by the repository's model/BOM, without hardware confirmation.
- **TO BE VERIFIED ON REV-A HARDWARE:** a physical fit or RF result that must be measured on the prototype.
- **TO BE FINALIZED BEFORE PRODUCTION BUILD:** an incomplete material specification, termination or construction detail. Do not fill these gaps with an arbitrary wire or foil product.

## 1. Complete antenna system

**CONFIRMED BY FROZEN REV-A DESIGN:** the system consists of a printed air-core frame, six-turn W1, one-turn W_RX, three-turn W_VR, an insulating winding cover, a gapped copper loop shield, seven leads to J4, and a separate E antenna at J9. The receiver's existing V/R electronics and momentary SW2/J10 harness complete the direction-sensing path.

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

## 3. Frame, winding positions and cable exit

**CONFIRMED BY FROZEN REV-A DESIGN:** the following nominal dimensions come from [receiver-envelope.scad](../mechanical/receiver-envelope.scad), its [parameters](../mechanical/m6-parameters.scad) and [JSON constraints](../mechanical/m6-envelope.json). Dimensions are in mm.

| Feature | Defined nominal geometry |
| --- | --- |
| Loop construction | Printed air-core frame; no ferrite core |
| Winding centreline | Radius 109.8; **mean diameter 219.6** for all ten turns |
| Frame | **228 outer diameter**, 208 nominal clear inner diameter, 18 axial depth; local splices project inward beyond the nominal clear ID |
| Grooves | Ten indexed circular-profile grooves, centre pitch **1.2**, nominal profile **Ø0.8** |
| Groove radial location/depth | Profile spans R109.4–110.2; support-cylinder outer surface R110. Thus nominal inward cut depth is **0.6**, derived from the CAD profile; this is not a rectangular 0.8-wide/deep slot |
| Groove stack | Centres Z−5.4 through Z+5.4; profile envelope 11.6 axial width |
| Insulating cover / shield support | Removable sleeve from R110.4 to R111.2, **0.8 radial thickness**, 14 axial width, Z−7…+7 |
| Loop copper shield | At R111.2, nominal 14 axial width; model thickness 0.05; material status in section 7 |
| Shield gap | **6 mm circumferential arc gap centred at 90° (+Y/top)** |
| Winding comb / cable exit | **110°**, distinct from shield gap; frame cut uses a 4-wide tangential opening, 14 axial height, radial cut R104…114 |
| Shield-return bore | Ø1.2 radial bore through insulating sleeve at the existing 110° comb; foil remains continuous there |
| Frame joints | Four quarters; joint planes **45°, 135°, 225°, 315°**; `segment=0..3` selects the CAD quadrant |
| Joint registration | Two nominal 3 mm insulating dowels in Ø3.4 holes plus two nylon M3 clamps in Ø3.6 holes per joint; internal splices |
| Body attachment | Four insulating forks at frame angles 65°, 115°, 245°, 295°, attachment radius 104.5; do not add a conductive annulus |

Angles are measured in the fixed loop XY plane, from +X toward +Y, viewed from +Z. The current complete electronics/grip group is rolled −90° about Y; **the loop, grooves, shield and angles do not roll**. Winding order below uses fixed loop Z, avoiding ambiguous enclosure “front/back” descriptions.

### Winding placement and groove map

**CONFIRMED BY FROZEN REV-A DESIGN:** the ten paths are stacked across the frame's axial depth at the **same radius**, not at ten different loop diameters. They are turns of **three separate windings**, not ten electrically independent windings. The physical order is taken from the actual `frame()`/`windings()` CAD and its unchanged groove assignments:

| Groove (−Z to +Z) | CAD index | Centre Z, mm | Winding | Turn number | Direction in build views | Start/end relationship at 110° comb |
| --- | --- | ---: | --- | ---: | --- | --- |
| G1 | 0 | −5.4 | W1 | 1 | CW illustration* | **W1• start → J4.1**; continue to G2 |
| G2 | 1 | −4.2 | W1 | 2 | Same as G1* | From G1, then G3 |
| G3 | 2 | −3.0 | W1 | 3 | Same as G1* | From G2, then G4 |
| G4 | 3 | −1.8 | W1 | 4 | Same as G1* | From G3, then G5 |
| G5 | 4 | −0.6 | W1 | 5 | Same as G1* | From G4, then G6 |
| G6 | 5 | +0.6 | W1 | 6 | Same as G1* | From G5; **W1 end → J4.2** |
| G7 | 6 | +1.8 | W_RX | 1 | Either; two-headed arrow | Both ends at comb → **J4.3 / J4.4**; no dot |
| G8 | 7 | +3.0 | W_VR | 1 | Same as W1* | **W_VR• start → J4.5**; continue to G9 |
| G9 | 8 | +4.2 | W_VR | 2 | Same as W1* | From G8, then G10 |
| G10 | 9 | +5.4 | W_VR | 3 | Same as W1* | From G9; **W_VR end → J4.6** |

*CW arrows are an **illustration convention viewed from loop +Z**, following the existing drawn comb endpoints. Absolute CW/CCW circulation is not an additional frozen requirement. Record W1's circulation from its dot and use the **same relative circulation for W_VR from its dot**. W_RX has no required polarity; its two-headed arrow deliberately does not choose one. In the preview, round markers identify the two dotted starts; square markers identify the other ends and shield tail. Markers/arrows are oversized annotations, not wire or frame dimensions.

The grooves are on the **outside circumference** of the winding support, facing radially outward. The relieved C-section inside the frame is not the winding channel. With covers removed, install W1 in G1–G6 first, then W_RX in G7 and W_VR in G8–G10. The wires lie in the Ø0.8 groove profiles at R109.8. Their Ø0.6 preview bodies use the same centrelines and comb cut as the original winding model; they are not floating approximations. Fit the nonconductive R110.4–111.2 sleeve over them afterward, then copper foil **outside the sleeve**. The printed outer retaining lips are separate from the groove stack. The cross-section below shows this relationship without depending on perspective.

![All ten paths on the frozen grooves](validation/antenna-build-view/B-all-windings.png)

![True radial cross-section and explicit groove indices](validation/antenna-build-view/F-cross-section.png)

All starts, ends and transitions between successive grooves belong at the keyed comb. CAD shows individual circular turns interrupted at that comb, not a complete spiral transition or solder/crimp termination. Exact transition dressing, retention and joint details are **TO BE FINALIZED BEFORE PRODUCTION BUILD**; verify they fit without shorting or crossing neighbouring grooves. Do not add turns or move a winding to another position.

The [current mechanical assembly notes](../mechanical/README.md) define the upper component-side cover port: local **(−5.73,79,26)**, world/assembly **(−16.5,79,3.77)**, **Ø5.6**, with 0.5 mm inner/outer chamfers. Three labelled pairs and one insulated shield-return wire pass through it. [winding-leads.scad](../mechanical/winding-leads.scad) contains their separate routes from native J4 pads to the comb.

Retain the **≤55 mm external route allowance**, paired winding leads, removable strain restraint and service access. CAD's longest external route is about 35.16 mm, or 38.16 mm including its 3 mm reserve. The shield lead has a longer internal route; 55 mm is not its complete cut length. Disconnect J4 before removing the cover and release the restraint instead of pulling winding ends. Actual jackets, bends, connector fit and strain relief are **TO BE VERIFIED ON REV-A HARDWARE**.

The circular paths stop at the 110° comb; the coloured service leads start at those frozen endpoints and run through the upper cover port toward their actual J4 anchors. In the exit view the upper cover is ghosted, labels identify all seven leads, and the teal wire is the **sole J4.7 shield return**. W1 and W_VR turn-to-turn connections remain at the comb, but exact crossover dressing is **TO BE FINALIZED BEFORE PRODUCTION BUILD**. No new crossover route is asserted by the visualization. Dry-route each continuous winding and its leads without changing groove positions or adding turns.

![Comb, upper service-cover port, seven leads and J4 connections](validation/antenna-build-view/G-lead-exit.png)

![Separate shield and magnified six millimetre gap](validation/antenna-build-view/H-shield.png)

The shield's **6 mm full-width gap is at 90°**, separate from the lead exit at 110°. Install it only after inspecting the winding insulation and fitting the insulating sleeve. **DO NOT BRIDGE SHIELD GAP.** The shield image uses the actual thin foil geometry, with an enlarged camera detail rather than an enlarged physical gap or foil thickness.

### Build-preview controls and images

Open [receiver-envelope.scad](../mechanical/receiver-envelope.scad) and select **`view="antenna_build"`** for an F5 preview; `build_view=true` is an equivalent shortcut when a physical part view is not selected. The default assembly view and all physical part modules retain their frozen geometry. The added [build-view helper](../mechanical/antenna-build-view.scad) contains only optional visualization geometry.

| Control | Effect in build preview |
| --- | --- |
| `show_windings` | All ten dummy conductor paths on/off |
| `show_w1`, `show_wrx`, `show_wvr` | Select winding groups and their service-lead pairs independently |
| `show_shield` | Separate semi-transparent foil and its single return on/off |
| `show_winding_labels`, `show_winding_direction` | Groove/connector annotations and direction arrows on/off |
| `show_section_view` | True orthographic radial/axial section at 15°, between ribs and away from joints/comb/gap |
| `show_build_frame`, `show_build_cover` | Frame and nonconductive sleeve independently on/off |
| `build_cutaway` | Removes a 50° right-hand frame/sleeve sector **for inspection only** |
| `build_frame_alpha`, `build_cover_alpha`, `build_shield_alpha` | Preview transparency; conductors stay opaque |
| `show_build_leads` | Frozen seven service paths and endpoint markers on/off |
| `build_detail="exit"`, `show_build_body=true` | Close-up geometry with ghosted upper service-cover context |

**Build mode is preview-only:** ordinary STL/F6 rendering in this mode fails with an explicit export-guard message. Use the physical part selections below for printing. Those selections take priority even if build/debug flags are accidentally enabled, so dummy wires, labels, arrows, ghosted covers and cutaways cannot enter the frame STL through this mode.

The eight fixed-camera images and regeneration commands are indexed in [the build-view review](validation/antenna-build-view/README.md): [A normal loop](validation/antenna-build-view/A-normal.png), [B all paths](validation/antenna-build-view/B-all-windings.png), [C W1 only](validation/antenna-build-view/C-w1.png), [D W_RX only](validation/antenna-build-view/D-wrx.png), [E W_VR only](validation/antenna-build-view/E-wvr.png), [F section](validation/antenna-build-view/F-cross-section.png), [G exit](validation/antenna-build-view/G-lead-exit.png), [H shield/gap](validation/antenna-build-view/H-shield.png). W1 is red, W_RX blue and W_VR purple in B–H; A shows the unchanged complete assembly with CGAL rendering. Camera projection is orthographic throughout.

### Frozen frame print/export mode

Set **`build_view=false; view="frame"`** to export the full frozen ring. It has **228 mm OD**, so the available usable print area must accommodate that diameter. For the existing nominal 220 mm bed strategy, export **four quarters** with `view="frame_quadrant"; segment=0..3`, plus **four copies** of `view="splice"`. No segmentation or joint geometry is changed.

| Print output generated locally | Physical selection / quantity |
| --- | --- |
| `build/antenna-reva-print/frame.stl` | `view="frame"`; one full ring |
| `build/antenna-reva-print/frame-quadrant-0.stl` | `view="frame_quadrant"; segment=0`; angles 45°–135° |
| `build/antenna-reva-print/frame-quadrant-1.stl` | `segment=1`; 135°–225° |
| `build/antenna-reva-print/frame-quadrant-2.stl` | `segment=2`; 225°–315° |
| `build/antenna-reva-print/frame-quadrant-3.stl` | `segment=3`; 315°–45° across 0° |
| `build/antenna-reva-print/splice.stl` | `view="splice"`; print four |
| `build/antenna-reva-print/insulating-sleeve.stl` | Existing `covers()` module only; full Ø222.4 sleeve, requiring adequate bed area |

Fit all four quarters and splices first, register joints at **45°/135°/225°/315°**, and verify groove alignment before winding. The established order remains frame assembly → W1 → W_RX → W_VR → insulation checks → removable sleeve → gapped copper shield → final wiring/alignment. Do not wind separate quarter coils or introduce electrical joints at the frame joints. The sleeve export is the existing unsegmented CAD part; this task does not invent smaller-bed sleeve segmentation or clip geometry.

Generate and verify those meshes with:

```sh
python3 scripts/verify-antenna-build-view.py
```

On a system with OpenSCAD on PATH, a direct full-frame export is:

```sh
mkdir -p build/antenna-reva-print
openscad -D 'view="frame"' -D 'build_view=false' -o build/antenna-reva-print/frame.stl mechanical/receiver-envelope.scad
```

The [validation record](validation/antenna-build-view/validation.json) compares baseline and current print meshes and checks closed/manifold output, unchanged physical-module bodies and parameters, 6/1/3 paths in the actual grooves, shield/exit angles, and build-mode export rejection. Local meshes remain generated working outputs under ignored `build/`; regeneration does not touch the fabrication package. Physical print fit and actual wire/foil construction remain **TO BE VERIFIED ON REV-A HARDWARE**.

## 4. What each winding does

### W1 — main magnetic/resonant loop winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **six turns**, one per groove 1–6, starting at groove 1/110° comb and finishing at groove 6/comb. Mark the start permanently as **W1•**, record its circulation viewed from +Z, and connect start to **J4.1**, finish to **J4.2**.

W1 receives the magnetic component of the radio signal and resonates with the PCB's **C11=56 pF C0G/NP0** and **CT1=5.5–65 pF**. **R12=18 kΩ** is the fixed parallel damping resistor. CT1 is the construction resonance adjustment, not the operator's frequency control. W1 alone gives the normal approximately bidirectional figure-eight response, with a 180° direction ambiguity.

**DESIGN ASSUMPTION:** M2 uses **22.5 µH nominal W1 inductance**, an initial **20–25 µH** range, **unloaded Q=150** and **2–8 pF** additional capacitance. Its capacitance tolerance calculation also checks **18–27 µH corners**; these are calculation bounds, not measured or accepted hardware limits. **TO BE VERIFIED ON REV-A HARDWARE:** actual W1 inductance, unloaded/loaded Q, self/shield capacitance, losses, resonance and alignment coverage with all windings and receiver attached.

### W_RX — receiver coupling winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **one turn in groove 7**, with both ends at the 110° comb, and connect to **J4.3/J4.4**. It magnetically couples W1's tuned signal into the receiver through the RF attenuator and QSD. It is **not the V/R winding**. There is no additional PCB transformer.

Keep it insulated from W1, W_VR and shield. No relative polarity is required; label its ends WRX1/WRX2 without a dot. The six-to-one turns ratio is defined; ideal voltage/impedance transformation assumes a coupling coefficient that has not been measured. Coupling, detector loading and useful receive bandwidth are **TO BE VERIFIED ON REV-A HARDWARE**. Historical alternative winding suggestions are not the frozen Rev-A build: use one turn.

### W_VR — V/R injection winding

**CONFIRMED BY FROZEN REV-A DESIGN:** wind **three turns in grooves 8–10**, starting at groove 8/comb and finishing at groove 10/comb. Mark start **WVR•**, use the **same circulation as W1 viewed from +Z**, and connect start to **J4.5**, finish to **J4.6**. It shares W1's nominal mean diameter/axis but has no direct electrical connection to the other windings or shield at the frame.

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

**DESIGN ASSUMPTION:** M5 specifies a short whip in the **20–22 cm class**. Current CAD/BOM represent an **insulated flexible 210 mm whip, about Ø1.5 mm envelope**, extending along +Y from the grip's upper end. The local base is **(12,84,18)**; after the current whole-body roll it is world **(−8.5,84,21.5)**. The Ø4 base passage is shown in CAD. The whip lies ahead of the loop thickness, with about **11.75 mm nominal clearance** to the frame's Z envelope. This is placement/clearance evidence, not a specified conductor material or measured effective height.

Keep the **J9-to-base feed ≤20 mm**, as defined by the mechanical interface, directly connected and restrained near the high-impedance input. Do not introduce long coax or a long feed. Exact feed route/cut length is not modelled. Conductor material, flexible construction, insulation, base fitting and contacts are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

M5's **0.10–0.11 m effective height** and **3–8 pF antenna capacitance** are **DESIGN ASSUMPTION**. Actual E pickup, phase, operator/body/ground effects and the resulting balance range are **TO BE VERIFIED ON REV-A HARDWARE**. A missing E antenna cannot be compensated by the three loop windings.

## 7. Wire and shield materials

### Wire specification not yet frozen

The [mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv) does specify **enamelled copper, about 0.5 mm bare diameter, finished outside diameter ≤0.6 mm**, classified **DESIGN ASSUMPTION**. This is useful prototype guidance, not an exact wire gauge/product or complete production specification. Solid versus stranded construction, exact copper diameter/tolerance, enamel type/grade/build and termination process are not defined: **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

The actual geometric constraints are ten Ø0.8-profile grooves at 1.2 mm pitch and the repository's **≤0.6 mm finished-OD limit**. Use that documented limit, not Ø0.8 as permission for thicker wire. Covers are nonconductive and keep foil away from wire. CAD models the seven leads at Ø0.6, with a **2.5 mm minimum bend-radius assumption** and about 0.04 mm minimum nominal jacket gap. Separate lead conductor/insulation specifications and strain restraint remain open. Actual fit, enamel integrity at joints, lead insulation and bend/service behaviour are **TO BE VERIFIED ON REV-A HARDWARE**.

PETG/ASA frame material, insulating dowels and nylon M3 frame hardware are existing **DESIGN ASSUMPTION** choices. Print/fit coupons before winding; do not use conductive filament or linked metal frame hardware. Winding adhesive/retention product, print settings and final fastener lengths are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

### Copper foil specification

The mechanical BOM and CAD already propose **copper foil, 14 mm wide × 0.05 mm thick**, explicitly **DESIGN ASSUMPTION**. The model places it over the removable nonconductive sleeve at R111.2 across Z−7…+7. **Copper foil exact width/thickness not yet frozen** as a production material specification; confirm the existing nominal dimensions rather than choosing another product. Thickness/width tolerances, temper, adhesive type, foil retention and lead attachment are **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

Foil must fit that sleeve/shield location, cover the winding region, preserve the **6 mm gap**, avoid overlap across it and permit one insulated lead through the sleeve bore to J4.7. Do not put copper directly against enamelled wire. Exact shield-loss/capacitance effects and mechanical retention are **TO BE VERIFIED ON REV-A HARDWARE**.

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

The gap is **6 mm along the nominal R111.2 foil arc**, about 3.0915° total; it is centred at 90°. It is not a second gap at the 110° lead exit. Keep foil continuous past the comb and route its single insulated tail through the sleeve's Ø1.2 bore. Frame quarter joints and clips must not bridge the top gap or provide a second shield return.

| Shield | Construction / physical return |
| --- | --- |
| **Loop shield** | Deliberately open/gapped; one return **J4.7 only**; no bond through brackets, frame hardware or enclosure foil |
| **Enclosure shield** | May be locally continuous; separate electronics shielding with one removable **TP4** connection |

Both return to protected ground on the PCB, but their physical shields and return paths remain distinct. Do not solder the loop foil/tail to enclosure foil. Do not use mounting hardware as either an extra loop-shield return or an extra enclosure-foil bond. Retain enclosure-foil cutback at openings, including the current **≥3 mm exclusion around the complete J7 body/barrel/nut**, and clearance from the winding cover port and raw cell metal.

**Important inspection limit:** a DMM across the two gap edges can read continuity through the rest of the C-shaped strip. That reading cannot establish whether the gap has been bridged. Inspect the entire gap and trace every possible conductive path; no specialist RF instrument is needed for this construction inspection.

## 9. CAD-derived wire-length estimates

**CAD-derived estimate, not measured cut length.** The circular path is `turns × π × 219.6 mm`: **689.89 mm per turn**. The CAD lead paths define J4-pad-to-comb centrelines; the [orientation audit](validation/body-orientation/review.json) supplies exact filleted lengths matching the current [lead geometry](../mechanical/winding-leads.scad). Those lengths are shown below with the existing **3 mm service reserve per lead**, a **DESIGN ASSUMPTION**.

| Lead | CAD routed centreline, mm | Service reserve, mm | Path plus reserve, mm |
| --- | ---: | ---: | ---: |
| J4.1 W1 start/dot | 49.14 | 3 | 52.14 |
| J4.2 W1 finish | 48.73 | 3 | 51.73 |
| J4.3 W_RX end 1 | 49.30 | 3 | 52.30 |
| J4.4 W_RX end 2 | 50.13 | 3 | 53.13 |
| J4.5 W_VR start/dot | 51.27 | 3 | 54.27 |
| J4.6 W_VR finish | 51.38 | 3 | 54.38 |
| J4.7 shield return | 54.13 | 3 | 57.13 |

| Element | Circular winding path, mm | Both leads / single return, mm | Separate service reserve, mm | CAD subtotal including reserve, mm | Final recommended cut length |
| --- | ---: | ---: | ---: | ---: | --- |
| W1, 6 turns | 4139.36 | 97.88 | 6 | **4243.24 (~4.243 m)** | TBD |
| W_RX, 1 turn | 689.89 | 99.43 | 6 | **795.32 (~0.795 m)** | TBD |
| W_VR, 3 turns | 2069.68 | 102.64 | 6 | **2178.32 (~2.178 m)** | TBD |
| Shield lead | — | 54.13 | 3 | **57.13 (~0.057 m)** | TBD |
| E-antenna feed | Not modelled | Route constraint ≤20 mm | TBD | TBD | TBD |

Subtotals use unrounded inputs. These are approximate path budgets: full circular turns plus defined leads, excluding the exact interrupted-comb transitions and extra length consumed by real solder/crimp/mating terminations. Those details are not fully modelled, so the subtotals **are not guaranteed minimum cut lengths**. Final cut lengths/additional termination allowance are **TO BE FINALIZED BEFORE PRODUCTION BUILD** and **TO BE VERIFIED ON REV-A HARDWARE**. Wind and dry-route from stock before cutting; preserve the documented service reserve and confirm connector reach without tension.

The BOM's “approximately 8 m” winding stock is an existing **DESIGN ASSUMPTION** procurement allowance, not a per-winding cut list. The nominal foil arc is `2 × π × 111.2 − 6 = 692.69 mm`; that is likewise a CAD-derived estimate, with **no overlap allowance across the gap**, not a measured foil cut length. The E-whip's 210 mm model length is separate from its ≤20 mm feed.

## 10. Practical build sequence

1. Print and inspect the unchanged frame quarters, splices, nonconductive covers/clips and insulating attachment parts. Fit joints and clamps before winding. The repository targets **≤0.3 mm groove discontinuity** at joints as a **DESIGN ASSUMPTION**; actual printed registration/rigidity is **TO BE VERIFIED ON REV-A HARDWARE**.
2. Assemble/index the four quarters using insulating dowels and nylon clamps. Confirm ten grooves, correct order, no sharp edges and clear comb at 110°. Locate and mark the shield gap at 90° separately.
3. Identify the loop +Z viewing face and groove 1. Leave sufficient stock for the defined lead route and service reserve. Wind **W1 six turns** through grooves 1–6; make transitions only at the comb. Mark start W1• and record circulation viewed from +Z.
4. Wind **W_RX one turn** in groove 7. Label both ends WRX1/WRX2 without a dot.
5. Wind **W_VR three turns** in grooves 8–10, circulating from its start in the **same direction as W1**. Mark start WVR•; label finish separately. Inspect insulation at all joints/transitions.
6. Route three identified pairs toward the enclosure along the defined lead paths, keeping forks/fasteners clear. Preserve the 2.5 mm model bend radius and service reserve; check real wire before forcing bends. Do not cut the leads until the complete connector route has been dry-fitted.
7. With J4 disconnected, check continuity of each winding and isolation between windings. Do not add electrical junctions between them.
8. Fit the removable **nonconductive sleeve** over the winding region. Apply the copper loop shield outside it. Preserve the full-width **6 mm gap at 90°**; no overlap, metal clip or conductive bridge. Keep the foil continuous at the 110° comb.
9. Attach one shield-return lead using an insulated, mechanically sound termination. Route through the existing sleeve bore and cover port; keep it clear of winding insulation. Exact attachment/retention is an open production detail. Check all windings isolated from foil.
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
| Service/insulation | No pinching at comb/cover/sleeve, no enamel abrasion, no conductive frame path, strain restraint releases without pulling windings |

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
| Physical construction/service | Groove fit, insulation, joints/forks, shield retention/gap, port/strain relief and connector access | TBD |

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

The expected Rev-A values are confirmed: **219.6 mm mean winding diameter, 228 mm frame OD, air core, printed frame, 6/1/3 turns and 6 mm copper-shield gap**. No unresolved antenna-design contradiction was found. Historical M2 “future W_VR/NC” descriptions, approximately 220 mm diameter and optional receiver-coupling substitutions describe earlier stages; they are not the current build. Older M6 enclosure-axis/lead-route descriptions are superseded by the current whole-body roll and routed-lead CAD. The service/battery patch does not alter the loop or lead geometry.

| Source | Authority used in this guide |
| --- | --- |
| [Native antenna schematic](../hardware/kicad/02_antenna_rf.kicad_sch), [root hierarchy](../hardware/kicad/ardf80-ng.kicad_sch), [PCB](../hardware/kicad/ardf80-ng.kicad_pcb), [released netlist](../hardware/fabrication/rev-a/reports/netlist.xml) | Actual J4/J9 pin nets, C11/CT1/R12, active V/R path and PCB labels |
| [Interfaces](../hardware/INTERFACES.md), [service patch](REVA_SERVICE_PATCH.md), [release/assembly documentation](../hardware/fabrication/rev-a/README.md) | Current connector labels, ground/shield separation and service access |
| [Current mechanical notes](../mechanical/README.md), [SCAD](../mechanical/receiver-envelope.scad), [parameters](../mechanical/m6-parameters.scad), [constraints](../mechanical/m6-envelope.json), [lead paths](../mechanical/winding-leads.scad) | Frozen frame/grooves/shield/exit, rolled-body and whip placement |
| [Mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv), [orientation review](validation/body-orientation/README.md) and [numeric audit](validation/body-orientation/review.json) | Existing material assumptions and complete/external lead-length distinctions |
| [M2](MILESTONE_2.md), [M5](MILESTONE_5.md), [M6](MILESTONE_6.md), [Design](DESIGN.md) | Resonance assumptions, relative polarity, E/H combination, frame assignments and historical limits |
| [M7A](MILESTONE_7A.md), [M7B](MILESTONE_7B.md), [M7C](MILESTONE_7C.md) | Completed RF/V/R routing, single shield returns, final assembly and hardware-verification boundary |
| [Bring-up](BRINGUP_REVA.md), [acceptance](ACCEPTANCE_REVA.md) | Actual 3.56 MHz CT1 procedure, RV4 field alignment and unmeasured prototype checks |
| [Immutable DF1FO reference](../reference/fjrx80dc.doc) | Inherited V/R operating principle and distant-transmitter alignment only |

**TO BE FINALIZED BEFORE PRODUCTION BUILD:** exact winding/lead conductor and insulation specification; wire/foil tolerances and adhesive/retention; comb-transition dressing; mating connectors/crimps/terminations and resulting final cut lengths; shield-lead attachment; E-whip conductor/material/base/contacts; durable front/rear marking; print/fastener/strain-restraint production details. Use the documented prototype assumptions without presenting them as finalized specifications.

**TO BE VERIFIED ON REV-A HARDWARE:** printed/mechanical fit, winding insulation/service slack, actual L/Q/parasitics/coupling, CT1 coverage and installed detuning, sensitivity/loading, E-antenna/operator/environment influence, RV4 range/phase/rear-null behaviour, switching effects and self-radiation. Record failures; this guide does not authorize redesign or alteration of frozen design files.
