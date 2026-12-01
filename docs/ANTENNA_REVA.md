# ARDF80-NG Rev-A antenna construction and alignment

**Selected mechanical baseline: LiYY 10 × 0.14 mm², unshielded, one physical cable pass, both intact ends entering the upper main enclosure.** The current narrow/deep frame replaces the individual-CuL carrier/lid at `71517a72a4cea4d1f3978da6430422990267a1db`. That implementation remains in Git history as a fallback. The 19.1 × 3.2 mm plate was a **rejected intermediate geometry**, not an accepted physical design. The 19.1 × 8.4 mm CuL assembly is historical, not the active production model.

Build the cable loop **and the E antenna**. The six-turn W1, one-turn W_RX and three-turn W_VR alone cannot provide front/rear discrimination. The receiver electrical design, PCB, component values and J4/J9 interfaces are unchanged. Normal first-prototype RF alignment and verification remain required; cable selection is settled and does not introduce a separate laboratory selection milestone.

Status labels:

- **CONFIRMED BY FROZEN REV-A DESIGN:** electrical connections, counts and relative polarity; not measured performance.
- **CONFIRMED BY CAD:** authorized mechanical geometry and calculations, not printed tolerances.
- **DESIGN ASSUMPTION:** prototype fit/material envelope or electrical calculation that has not been measured.
- **TO BE VERIFIED ON REV-A HARDWARE:** physical fit or RF performance.
- **TO BE FINALIZED BEFORE PRODUCTION BUILD:** supplier, material or process details not yet specified.

## Complete system

| Element | Function | Connection |
| --- | --- | --- |
| W1 | Main magnetic/resonant loop winding: six cable cores in series | J4.1/.2; C11/CT1/R12 across W1 |
| W_RX | Receiver coupling winding: one cable core | J4.3/.4; floating differential QSD/input path |
| W_VR | V/R injection winding: three cable cores in series | J4.5/.6; switched active V/R current driver |
| E antenna | Required electric-field auxiliary antenna | J9.1 E-ANT, J9.2 protected GND/counterpoise |
| Loop shield | Gapped electrostatic copper shield over insulated plastic | J4.7 only |
| Carrier + lid | Open cable cradle and bonded insulating structural closure | Printed separately, then assembled |

```text
 E antenna -> J9 -> V/R electronics / RV4 / SW2 -> W_VR (3 cores)
                                                   || magnetic injection
                                                W1 (6 cores)
                                                   || magnetic coupling
                                               W_RX (1 core) -> QSD

        All three windings occupy ONE unshielded multicore cable.
        W_VR injects the signal obtained from the E antenna.
```

![Normal narrow/deep loop assembly](validation/antenna-build-view/A-normal.png)

## Cable identity and clearance

**Selected material:** **LiYY 10 × 0.14 mm², unshielded**. Use all ten insulated cores; there is no cable braid, drain wire or integral shield. Core colours and the final supplier/article have not been recorded in the repository.

**DESIGN ASSUMPTION:** nominal outside diameter **6.1 mm**, with a **6.5 mm maximum fit envelope**. The latter is a mechanical allowance, **not a manufacturer tolerance**. The channel is 6.8 mm wide, leaving 0.7 mm diametral width allowance at nominal OD and 0.3 mm at the assumed maximum. The V cradle supports the jacket without a press fit; the lid does not crush it.

Manufacturer verification matters: LAPP's current table lists **0028210, 10 × 0.14 mm² at 5.2 mm**, whereas its **6.1 mm entry is 0028216, 16 × 0.14 mm²**. The former 0028310 is 10 × 0.25 mm² and is not the selected cable size. Do not purchase the wrong core count from a diameter alone. LAPP describes fine-wire copper and PVC insulation/jacket, and supplies detailed tolerances on request. [Manufacturer product information, updated 2026-09-04](https://products.lappgroup.com/online-catalogue/data-communication-systems/low-frequency-data-transmission-cables/din-colour-code/unitronic-liyy.html?type=1664268841).

**TO BE FINALIZED BEFORE PRODUCTION BUILD:** supplier/article, OD tolerance and actual core-colour map. **TO BE VERIFIED ON REV-A HARDWARE:** measure the supplied jacket at several positions and fit it in a printed channel coupon before bonding the full ring. A 5.2 mm cable also fits the modeled cradle, but its crown sits lower and the keeper clearance increases. Confirm retention rather than assuming 6.1 mm describes that cable. Preserve the nominal radial centreline when seating it.

The circular bend radius is 109.8 mm. The upper entry uses paired **30 mm centreline bends** with a smooth height change, not a jacket U-turn. The minimum calculated 3D inside-jacket bend radius is **26.65 mm at the assumed Ø6.5 maximum**, above a conservative 4D =26 mm fixed-installation reference. LAPP's family also specifies 10D for occasional flexing: these short bends are **fixed installation**, not a repeatedly flexed harness. Service moves the enclosure around stationary cables. Verify the purchased cable's requirements and actual bends on the first build.

## Frame, cable placement and print orientation

**CONFIRMED BY CAD:** the normal section is **10.0 mm radial × 17.0 mm assembled Z**, OD **228 mm**, ID **208 mm**. It retains the original narrow/deep hoop proportions. Carrier height is **15 mm**; the lid plate adds **2 mm**. Assembly bottom remains Z3, carrier top Z18 and lid top Z20. The height is 1 mm below the approximate 18 mm target to leave nominal clearance below the unchanged E-whip envelope: **0.70 mm** with the 0.05 mm preview foil. Actual foil, cable, warp and whip movement require a fit check.

| Feature | Current geometry |
| --- | --- |
| Major circular cable path | R109.8 / **Ø219.6 mm**; upper local inward entry described below |
| Cable channel | **6.8 mm wide**, 45° V floor **3.4 mm deep**, vertical open side walls above it |
| Cradle apex | Assembly Z4.6, 1.6 above carrier bed datum |
| Nominal Ø6.1 cable centre / crown | Assembly Z8.913 / Z11.963 |
| Inner plastic wall | **2.4 mm**, R104–106.4 |
| Outer plastic wall | **0.8 mm**, R113.2–114 |
| Nominal jacket-to-frame edge distance | Outer **1.15 mm**, inner **2.75 mm**, including air clearance |
| Base and edge facets | 1.6 minimum floor at apex; 0.8 × 0.8 lower chamfers, 45° |
| Lid | 2.0 plate, 0.8 top chamfers; edge remains 1.2 thick |
| Locating/bonding lips | 1.2 radial thickness × 2.0 depth; **0.2 radial adhesive gap** |
| Retention stations | Four 1.2 tangentially wide keeper ribs at 0°/90°/180°/270° |
| Keeper underside | Assembly Z12.65: 0.687 above nominal crown, 0.204 above a Ø6.5 jacket seated in the V |

The **0.8 outer wall is a deliberate exception** to the preferred 1.2 structural wall. At fixed OD228 and cable centreline219.6, a 6.8-wide opening leaves exactly 0.8 outside. Enlarging this wall would move the cable inward or increase OD. The inner wall, floor, lid and bonded lips provide the larger structural section. Inspect that the slicer makes a continuous two-extrusion wall; do not qualify it from nominal CAD alone.

The carrier has no channel roof. Lay the cable into the open V after printing. The separate lid closes the section after inspection; it is **not printed as a circumferential bridge**. Its smooth face becomes the foil substrate. Bond both overlapping lips for structural load transfer. Adhesive type, preparation, cure and PETG bond durability are **TO BE FINALIZED BEFORE PRODUCTION BUILD / TO BE VERIFIED ON REV-A HARDWARE**. There are no snap hooks.

![Old and new normal sections at the same scale](validation/antenna-fdm/old-new-section.png)

Print the **carrier base down** and the **lid smooth foil face down**, with lips and keepers upward. Both supplied STL orientations put the bed face at Z0. Above-bed expanding surfaces are vertical or at most 45° from vertical; no enclosed tunnel or long roof requires support. **Support requirement: NONE by design.** Slicer toolpath validation remains pending because no compatible slicer is installed. [Structural calculation and limitations](ANTENNA_REVA_STRUCTURAL.md).

Both complete exports have true XY bounds **X −114..114, Y −114..114 mm**, including mounting features and upper entry mouths. On the 280 × 280 QIDI Q2 bed this leaves **26 mm per side**, before brim/skirt. Prefer the full one-piece carrier and full one-piece lid. Quarter exports cut at 45°/135°/225°/315°; assemble in segment order 0→1→2→3, fixture the hoop round, bond the joints and qualify optional curved inner-wall lap strips. They are a historical-size/repair fallback, not necessary for this bed.

| Local print output | Native SCAD selection |
| --- | --- |
| `build/antenna-reva-print/frame.stl` | `view="frame"` or `"winding_carrier"` |
| `build/antenna-reva-print/insulating-cover.stl` | `view="antenna_cover"` |
| `build/antenna-reva-print/frame-quadrant-0..3.stl` | `view="frame_quadrant"`, `segment=0..3` |
| `build/antenna-reva-print/cover-quadrant-0..3.stl` | `view="antenna_cover_quadrant"`, `segment=0..3` |
| `build/antenna-reva-print/splice-cassette.stl` | `view="splice_cassette"`; insulating internal cartridge |
| `build/antenna-reva-print/entry-saddle.stl` | `view="entry_saddle"`; removable twin jacket saddle |
| `build/antenna-reva-print/main-enclosure.stl` | `view="enclosure"`; rear face at Z0 |
| `build/antenna-reva-print/main-service-cover.stl` | `view="lid"`; outer face at Z0 |
| `build/antenna-reva-print/splice.stl` | `view="splice"`; curved 1.2-thick × 6-high × 11° inner-wall lap |

These generated local STLs are outside the electrical fabrication package. Native SCAD remains the editable source. STEP export tooling is unavailable here; no new antenna STEP is supplied. Existing PCB STEP/fabrication outputs remain unchanged.

## Winding placement and core map

There are **no ten individual grooves in the active model**. One jacket occupies one cradle. The former G1–G10 order becomes the logical core assignment below; physical core positions and colours inside the cable are not specified or shown as invented geometry.

Mark cable ends **A** and **B** before stripping. In the illustrated convention, traverse the installed cable **A → B clockwise when viewed from +Z**. Both W1 and W_VR start/dot ends follow that same circulation. Absolute clockwise versus counterclockwise is less important than their matching relative polarity. W_RX has no required polarity in this Rev-A implementation.

| Logical core / historical groove | Winding | Electrical turn | Start/end relationship |
| --- | --- | ---: | --- |
| 1 / G1 | W1 | 1 | A 1 dot → B1; B1 links to A 2 |
| 2 / G2 | W1 | 2 | A 2 → B2; B2 links to A 3 |
| 3 / G3 | W1 | 3 | A 3 → B3; B3 links to A 4 |
| 4 / G4 | W1 | 4 | A 4 → B4; B4 links to A 5 |
| 5 / G5 | W1 | 5 | A 5 → B5; B5 links to A 6 |
| 6 / G6 | W1 | 6 | A 6 → B6 finish |
| 7 / G7 | W_RX | 1 | A 7/B7, no required dot |
| 8 / G8 | W_VR | 1 | A 8 dot → B8; B8 links to A 9 |
| 9 / G9 | W_VR | 2 | A 9 → B9; B9 links to A 10 |
| 10 / G10 | W_VR | 3 | A 10 → B10 finish |

**Seven series links total:** five for W1 and two for W_VR. Join the finish at B to the next core's start at A. Joining two starts or two finishes reverses a turn's magnetic circulation and defeats the intended turn sum.

```text
W1:   J4.1• -> A1 --CW--> B1 -> A2 --CW--> B2 -> A3 --CW--> B3
               -> A4 --CW--> B4 -> A5 --CW--> B5 -> A6 --CW--> B6 -> J4.2
W_RX: J4.3  -> A7 --one pass--> B7 -> J4.4
W_VR: J4.5• -> A8 --CW--> B8 -> A9 --CW--> B9 -> A10 --CW--> B10 -> J4.6

Links: B1-A2, B2-A3, B3-A4, B4-A5, B5-A6; B8-A9, B9-A10.
```

Use a recorded colour-to-logical-core table at **both** cable ends. No final colour assignment is chosen here. Identify every core with a meter before making links. Keep the three winding groups isolated. A dedicated insulated splice PCB occupies the reserved space **inside the main enclosure**; its circuit, materials and fastening are **TO BE FINALIZED BEFORE PRODUCTION BUILD**, without modifying the receiver PCB. Do not hide seven undocumented flying joints in adhesive.

![Transparent cable placement](validation/antenna-build-view/B-all-windings.png)

[C W1](validation/antenna-build-view/C-w1.png), [D W_RX](validation/antenna-build-view/D-wrx.png), [E W_VR](validation/antenna-build-view/E-wvr.png) show the **same physical jacket** with the relevant logical group identified. They do not depict six or three separate external wire paths.

### W1 — main magnetic/resonant loop winding

Six series cores form six electrical turns around approximately the same loop area. A 1 is W1• to J4.1; B6 is the finish to J4.2. W1 connects across the existing **C11=56 pF, CT1=5.5–65 pF and R12=18 kΩ**. Its normal magnetic response is approximately a bidirectional figure eight.

**DESIGN ASSUMPTION:** M2 used W1 L≈20–25 µH, nominal 22.5 µH, unloaded Q=150 and nominal stray C≈5 pF. These are historical receiver calculations, **not measurements of this multicore loop**. Cable core lay, PVC/inter-core capacitance, series links, shield and lead placement can alter actual L, Q, self-resonance and tuning. The major circular path remains Ø219.6; the local upper closure is quantified below; individual conductor radii vary inside the jacket and are not assigned exact diameters. Verify performance during normal first-hardware bring-up; no CT1/QSD values are changed here.

### W_RX — receiver coupling winding

Core7 forms one turn, A 7 to J4.3 and B7 to J4.4. It magnetically couples the tuned W1 signal into the floating RF attenuation/QSD input. Neither end is a ground or shield connection. Reversing both receiver-input polarities does not supply a V/R polarity control. **W_RX is not the V/R winding.** M2's ideal 6:1 transformer reference is an assumption; actual mutual coupling/loading are hardware checks.

### W_VR — V/R injection winding

Cores8–10 form three same-direction series turns. A 8 is W_VR• to J4.5; B10 finishes at J4.6. This winding magnetically injects current from the active E-antenna path into W1. M5's L_VR≈5.625 µH, k≈0.7–0.8 and M≈9 µH reference are **DESIGN ASSUMPTIONS**, not cable measurements.

**W_VR by itself does not create front/rear discrimination.** Direction discrimination requires the **magnetic-loop signal plus the electric-field antenna signal**. The injection winding supplies the magnetic coupling between those paths.

## J4 connection table

**CONFIRMED BY FROZEN REV-A DESIGN:** current native schematic, released XML netlist and PCB service labels agree:

| J4 pin | PCB label | Cable/group connection | Electrical net |
| ---: | --- | --- | --- |
| 1 | W1• | A 1, main winding start/dot | LOOP_W1_P |
| 2 | W1 | B6, main winding finish | BATT_PROT_N, protected ground |
| 3 | WRX1 | A 7, receiver coupling end1 | RF_P |
| 4 | WRX2 | B7, receiver coupling end2 | RF_N |
| 5 | WVR• | A 8, injection start/dot | VR_WIND_HI |
| 6 | WVR | B10, injection finish | VR_WIND_LO |
| 7 | SHLD | One insulated loop-shield return | BATT_PROT_N |
| 8 | NC | Unused; no wire | Unconnected |

```text
Electrical pin pairs — establish pad1 from the actual PCB/header orientation:
  1 W1•   2 W1
  3 WRX1  4 WRX2
  5 WVR•  6 WVR
  7 SHLD  8 NC
This is a pin assignment, not a mating-plug viewing convention.
```

J4.2 and J4.7 share a PCB net, but the **only defined physical shield bond is J4.7**. Do not add a shield-to-W1 splice or second physical ground attachment. Keep RX floating. Insulate solder joints and use the actual header's pin1 indicator when making the harness.

## Direct upper-enclosure entry and internal splices

**CONFIRMED BY CAD:** the previous **110° external service/splice box and Ø5.6 individual-lead cover port have been removed**. The side box had no independently documented function. Both **intact PVC jackets** now enter together at the existing upper ring/enclosure interface, below the E-antenna mounting/feed region. No cable-core joints or stripped jacket ends are outside the enclosure. The main body roll, control positions, fork arms and their mating axes remain unchanged.

The major circular path stays at **R109.8, Ø219.6**, traversed clockwise A→B viewed from +Z. Near its upper end, departures at **66.750° /116.415°** become two tangent R30 inward bends with a smooth rise from Z8.913 to Z10.7. Open 7.2 mm carrier mouths are cut upward from Z5.4; the lid lips clear them. Lay the cable in from above and close the separately printed lid afterward. No threading through a tunnel is required.

At the enclosure upper face **Y84**, the nominal cable centres are **X+3.466 /−8.243, Z10.7**. The upper-wall opening extends to the component-side service lid: **world Z7..15.3, X−17.5..11, Y80.5 onward**. This open edge allows lateral removal once the front lid is off. The lid closes the component side of the entry; it does not form a printed cable tunnel. Smooth/deburr the contact edges and verify jacket clearance without forcing the cables.

**Both jacket stripping stations are inside**, at **A: X+1.5 / B: X−5.5, Y70, Z10.7**; about **14.24 /14.40 mm of the A/B intact jackets** lies beyond the Y84 face. Preserve A on the right branch, B on the left. Install the **removable twin V saddle**, whose curved profiles follow the actual bend normals. A common **nonconductive strap** through two **1.2 ×2.7 mm vertical slots** holds both jackets; permitted strap width≤2.5 mm/thickness≤1 mm. Grip only intact jacket. The exact strap and PVC compression/pull qualification are **TO BE FINALIZED BEFORE PRODUCTION BUILD / TO BE VERIFIED ON REV-A HARDWARE**. The saddle hardware is selected below. Independently pull-test **each** end; a loose retainer is not strain relief.

The insulating cartridge reserves a **14 Z ×11 Y ×1.6 X mm dedicated splice PCB**, at **X−12.4..−10.8, Y61.7..72.7, Z−1.5..12.5**. Allow≤1.2 mm wire/solder projection toward +X. The board outline is a packaging reservation, not a fabricated PCB layout. Its solder side faces +X and is fully accessible after the main body is withdrawn; the cartridge remains with the loop. Core colours, pad layout, seven links, solder insulation and strip lengths remain TBD. Two full-jacket-size Ø6.5 envelopes fit for the stripped-end stubs at Y65.5..70. A **14.5 ×7.2 ×6.9 mm shared fan-out plenum**, X−9.5..5, Y65.5..72.7, Z7.4..14.3, stays above J4's withdrawal space and below the partition. Keep the fan-out dressed within that space rather than over J9.

The cartridge has a **1.6 mm backplate**, sitting against the service cover, and a **1.2 mm printed insulating partition** that covers the splice area at Z14.5..15.7, Y60.5..76.7, ending at X+7.5 before the receiver PCB. The saddle has a 0.6 mm locating overlap with 0.2 mm clearance; the recessed backplate remains 0.8 mm thick locally. J9's existing component envelope starts at **Z16.7**, leaving **1.0 mm nominal separation**. The E-whip feed/base service space remains above this partition and separate from the core fan-out. The partition is a physical separator, not an assertion of RF shielding. Keep the required E antenna/J9 wiring short and accessible.

All antenna mechanical joints use **ordinary A2 stainless M3 screws and M3 DIN934 full hex nuts**, nominal nut thickness **2.4 mm**, AF5.5, pitch0.5. The two cassette/cover bolts use **M3×6**, and the saddle bolt **M3×8 DIN7991 socket countersunk screws**, headØ6.0 ×1.7, 2.0 mm hex drive. [Standard screw dimensions](https://www.woodstockindustrial.com/specs/din-7991) and [full-nut dimensions](https://www.woodstockindustrial.com/specs/din-934) define the fit; no insulating or special thin hardware is required. The cover axes move locally to **(Y78.5,Z−0.5)** and **(Y63,Z19.4)**, along X, with Ø3.4 bores and Ø6.4 countersink mouths in the existing cover thickness. Small backplate lands with0.6 mm-deep nut seats support the full nuts, leaving1.0 mm backplate and full M3×6 thread engagement; they clear the unchanged PCB reserve, native cover posts and partition. The saddle axis is **Y76.2/Z5.8**; its reversed head is flush at **X−9.6** in a45° teardrop countersink. Thickening only the local arm leaves **1.1 mm bearing web** behind the head. Its nut bears at X−14 in the existing AF5.8 through-cover hex recess; the ordinary2.4 mm nut is recessed, and the saddle is also checked with a3.0 mm fit envelope. The saddle head-to-J4 clearance is **1.1 mm**; the retained local front relief gives **1.0 mm minimum complete saddle/hardware clearance** to the conservative J4 service envelope. The open teardrop tool channel extends past the right strap slot, retaining its1.0 mm front-web thickness and at least1.8 mm height above the channel. Both jacket paths, strap-slot positions, E partition and all PCB/J4 positions remain unchanged.

The shield return follows the **left upper-entry route**, through its small inner-edge lid notch at approximately **105.97°**, to **J4.7 only**. Protect the foil bond/notch with qualified dielectric backing; the shield gap stays at **90°**. If the dedicated splice PCB carries a shield pass-through, keep it electrically separate from all winding terminals until J4.7; do not add a local shield-to-W1 bond.

![Direct upper jacket entry](validation/antenna-build-view/G-lead-exit.png)

![Internal splice reserve and E-input partition](validation/antenna-build-view/L-internal-splice.png)

### Assembly and service access

For complete cover/body removal, **support the body and remove all four fork parts first**. Release the two front-accessible stainless M3 cartridge screws, keeping the cable/saddle/cartridge stationary with the loop; withdraw the front service lid along −X. Unplug J4 and any harness crossing the body/ring interface, then slide the main enclosure/PCB assembly **+X30 mm** out through the open upper entry. The E whip/J9 can remain with the body if both move together; disconnect J9 before separate PCB removal. Reverse this sequence to assemble. Full removal does not require flexing the short R30 jacket bends or disturbing the ring foil. Ordinary battery-hatch service leaves the forks/cartridge in place.

To service the saddle screw, remove the four forks and cover, withdraw the body as above, then park the disconnected short J4 output harness aside. Use an ordinary **2.0 mm AF L-key**, short leg≤18 and long leg≤60, initially pointing the long leg toward−Y and turning it60° toward−Z; re-index as needed. The conservativeØ2.4 tool sweep has **at least0.4 mm nominal clearance**, including the strap reserve. Hold the nut with an ordinary **5.5 mm AF open spanner**, conservatively enclosed by a14 mm diameter/4 mm thick head and60 mm handle; its clearance is at least0.4 mm. Tighten before returning the body and cover. The nut remains with the cassette as the cover slides over its through hex window.

The native collision/service audit checks the max Ø6.5 jackets, original receiver component/PCB envelopes, main enclosure/lid, four forks, cartridge/saddle/PCB reserve, E-feed/J9 service, J4 withdrawal, CT1 access, battery and external connector service. Body/cover removal is checked at 1 mm steps, with the prescribed parts detached. **J4's 7 mm withdrawal reserve is a design assumption**; verify the selected mating connector's actual engagement and hand/tool access. See [assembly evidence and first-build checks](validation/antenna-enclosure-entry/README.md).

Four attachment axes remain **R104.5 at65°/115°/245°/295°**, Ø3.6 holes, with unchanged **Z3 fork mating faces**. Integrated bosses rise to Z5.4 and join the inner wall by45° gussets. Use **four A2 M3×12 DIN7991 screws** with the same standard full nuts: theirØ6.0 heads fit the existingØ6.4 countersink/access cuts and sit flush at Z5.4. Install/capture heads before cable/lid; service nuts from underneath with an ordinary5.5 AF nutdriver/socket (outside envelope≤9 mm). LocalØ9.4 underside fork spotfaces clear the full nuts and axial tool; mating axes and Z3 faces stay fixed. The four fork-to-body joints use **A2 M3×10 DIN912 socket cap screws**, headØ5.5 ×3.0, 2.5 mm hex drive, and standard M3 full nuts through the existingØ3.6 holes. Four local inner-wall nut pockets capture the full nuts1.0 mm deep, leaving1.5 mm wall behind them. Fit nuts before the PCB; retain them with a small removable adhesive dab at an outer edge, leaving threads and bearing faces clear; the external2.5 mm screw drive releases the forks without counterholding inside the completed enclosure. The pockets have45° roofs in the native print axes. [Cap-screw dimensions](https://www.woodstockindustrial.com/specs/din-912) are included in the native hardware envelopes. All eleven metal screw/nut assemblies clear the cable, components and6 mm shield-gap band. Keep the intentional shield gap open across every foil face; no screw, nut or washer may bridge it. The sole shield return remains J4.7. The fork arms and enclosure mating surfaces stay fixed; changes are confined to nut/tool seats and holes.

### CAD path lengths and local loop-area change

**CAD-derived estimate, not measured cut length:** the jacket path between the **inside stripping stations** is **719.83 mm**, including the Ø219.6 major arc, two inward R30 bends and interior jacket tails. A full Ø219.6 circle is 689.89 mm. Add the still-unfrozen stripped-core termination length and service allowance separately; **final cut/strip lengths are TBD**. Do not cut exactly 719.83 mm.

The circular part spans **310.336°**; its nominal diameter remains Ø219.6. The local upper closure is now inside the enclosure. With a straight internal A/B closure, the **projected loop-area proxy is 36,863 mm²**, **2.67% below** a full Ø219.6 circle, corresponding to an area-equivalent diameter **216.65 mm**. This is a **DESIGN ASSUMPTION proxy**, not a new circular winding diameter or measured inductance. Actual individual core closures on the splice PCB differ. Verify W1 L/Q, CT1 range and mutual coupling during normal first Rev-A bring-up; no receiver circuit values are changed.

[Build data](ANTENNA_REVA_BUILD_DATA.csv) and [geometry data](validation/antenna-fdm/geometry.json) record the one jacket path and seven **internal** output-route estimates. Preview Ø0.6 and the historical 3 mm output service allowance are assumptions, not a purchased wire or finished cut list. Core lay and final splice layout prevent exact copper lengths from being assigned.

| Grouped output | CAD route, mm | Separate output allowance, mm | Final cut length |
| --- | ---: | ---: | --- |
| W1• / J4.1 | 9.60 | 3, historical assumption | TBD |
| W1 / J4.2 | 9.47 | 3, historical assumption | TBD |
| WRX1 / J4.3 | 9.62 | 3, historical assumption | TBD |
| WRX2 / J4.4 | 9.49 | 3, historical assumption | TBD |
| WVR• / J4.5 | 9.65 | 3, historical assumption | TBD |
| WVR / J4.6 | 9.51 | 3, historical assumption | TBD |
| SHLD / J4.7 | 9.67 | 3, historical assumption | TBD |

The separate foil-to-internal-shield-terminal route is **60.04 mm CAD estimate**; J4.7 adds its short internal output above. Both remain one physical shield return. Final shield-wire and E-feed cut lengths remain TBD. The RF winding outputs are now short internal pairs rather than external detours.

## Electrostatic loop shield

The loop shield reduces unwanted electric-field pickup by the magnetic loop. Apply external copper foil **after** bonding and re-testing the insulated lid. Its accessible substrate runs over the lid top, outer wall and underside; the inner face remains open. Flat/faceted surfaces avoid a narrow recessed foil channel. The normal developed top/outside/underside path is approximately **34.46 mm**; that is a geometric coverage estimate, not a selected foil width or cut pattern. Curved annular top/bottom faces may need shaped foil pieces. Electrically join overlapping pieces away from the intentional gap into one shield while insulating them from cores and hardware.

**Copper foil exact width/thickness not yet frozen.** Foil adhesive, shaped-piece pattern, extra dielectric backing and J4.7 lead attachment are **TO BE FINALIZED BEFORE PRODUCTION BUILD**. The CAD's 0.05 mm foil is a preview assumption only.

**NEVER BRIDGE THE SHIELD GAP.** Maintain a **6 mm gap at 90° through every foil face**, including top, outside and underside. No overlap, solder, foil-backed tape, lead, fastener or other conductive piece may cross it. The shield must never become a closed shorted turn; a closed/overlapped shield can make reception ineffective. The paired upper jacket entry and left shield return are distinct from the 90° shield gap.

```text
                    90°: 6 mm open gap
                         |<---->|
                  .======      ======.
               .==                    ==.
              ||     insulated cable    ||
              ||      inside plastic    ||
               '==                    =='
                  '=================='
              one return via left upper entry -> J4.7 ONLY
                     DO NOT BRIDGE SHIELD GAP
```

![Shield and visible gap](validation/antenna-build-view/H-shield.png)

Distinguish the **loop shield**, deliberately gapped and connected only through J4.7, from the **enclosure shield**, which may be continuous and has its separate removable connection through TP4. Do not bond them together through foil, forks, mounting hardware or raw cell negative. Their common protected-ground net does not authorize a second physical loop-shield bond.

## Required E antenna and V/R principle

**DESIGN ASSUMPTION:** M5 uses a **20–22 cm short whip**. Current unchanged mechanical CAD represents a **210 mm** flexible E-whip extending along the upper +Y direction, after the body roll, with a conservative clearance envelope. Its material, base/contact construction and actual electrical length are **TO BE FINALIZED BEFORE PRODUCTION BUILD**; no whip material is selected by this guide.

J9 is the physical two-pin interface: **J9.1 E-ANT**, **J9.2 protected GND/counterpoise**, not raw battery negative. The input is high impedance: short direct feed to the low-capacitance clamp/JFET path, not long coax. Keep the feed short and clear of the clock/VFO; the unchanged mechanical BOM's ≤20 mm feed assumption is a routing target, not a measured cut length. Operator/body and ground form part of the practical E-field environment. The active follower/cascode/current stage, powered when SW2 V/R is held, drives W_VR; RV4 sets injected amplitude.

W1 alone has approximately `magnetic response ~ cos(theta)`: opposite directions give opposite magnetic phase/sign and two magnetic nulls. For the intended direction test, the E contribution is approximately omnidirectional. With suitable relative amplitude and phase:

```text
Loop alone:    front +H     rear -H      approximately figure eight
E contribution:     +E everywhere       approximate auxiliary reference
Combined:
  front: +H + E -> reinforcement
  rear:  -H + E -> cancellation / minimum

Figure eight + E contribution -> cardioid-like one-sided response
```

This is qualitative, not an ideal measured cardioid. Phase, ground, environment, antenna geometry, operator and alignment limit cancellation. **Actual rear-null depth: TO BE VERIFIED ON REV-A HARDWARE.** W_VR carries the E-derived current; its own three turns are not an electric-field antenna.

## Practical build sequence

1. Measure/identify the supplied unshielded10 ×0.14 cable. Check OD≤6.5 assumed envelope, printed channel/lip fit, supplier bend requirements and colour map.
2. Print the carrier base down, ring lid foil face down, cartridge backplate down and twin saddle base down; PETG/0.4, **supports disabled**. Inspect open cradle/mouths, strap slots, mating lips and clean contact edges. Use the regenerated main enclosure and service cover for the new entry.
3. Dry-fit the complete assembly, lid, forks and E whip. Check the 0.2 lip gap, jacket clearances, PCB reserve, partition and service sequence before bonding.
4. Install/capture the four A2 stainless M3×12 DIN7991 attachment heads flush below Z5.4 before winding. Verify their underside nuts and removable fork fasteners can be serviced later.
5. Mark A/B, install the single clockwise major circular pass and paired upper bends. Both intact jackets enter the main enclosure and reach Y70. Use a bend template; preserve at least the supplier's fixed-installation bend radius, without tight bends or PVC crushing.
6. Fit the twin V saddle/insulating cartridge. Install the reversed A2 M3×8 DIN7991 saddle screw and standard2.4 mm A2 M3 DIN934 full nut against the backplate; attach the cartridge to the cover with two M3×6 screws/full nuts in the0.6 mm local nut seats. Thread the nonconductive strap through the two open slots and restrain **both** jackets. Pull-test each independently while supporting the receiver.
7. Strip jackets **inside the enclosure only**, identify all20 core endpoints, and record their colour map. Fan them onto the reserved small dedicated splice PCB/junction arrangement below the partition; keep the E feed separate and accessible.
8. Make the seven B→A series links. Route A1/B6, A7/B7, A8/B10 to the short internal J4 harness, marking W1•/W_VR•. Keep the separate shield return assigned only to J4.7 and J4.8 empty. Leave accessible insulated joints and service slack.
9. Perform disconnected multimeter checks. Check cable seating, all fasteners, fan-out clearance, J4 disengagement, E-feed service and body removal. Record any available pre-cover L/resonance observation.
10. Dry-fit the ring lid; confirm no jacket/core is pinched, upper mouths remain usable and shield-notch backing is suitable. Remove the lid for corrections.
11. Bond both ring-lid overlaps with the qualified insulating PETG adhesive/process. Keep adhesive out of cable, bolt and entry areas; hold seated during cure. The internal splice board/cartridge must remain serviceable.
12. Repeat continuity/isolation checks, then install foil with the **6 mm gap at90°** through all faces. Protect its single return bond/notch, connect only J4.7, and re-test winding-to-shield isolation.
13. Attach cartridge/service cover and forks; connect labeled J4, required E antenna/J9 and V/R J10 harness. Keep jacket strain restraint separate from stripped cores and E feed.
14. Complete receiver pre-power checks and normal CT1/RV4 alignment in the installed/held configuration. Record antenna measurements, PVC strain grip, bond/foil durability and local flex at the two carrier mouths.

## Disconnected multimeter / visual checks before power

Disconnect J4/J9 from the PCB for winding isolation checks: PCB components intentionally connect some pins and otherwise obscure these tests.

| Check | Required observation |
| --- | --- |
| Each core before splicing | Continuity A↔B for the same core; no cross-core short |
| W1 | Continuity A 1↔B6 through six series cores and five links |
| W_RX | Continuity A 7↔B7, one core |
| W_VR | Continuity A 8↔B10 through three cores and two links |
| W1↔W_RX, W1↔W_VR, W_RX↔W_VR | Open/isolated with detached harness |
| Every winding↔loop shield | Open/isolated before and after bonding/foil |
| Shield lead | Continuity to J4.7 only; one physical bond |
| Shield gap | **Visually trace all foil faces:6 mm clear, no conductive bridge or hidden overlap** |
| Extra shield return | None through forks, hardware, enclosure foil/TP4 or a W1 splice |
| J4.8 | No wire; remains NC |
| E antenna↔J9.2 | No unintended short in the detached antenna/feed assembly |
| Series link direction/dots | Inspect documented B→A map; a DMM alone cannot establish magnetic polarity |

The two edges of a correctly gapped C-shaped foil remain electrically connected **around the long way**. A continuity reading between gap edges alone does **not** prove the shield is closed or validate the gap. Inspect the physical interruption and all overlaps. Do not invent a universal low-ohm threshold; compare continuity with probe/contact resistance and identify opens/intermittent joints.

## CT1 loop alignment

Authority: [M2](MILESTONE_2.md), [M5](MILESTONE_5.md), [Rev-A bring-up](BRINGUP_REVA.md). CT1 is an **internal construction alignment**, not an operator tuning control.

1. Complete normal receiver bring-up; install all three windings, E antenna, lid and shield. Use the intended enclosure/battery/holding configuration, USB disconnected. Release V/R; start at the documented weak-signal receive setting (RV3 fullyCW).
2. Tune near **3.56 MHz** using the normal tuning control. AdjustCT1 gently for maximum received noise or a weak, unclipped signal. A generator with a loosely coupled external loop is preferable when available; avoid loading the tank with an ordinary scope probe.
3. Check reception/tuning over the required **3.500–3.620 MHz** band and recheck with enclosure/battery installed. Record resonance, finalCT1 setting and any installation shift.
4. IfCT1 peaks at an end stop or cannot peak, actual loop L/C differs from the assumptions. Inspect wrong series links/turn count, shield closure, shorts, lead/cable capacitance and placement before considering any receiver change. This task does not change electrical values.

CT1 has limited travel; do not force an end stop or use it as a frequently exercised control. L/Q and effectiveCT1 capacitance are measurements when equipment permits, not values inferred from this CAD.

## RV4 V/R alignment and reversed direction

Use the real M5 field procedure, not a network analyzer requirement:

1. Finish CT1/normal magnetic alignment and check the bidirectional pattern. Use a charged cell, USB disconnected, normal grip/orientation/height and an unclipped receive level. Start RV4 at maximum resistance, minimum injection.
2. Use a stable sufficiently distant transmitter in an open area. The inherited ≥100 m recommendation is a useful starting point, not a guarantee of a suitable field. Tune a comfortable approximately 1 kHz beat.
3. Establish the bearing and point the intended **rear** toward the transmitter. Press/hold V/R and adjustRV4 toward the deepest rear audio minimum.
4. Turn180° and check reinforcement on the intended front. If front/rear are reversed, power off and **swap only J4.5/J4.6**, then repeat alignment. Keep the documented A/B identity and record the installed reversal; do not swapW1 ground, W_RX, QSD ordering or shield.
5. Repeat in normal handling conditions and check released reception, pressed/released detuning and null behaviour across the band. Mark the actual front/rear direction after alignment.

## Rev-A antenna measurements to record

All entries are **TO BE VERIFIED ON REV-A HARDWARE**. These are normal first-prototype records, not a cable-selection gate. No measured inductance, Q, V/R ratio or sensitivity is claimed.

| Measurement / observation | Record |
| --- | --- |
| Supplied cable article/lot, OD range, core-colour map | TBD |
| Printed channel/lip fit, jacket seating, keeper gap | TBD |
| W1 measured inductance; test frequency/method | TBD |
| W1 measured Q if equipment available | TBD |
| CT1 final position / effective capacitance if available | TBD |
| Loop resonance frequency and usable alignment range | TBD |
| Installed-enclosure resonance shift | TBD |
| Installed-battery resonance shift | TBD |
| W1↔W_RX, W1↔W_VR and W_RX↔W_VR coupling/loading | TBD |
| Cable/link parasitics or self-resonance if equipment available | TBD |
| Received sensitivity comparison and repeatable test setup | TBD |
| RV4 final setting and installed W_VR reversal, if any | TBD |
| Achieved rear minimum / front reinforcement, field/location | TBD |
| Operator hand/body and holding-height effects | TBD |
| E-antenna influence, feed placement and nearby objects | TBD |
| Released/pressed resonance shift and switching sounds | TBD |
| Clock/self-radiation observations with USB disconnected | TBD |
| Carrier/lid flatness, bond slip/peel, flex/recovery under recorded handling load | TBD |
| E-whip/foil/fastener clearance after assembly and flex | TBD |

## Troubleshooting

| Symptom | Checks |
| --- | --- |
| No or weak receive | Closed/overlapped shield; wrongW1 links or J4.1/.2; CT1 resonance; open/core-to-shield short; incorrect6/1/3 groups; W_RX/QSD/input bring-up |
| No V/R effect | Required E antenna/J9 missing; SW2/J10 harness; openW_VR or series link; active-stage bring-up; RV4 far from balance |
| V/R works backwards | Swap onlyJ4.5/.6; repeatRV4 field alignment |
| Shallow rear minimum | RV4 setting; phase/environment/operator effects; wrongW_VR circulation/links; E geometry/feed; nearby conductive objects; clipping |
| CT1 at end stop | Inspect loop/cable/links/shield and actualL/C before altering any design value |
| Cable/lid does not seat | Measured jacketOD, print shrink/warp, burrs, protruding heads, keeper or bond squeeze-out; do not crush the jacket |
| Flexible assembly despite lid | Bond coverage/load transfer, local upper entry mouths, fastener compliance and PETG creep; calculatedI is not a whole-ring strength qualification |

## Current sources, views and regeneration

[Native model](../mechanical/receiver-envelope.scad), [FDM constraints](../mechanical/antenna-fdm.json), [generated profiles](../mechanical/antenna-fdm-parameters.scad), [generated lead routes](../mechanical/winding-leads.scad), [mechanical handoff](../mechanical/README.md), [CAD audit](validation/antenna-fdm/validation.json), [structural review](ANTENNA_REVA_STRUCTURAL.md), [build views](validation/antenna-build-view/README.md) and [actual STL sections](validation/antenna-fdm/README.md) define this mechanical baseline.

Electrical authority remains the [native schematic](../hardware/kicad/02_antenna_rf.kicad_sch), [PCB](../hardware/kicad/ardf80-ng.kicad_pcb), [released netlist](../hardware/fabrication/rev-a/reports/netlist.xml), [interfaces](../hardware/INTERFACES.md), [M2](MILESTONE_2.md), [M5](MILESTONE_5.md), [Design](DESIGN.md), [M7A](MILESTONE_7A.md), [M7B](MILESTONE_7B.md), [M7C](MILESTONE_7C.md), [bring-up](BRINGUP_REVA.md) and [acceptance](ACCEPTANCE_REVA.md). Historical [M6](MILESTONE_6.md), its mechanical BOM, 110°/individual-lead port statements and prior audits do not supply current frame/entry dimensions. The [multicore evaluation](ANTENNA_REVA_MULTICORE_EVALUATION.md) records the earlier10 × 0.25 candidate, not the selected procurement cable. [DF1FO reference and acquisition notes](../reference/README.md) explains the inherited V/R principle only.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/verify-antenna-entry.py --jobs 2
python3 scripts/review-antenna-structure.py --verify-exports
python3 scripts/draw-antenna-fdm.py
python3 scripts/render-antenna-build-view.py --jobs 2
```

Use F5 `view="antenna_build"` for preview: `show_windings`, `show_w1`, `show_wrx`, `show_wvr`, `show_shield`, `show_winding_labels`, `show_winding_direction`, `show_section_view`, `show_build_frame`, `show_build_cover`, `show_build_leads`, `build_cutaway` and `build_detail="exit"`, `"internal"` or `"service"`. Preview colours identify winding groups, not purchased core colours. Physical print modes ignore overlays and build-guide STL export is refused. Do not regenerate routes with the historical body-orientation updater.

**Remaining production details:** supplier/tolerance and core colours, splice termination, actual cut lengths, restraint/sleeving, PETG print/bond process, foil/adhesive/backing/lead attachment, E-whip material/base and durable orientation marks. **Remaining prototype checks:** slicer paths, physical fit/warp/retention/bond/flex, RF resonance/Q/coupling/sensitivity and V/R alignment. Electrical/PCB/fabrication files and `reference/` remain unchanged.
