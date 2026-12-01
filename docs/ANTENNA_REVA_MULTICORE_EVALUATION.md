# Rev-A multicore antenna feasibility comparison

**Historical 10 × 0.25 mm² candidate study, superseded by the selected LiYY 10 × 0.14 mm² architecture.** The current [construction guide](ANTENNA_REVA.md), [narrow/deep structural review](ANTENNA_REVA_STRUCTURAL.md) and native model now implement that selection. The decision and dimensions below describe the earlier candidate at the time of evaluation; they are not a current cable-selection gate or current production geometry. Normal first-Rev-A RF alignment/verification remains required.

The 110° splice pocket and external output-lead arrangement below are also superseded. Both intact cable ends now enter the main enclosure at the upper interface; stripping and all seven series links are internal. See the [assembly and service review](validation/antenna-enclosure-entry/README.md).

**Historical decision for the 10 × 0.25 candidate: HARDWARE TEST REQUIRED BEFORE SELECTION.** One pass of LAPP UNITRONIC LiYY 0028310 can form the required 6/1/3 windings. It offers a substantially narrower carrier and simpler winding installation. Published cable capacitance, unspecified RF dielectric loss, and changed coupling prevent accepting it without a small bench experiment. No known published property proves it unusable at 3.5–3.6 MHz, but tuning failure is a credible risk.

This is a documentation-only evaluation against **71517a72a4cea4d1f3978da6430422990267a1db**. That implemented 19.1 mm-wide individual-CuL carrier/lid remains intact as the fallback. Its normal assembled height is **8.4 mm**, not 3.2 mm. The earlier **19.1 × 3.2 mm plate was rejected intermediate structural geometry**, not an accepted physical design. No candidate production CAD, STL, receiver PCB, electrical component substitution or fabrication change is made here.

Evidence labels:

- **CONFIRMED BY FROZEN REV-A DESIGN:** existing counts, polarity, J4 connections and receiver component values.
- **MANUFACTURER NOMINAL DATA:** published cable properties, with the qualifications below.
- **DESIGN ASSUMPTION / CALCULATION:** proposed dimensions and arithmetic, not measured hardware.
- **TO BE VERIFIED ON REV-A HARDWARE:** RF performance, fit, mass and structural behaviour.
- **TO BE FINALIZED BEFORE PRODUCTION BUILD:** candidate details that have not been selected or modeled.

## 1. Sources and cable identity

Repository authority is the [construction guide](ANTENNA_REVA.md), [build data](ANTENNA_REVA_BUILD_DATA.csv), [structural review](ANTENNA_REVA_STRUCTURAL.md), [normal-section properties](validation/antenna-structural/section-properties.json), [actual mesh volumes](validation/antenna-structural/mesh-section-audit.json), [mechanical parameters](../mechanical/antenna-fdm.json), [M2 input assumptions](MILESTONE_2.md), [M5 V/R assumptions](MILESTONE_5.md), and the current native schematic. M2 is a historical snapshot: its reserved J4.5/.6 are populated by the current M5 design.

**MANUFACTURER NOMINAL DATA:** LAPP's product information, updated 2026-09-04, lists the following. Its values are nominal unless otherwise stated; detailed tolerances are available on request. [LAPP UNITRONIC LiYY product information](https://products.lappgroup.com/online-catalogue/data-communication-systems/low-frequency-data-transmission-cables/din-colour-code/unitronic-liyy.html?type=1664268841).

| Property | Published value |
| --- | --- |
| Article | **0028310**, 10 × 0.25 mm² |
| Outside diameter | **6.8 mm** |
| Cable weight | **58 kg/km = 58 g/m** |
| Copper index | 24 kg/km; a commercial copper-index value, not a measured copper mass |
| Construction | Bare fine-wire copper strands, PVC core insulation and PVC jacket; unshielded |
| Family mutual capacitance | Approximately **120 nF/km = 120 pF/m** |
| Family inductivity | Approximately **0.65 mH/km** |
| Minimum bend radius | Fixed: **4D = 27.2 mm**; occasional flexing: **10D = 68 mm** |

The loop radius near 110 mm exceeds both nominal bend-radius requirements. Those requirements still matter at the service region: avoid a tight cable U-turn. Exact strand count, core positions/lay length, OD tolerance, pair-by-pair capacitance, capacitance test configuration/frequency, and RF dielectric loss are not established by this product information. Its low-frequency designation does not qualify RF operation or prove failure.

[LAPP technical table T11](https://products.lappgroup.com/fileadmin/catalog/en_T_pdf/T11_Conductor_resistances_and_strand_structure_metric_int.pdf) gives **79 Ω/km maximum at 20 °C** for 0.25 mm² bare stranded conductors under its small-conductor standards, and a fine-wire strand-diameter limit of 0.15 mm. This is the published standards-based DC benchmark; confirm it for the supplied article/lot. It does not specify that article's exact strand arrangement or RF resistance.

## 2. One physical pass, ten electrical turns

Mark the two ends of the same cable **A** and **B** before stripping. Lay one circular pass so traversal **A → B** goes clockwise when viewed from loop +Z. Clockwise is a documented candidate assembly convention; Rev-A requires matching relative circulation, not an absolute clock direction. Every core makes that same physical pass. Logical core numbers below are assignments; the eventual colour map must be documented at both ends.

```text
W1:
 J4.1 / dot -> A1 --one CW pass--> B1 --link--> A2
              A2 --one CW pass--> B2 --link--> A3
              A3 --one CW pass--> B3 --link--> A4
              A4 --one CW pass--> B4 --link--> A5
              A5 --one CW pass--> B5 --link--> A6
              A6 --one CW pass--> B6 --------> J4.2

W_RX: J4.3 -> A7 --one pass--> B7 -> J4.4

W_VR:
 J4.5 / dot -> A8 --one CW pass--> B8 --link--> A9
              A9 --one CW pass--> B9 --link--> A10
             A10 --one CW pass--> B10 -------> J4.6
```

| Winding | Cores | Required local links | Final endpoints / J4 |
| --- | --- | --- | --- |
| W1, six turns | 1–6 | B1–A2, B2–A3, B3–A4, B4–A5, B5–A6 | **A1 dot → .1**, **B6 → .2** |
| W_RX, one turn | 7 | None | A7 → .3, B7 → .4; no required dot |
| W_VR, three turns | 8–10 | B8–A9, B9–A10 | **A8 dot → .5**, **B10 → .6** |
| Gapped external shield | Separate foil | One return only | **.7 SHLD** |
| Spare | None | None | **.8 NC**, unwired |

**CONFIRMED BY FROZEN REV-A DESIGN:** W1 and W_VR dots must represent the same magnetic circulation. End-B-to-next-end-A splices make each series current traverse A → B, so magnetic contributions add: 6I for W1 and 3I for W_VR. Links stay together near 110° and must not make another pass around the frame. An A–A or B–B join can reverse a turn and cause cancellation despite passing a continuity test. Low-frequency inductance and an induced-polarity check must supplement continuity. Verify that the completed groups remain electrically isolated from one another and from the shield before connecting the receiver.

W_RX remains floating/DC-biased at the receiver; reversing its pair is not the V/R sense correction. If field alignment reverses front/rear, swap the completed W_VR endpoints at J4.5/.6, as in M5, then realign RV4. Preserve W1's grounded finish at J4.2. The E antenna at J9 remains required: W_VR injects its signal magnetically; three windings alone do not discriminate front/rear.

## 3. Diameter and inductance comparison

**DESIGN ASSUMPTION:** evaluate **219.6 mm nominal cable centreline** electrically. The clearance-aware mechanical example below uses **219.2 mm**: only −0.4 mm from that target. At 219.6 mm, circumference is 0.6899 m; at 219.2 mm it is 0.6886 m. These are one-pass centreline estimates, not cable cut lengths. Core lay, stripping, cable-end separation and service tails require additional length.

| Winding | Individual-CuL fallback, normal section | Multicore example | Normal-section diameter change |
| --- | --- | --- | --- |
| W1 | 225.8 / 223.0 / 220.2 / 217.4 / 214.6 / 211.8 mm; mean **218.8** | All six close to **219.2** | Mean **+0.4 mm** |
| W_RX | **209.0 mm** | Close to **219.2** | **+10.2 mm** |
| W_VR | 206.2 / 203.4 / 200.6 mm; mean **203.4** | All three close to **219.2** | +13.0 / +15.8 / +18.6; mean **+15.8 mm** |

Fallback CAD includes mounting detours: whole-path mean radial diameters are **218.609 mm W1**, **207.870 mm W_RX**, and **202.306 mm mean W_VR**. Comparing those with an ideal 219.2 mm cable circle gives approximately +0.591 / +11.330 / +16.894 mm. This is a geometric comparison, not an implemented cable route or a measured magnetic effective diameter. All cable cores lie inside the same jacket; conservatively, radial offsets cannot exceed 3.4 mm at nominal OD. Their individual local diameters can therefore differ by up to ±6.8 mm from the centreline, not occupy ten exactly coincident circles. Actual core lay and assigned-core average areas must be checked.

M2's **20–25 µH W1 range, nominal 22.5 µH**, remains a design assumption for the individual winding. A screening model for the compact cable bundle uses the thin circular-loop external-inductance expression discussed in [Dengler, Self inductance of a wire loop as a curve integral](https://arxiv.org/pdf/1204.1486), with a series-aiding N² approximation:

```text
L ≈ μ0 N² R [ln(8R/a_eff) − 2]
N = 6, R = 0.1096 m
illustrative a_eff = 0.5…3.4 mm -> L ≈ 27.1…17.6 µH
```

Here `a_eff` is the winding's effective geometric mean conductor/bundle radius. The assumed endpoints are a sensitivity bracket, **not manufacturer data or guaranteed bounds**. Individual conductor self-inductance, mutual distances and finite bundle layout determine it. Thus **roughly 18–27 µH is a useful bench-search range**, overlapping the old 20–25 µH assumption; no exact L or sign of its change is established. Maintaining W1's mean area does not maintain its inductance when turn spacing changes. The cable's published per-length inductivity describes its cable measurement geometry and must not be multiplied by six to predict this series-aiding loop.

## 4. Copper resistance and loss at 3.56 MHz

**DESIGN ASSUMPTION / CALCULATION:** 20 °C copper resistivity 0.01724 Ω·mm²/m; CuL copper diameter 0.35 mm, area **0.09621 mm²**. The resistivity and skin/proximity-effect model follow [University of Auckland transformer-design teaching material](https://uoa-ee311.github.io/presentations/SK_MP/Transformer_design.pdf). These are material calculations, not Rev-A measurements.

| W1 comparison | Individual CuL | LiYY six cores in series |
| --- | ---: | ---: |
| Circular winding/crossover conductor length | 4.11767 m from fallback CAD | 4.13182 m at 219.2 mm; excludes service tails and conductor lay allowance |
| Ideal copper DC resistance, winding only | **0.738 Ω** | **0.285 Ω** |
| Including example lead budget | CAD 4.22088 m: **0.756 Ω** | A proposed 0.8 m cable gives 4.8 m in W1: **0.331 Ω** ideal |
| Published DC benchmark | No lot-specific resistance supplied | T11 79 Ω/km: **0.326 Ω** for six circular passes; **0.379 Ω** for six full 0.8 m cores |
| Isolated-conductor high-frequency screening model | **1.84 Ω**, winding only | **1.15 Ω**, treating each 0.25 mm² core as equivalent solid copper; winding only |

The approximately 0.11 m excess in the **0.8 m cable scenario** is a feasibility allowance, not a recommended production cut length. Splices and final J4 harness resistance are extra. The DC advantage is about **2×** against the complete example budgets, rather than an assumed improvement in receiver sensitivity.

```text
δ = sqrt(ρ / (π f μ0)) ≈ 35.0 µm at 3.56 MHz
R_skin ≈ ρ l / (π d δ)
equivalent solid diameter for 0.25 mm² ≈ 0.564 mm
```

This high-frequency asymptote omits finite-radius corrections, bends and proximity effects. LiYY's bare strands touch one another: **it is not individually insulated RF litz wire**. Its RF current distribution cannot be calculated by dividing resistance among ideal independent strands. Current crowding, strand contacts/lay and adjacent-core fields can erase the solid-equivalent advantage; the quoted 1.15 Ω is a comparison model, not a cable prediction or rigorous loss bound. Actual AC resistance is at least its DC resistance for a passive copper winding, but no useful guaranteed upper limit is supplied at 3.56 MHz. Both designs also have dielectric, shield and connection loss. Skin-only resistance gives illustrative Q values around 273 / 439 at assumed 22.5 µH; neither is a predicted assembled Q. M2's assumed Q=150 corresponds to about **3.36 Ω total equivalent series loss**.

## 5. Distributed capacitance, self-resonance and CT1

**MANUFACTURER NOMINAL DATA:** the family lists approximately **120 pF/m mutual capacitance**, also recorded in [LAPP's LiYY catalogue sheet](https://t3.lappcdn.com/fileadmin/DAM/Lapp_Mexico/Fichas_Productos/UNITRONIC/144_UNITRONIC_LiYY.pdf). Over a 0.6886 m circular pass this scales to **82.6 pF in the manufacturer's mutual-capacitance configuration**. The value is not absent, but the published information does not identify the 10-core capacitance matrix or its RF test conditions. It is neither automatically W1's terminal capacitance nor a guaranteed maximum for every pair.

Below first self-resonance, a useful energy model is:

```text
C_eff = Σ C_ij |(V_i − V_j)/V_W1|² + shield/ground contributions
```

The voltages are distributed along the cable; the complete calculation integrates along its length. Approximately uniform six-turn induced voltage makes adjacent series turns differ by about V_W1/6 at corresponding positions. **Illustrative capacitance scenarios, not cable measurements:** if five adjacent-turn pair capacitances were each 82.6 pF, they would contribute about **5 × 82.6 / 36 = 11.5 pF**. A single first-to-sixth-turn pair of that value would contribute about **82.6 × (5/6)² = 57.4 pF**. These demonstrate the importance of physical core order; they are not bounds on the unknown matrix. Do not assign 82.6 pF independently to every pair or multiply it by six as terminal capacitance.

Select the colour-to-turn sequence after inspecting/measuring actual adjacency, so strongly coupled neighbours have small voltage differences where practical. Include coupling to core 7, cores 8–10, splice pads, grounded shield and receiver terminations. The individual-CuL construction has unknown capacitance too: thin enamel and its regular 1.4 mm pitch do not establish a measured advantage. PVC packing makes RF loss and electric coupling an additional concern, not proof of a particular capacitance increase.

**CONFIRMED BY FROZEN REV-A DESIGN:** C11 stays **56 pF**, CT1 **5.5–65 pF**, R12 **18 kΩ**. Define `P` as all additional effective W1 capacitance, including winding, shield, splices, connector/PCB and connected auxiliary-path parasitics:

```text
C_required = 1 / ((2πf)² L)
CT1_required = C_required − 56 pF − P
nominal acceptance: 5.5 ≤ CT1_required ≤ 65 pF
```

| Measured L to evaluate | Required total C at 3.56 MHz | Maximum P at nominal CT1 minimum |
| --- | ---: | ---: |
| 18 µH | 111.04 pF | **49.54 pF** |
| 20 µH | 99.93 pF | **38.43 pF** |
| 22.5 µH | 88.83 pF | **27.33 pF** |
| 25 µH | 79.95 pF | **18.45 pF** |
| 27 µH | 74.02 pF | **12.52 pF** |

These are nominal arithmetic limits, not production margins. At 22.5 µH, C11's +2% tolerance alone lowers the P limit to **26.21 pF**. Existing M2 extra-capacitance assumptions were only **2–8 pF**; they cannot simply be carried over to this cable. With P=20 pF, nominal CT1 would be 12.83 pF; with P=30 pF it would require 2.83 pF and fail the frozen tuning range. A cable can have its self-resonance above the receive band yet still fail CT1 because the fixed 56 pF already consumes most of the available capacitance.

For assumed L=22.5 µH, terminal capacitances of **10 / 20 / 30 / 50 pF** give lumped self-resonances **10.61 / 7.50 / 6.13 / 4.75 MHz**. These are scenario values; real distributed resonances must be swept. The 3.56 MHz total-capacitance threshold is 88.83 pF. Evaluate CT1 with the actual receiver/auxiliary loads, then verify useful reception across the documented **3.500–3.620 MHz** band. No C11, CT1 or damping change is authorized as a workaround in this comparison.

**TO BE VERIFIED ON REV-A HARDWARE:** RF dielectric loss. The product information gives no loss tangent at 3.56 MHz. As a sensitivity example only, an effective lossy C=20 pF with assumed tanδ=0.01 has `G=ω C tanδ≈4.47 µS`, equivalent parallel loss about 224 kΩ and about **1.13 Ω additional series loss** at L=22.5 µH. That could consume the skin-only copper saving. The chosen tanδ is not a LiYY/PVC specification. Measure Q rather than claiming that lower DC resistance improves RF performance.

## 6. Mutual coupling and receiver implications

**DESIGN ASSUMPTION:** grouping the cores into one bundle is likely to increase geometrical coupling compared with the inward-displaced auxiliary CuL paths. The amount requires measurement; no numeric k is assigned. `M_ij=k_ij sqrt(L_i L_j)` and `|k_ij|≤1` remain useful checks.

| Pair | Likely consequence of near-common diameter | Required check |
| --- | --- | --- |
| W1 ↔ W_RX | Less radial separation; potentially higher received transfer and stronger reflected detector loading | L/M/k, leakage, loaded resonance/Q, transfer and baseband bandwidth with real QSD clocking |
| W1 ↔ W_VR | Potentially stronger injection and reflected inactive/pressed loading | RV4 balance range, injection phase/headroom, resonance/Q with V/R released and pressed |
| W_RX ↔ W_VR | Potentially stronger direct magnetic transfer, plus inter-core electric coupling | Full three-winding response, phase and unintended capacitive feedthrough; do not assume all injected signal travels through W1 first |

M2 used the **6:1** ratio, k=1 reference and k=0.6/0.8/1 scenarios. The floating RX pair and separate air-core coupling topology are retained, but changed L/M/C and RF losses invalidate a claim that its old source-impedance estimates apply unchanged. M2's conditional differential source was about **403 Ω**, not 50 Ω; its clocked QSD input estimate was about **1.78 kΩ**, not a fixed resistor. The modeled source resistance scales approximately as `k² R_primary/36`; larger coupling raises transferred signal and source resistance and changes detector loading/baseband poles. With 270 nF sampling capacitors, the historical modeled poles spanned approximately 3.80–1.43 kHz. Measure the current RF attenuator/QSD chain at comparable settings; do not select a cable by open-circuit signal amplitude alone.

M5 assumed W1=22.5 µH, Q=150 and **k_W1,VR=0.7–0.8**, with ideal L_VR=5.625 µH and M≈9 µH at k=0.8. Its nominal RV4≈396 Ω, phase≈−17.5°, winding impedance and rear-null predictions are conditional calculations, not cable qualifications. Stronger magnetic coupling can move RV4 balance, while changed capacitance, Q and the direct RX/VR path can change phase. A three-turn ratio preserves neither the old phase nor guaranteed trim/headroom margin. Keep the frozen V/R stage and three turns; measure idle loading and pressed behaviour before selection. The unchanged E whip, enclosure, ground and operator remain part of that test.

## 7. Preliminary support-free cable carrier/lid

**DESIGN ASSUMPTION — CONCEPT ONLY:** a **12.0 mm radial × 14.0 mm assembled Z** annular box section provides a useful comparison. Outer radius is 114, inner radius 102, so normal clear ID is 204 mm. Carrier height is 12.8 mm, bottom 1.6 mm, inner wall 1.2 mm, outer wall 0.8 mm. A separate 1.2 mm lid has two 1.2 × 2.0 overlap lips with 0.2 mm adhesive clearances. No fragile snap arms or integral cable roof are proposed.

![Same-scale fallback and conceptual multicore sections](validation/antenna-multicore/section-comparison.svg)

```text
                separate 1.2 lid / smooth foil substrate
 Z14       +----------------------------------+   R114, OD228
           |    |                         |   |
 Z12.8     |    |  2.0 overlap lips        |   |   adhesive load transfer
 Z10.8     |    +                         +   |
           |                                  |   outer wall 0.8
           |                      ( cable )   |   nominal OD6.8
           |                                  |   cable laid in from above
 Z1.6      +----------------------------------+
 Z0        +==================================+   flat bed face
           R102                         R114
                  radial width 12.0
```

The normal open bay is **10.0 mm wide**, not ten winding grooves. At selected locating stations, simple ≥1.2 mm blocks could establish a **7.2 mm clear cable seat** from R106.0 to R113.2. Nominal cable centre is R109.6, diameter **219.2 mm**, with 0.2 mm radial clearance each side. Stops/keeper ribs are local features, excluded from normal-section calculations. A flat-bottom seat gives cable centre Z5.0 and crown Z8.4 relative to the carrier underside. Lid lips stop at Z10.8, clear of the cable; separately printed keeper ribs could approach its crown without crushing it. Actual cable OD, print tolerance, retention between stations and PVC creep must determine final clearances.

The diameter clearance has a real cost: at exactly 219.6 mm and nominal OD6.8, only **0.8 mm** remains to the outside edge, leaving no fit clearance with a 0.8 wall. A 7.2 seat moves the centreline inward 0.2 mm. A 1.2 outer wall with the same seat would instead give **218.4 mm** centreline diameter. Retain the 0.8 outer-wall example for this calculation, but qualify its two-extrusion integrity and impact resistance; it is not a finalized tolerance stack.

The carrier prints base down, open bay up. The lid prints smooth foil face **down**, lips/keepers up. Each uses a flat bed surface and vertical walls; optional entry chamfers stay ≤45°. A lid spanning the bay after assembly is not a printed bridge. No support, enclosed tunnel or threading is needed by this concept. QIDI Q2 0.4 mm/PETG slicing remains pending because no candidate mesh is implemented. The normal annulus has **228 × 228 mm** XY bounds, giving **26 mm per side** on a centred 280 bed. Local service/attachment features must stay inside that envelope; a true all-feature bounding box can only be verified after candidate CAD. Full rings remain preferred; quarters need not be selected for bed size.

**TO BE FINALIZED BEFORE PRODUCTION BUILD:** attachment details are not solved by this normal section. Existing bolt axes R104.5/65°/115°/245°/295° and Z3 interfaces must remain. Their Ø3.6 bores extend to R106.3, slightly into the proposed cable-seat boundary R106.0; existing collars and actual fastener heads need a deliberate local mounting/clearance solution. Simply copying the fallback collars would obstruct the cable. Local reinforced ears/bosses, clearances, enclosure forks and splice pocket require CAD review without moving the mating interfaces. These may add local width/mass; they do not justify a 19.1-wide zone around the whole ring. At an unchanged Z3 underside, the proposed lid top would be Z17, reducing nominal E-whip clearance to about 3.7 mm before final foil/assembly tolerances. Check that interface too. No candidate enclosure-fit validation is claimed.

## 8. Section area, stiffness and mass

**DESIGN ASSUMPTION / CALCULATION:** local tangent is the beam direction. `I_r=∫(z−zc)²dA` controls out-of-plane bending; `I_z=∫(r−rc)²dA` controls in-plane bending. Both include centroid shifts, groove voids in the fallback and actual lid-lip rectangles. Equal effective longitudinal PETG modulus and complete bonded load transfer are assumed. No copper/cable or foil stiffness is credited. Local holes, keepers, collars, splice cutouts and supports are excluded from section properties.

| Metric | 71517 individual-CuL fallback | Conceptual multicore | Candidate / fallback |
| --- | ---: | ---: | ---: |
| Radial width | 19.1 mm | **12.0 mm** | 0.63× |
| Assembled height | 8.4 mm | **14.0 mm** | 1.67× |
| Material area | 91.64 mm² | **60.80 mm²** | 0.66× |
| I_r, out of plane | 760.78 mm⁴ | **1680.93 mm⁴** | **2.21×** |
| I_z, in plane | 3319.38 mm⁴ | **1156.07 mm⁴** | **0.35×** |
| Plastic volume | **61.24 cm³ actual CAD mesh** | **41.12 cm³ uniform-ring estimate** | 0.67×, excluding candidate local additions |
| Supports | None by design; slicer qualification pending | None by concept; candidate CAD/slicing pending | Both parts flat |

Thus the cable concept improves local out-of-plane stiffness while sacrificing **65% of local in-plane rigidity**. Whole-ring ovalization, handling and attachment compliance need testing; it is not universally stiffer. With no bond, candidate carrier I_r is **661.71 mm⁴**. Even allowing both freely sliding pieces to share curvature gives only **674.26 mm⁴ / 0.89× the bonded fallback**. Adhesive choice, coverage, cure and PETG creep remain critical. The cable cannot be counted on to rescue a failed structural joint.

Mass is a scenario, not a BOM specification or measurement. Assume **solid plastic at 1.27 g/cm³** solely for comparison; the actual PETG density, infill/perimeter outcome and local candidate additions are unknown. Copper density **8.94 g/cm³** follows the [Copper Development Association physical-property table](https://archive.copper.org/resources/properties/atomic_properties.php). For the optional foil scenario use **0.05 mm**, the existing preview thickness, not a frozen production foil specification. Both shields cover top/outside/underside and subtract a 6 mm gap from all faces; leads, overlaps and cutouts are excluded.

| Estimated mass component | Individual CuL fallback | Multicore example |
| --- | ---: | ---: |
| Plastic | **77.8 g**, actual solid mesh volume × assumed density | **52.2 g**, uniform annulus × assumed density, plus unmodeled local features |
| Winding copper / cable | **6.0 g bare Cu**, CAD budgets for all three groups; enamel/lead insulation extra | **39.9 g** for one 0.6886 m pass; **46.4 g** for the 0.8 m cable scenario including jacket/core insulation |
| Optional 0.05 mm external-foil scenario | **13.8 g** | **11.7 g** |
| Frame + windings + scenario foil subtotal | **97.5 g** | **110.3 g** using 0.8 m cable, before local additions |

The cable-only minimum-pass scenario gives approximately **103.8 g** subtotal. The complete assembly estimate is therefore **97.5 g + uncounted fallback items** versus **110.3 g + candidate ears/retainers/splice board/harness/joints** in the 0.8 m scenario. Both exclude fastening/bond materials and the separate E whip; they are not complete measured weights. Changing assumed PETG density to 1.20–1.30 shifts the fallback subtotal to approximately 93.2–99.4 g and the candidate to 107.4–111.5 g before additions. Do not quote 110 g as a finalized complete frame mass.

## 9. Lid and gapped external shield

Install cable, finish splices, test isolation/polarity/L, dry-fit retention, then bond the insulating lid. After cure, repeat electrical tests and install foil. The lid retains the cable, provides electrical insulation and a smooth annular foil substrate, and supplies the second structural flange. Exact adhesive, dielectric backing at service openings, foil width/thickness and repair method remain **TO BE FINALIZED BEFORE PRODUCTION BUILD**.

Candidate normal foil coverage is **12 + 14 + 12 = 38 mm developed width**, versus **46.6 mm** on the fallback; these are geometric coverage sums, not prescribed tape widths. Flat annular top/bottom pieces and an accessible vertical outer band avoid forcing adhesive foil into a recess or onto a compound concavity. Join them into one open shield with the inner face unwrapped. Preserve **6 mm at 90° on every foil face** and only **one electrical return through J4.7**. Leave the LiYY cable unshielded.

**NEVER BRIDGE THE SHIELD GAP.** Keep splice-PCB copper, strain relief and hardware from making a closed annular turn or a second shield connection. The enclosure shield remains separately bonded through TP4. Changed shield distance and added PVC/PETG affect capacitance/Q and must be included in bench measurements.

## 10. Conceptual 110° service/splice region

Keep the winding interruption and route toward J4 at **110°**. Bring both jacketed cable ends to an accessible local inward-facing service pocket, with gentle tangential approaches. Two 6.8 mm jackets cannot be assumed to fit side-by-side in the fallback's 8 mm tray. The unchanged enclosure service-cover port is Ø5.6 mm; a jacketed 6.8 mm cable cannot pass through it. Terminate/splice at the frame and send only the final six winding conductors plus the shield lead through the existing port, using qualified insulation and strain relief.

Prefer a **conceptual dedicated splice board** or fixed labelled solder-junction carrier, with twenty named landing positions A1–A10/B1–B10, exactly seven end-B/end-A links, six J4 outputs and a separately identified sole shield return. It must be short/local, inspectable and electrically isolated between groups; no continuous ground plane or circumferential copper ring is needed. A documented wire-link board may avoid crossing traces. A board would require its own eventual layout/capacitance/strain-relief review; none is designed or fabricated in this task, and the receiver PCB is untouched.

Clamp the jackets before the stripped sections so solder joints do not carry cable bending loads. Do not pull the bundle around sharp tray edges or fold it through a 180° hairpin. A separately removable local splice lid can preserve service access even if the annular structural lid is bonded. Pocket dimensions, stripping length, joint insulation, board size/attachment, final harness and exact cable cut length remain **TO BE FINALIZED BEFORE PRODUCTION BUILD**. Keep any pocket within OD228 and clear of the nearby 115° body attachment and the 90° shield gap. Its local mass and stiffness penalty are not included above.

## 11. Assembly comparison

No winding-time measurements exist. The following is a process comparison, not a minutes-per-unit claim.

| Task | Ten individual CuL groove paths | One ten-core cable |
| --- | --- | --- |
| Installation time | Seat six W1 turns/crossovers, one RX, three VR; mark starts and route delicate leads | Lay one jacketed pass; substantially fewer seating operations, but strip/identify twenty core ends |
| Mistakes | Wrong groove/count, crossed wires, damaged enamel, reversed starts | Fewer winding-placement errors; more end-identification and series-splice errors, including cancellation undetectable by continuity |
| Connections | Continuous W1/W_VR wires with no intermediate soldered turn links | **Seven extra series links**, twenty core-end terminations; use a fixed pad map and checked colour schedule |
| Repair | An individual winding can be replaced before structural closure | A core fault may require whole-cable replacement; external junctions can be reworked if accessible |
| Repeatability | Printable paths fix diameters and separation; builder controls enamel handling | Factory bundle fixes local packing; lot OD/lay/capacitance and splice mapping must be controlled |
| Retention | Small grooves plus lid keepers | Jacket is easier to handle; cable seat, jacket strain relief and keeper clearance still need qualification |
| Shield | Smooth bonded lid; wider 46.6 mm normal developed coverage | Smooth bonded lid; narrower 38 mm coverage, but taller outside wall and local splice opening |
| Club / small series | More winding labour, fewer solder links | Promising with numbered fixture/board, colour schedule and routine L/polarity tests; hand-wired undocumented splices would reduce the advantage |

Both bonded versions restrict later winding access. A removable service cover helps splice repair but does not make the whole annular cable removable without releasing the structural lid. Record that service tradeoff before choosing adhesive retention.

## 12. Smallest useful selection experiment

**HARDWARE TEST REQUIRED BEFORE SELECTION.** Obtain approximately **0.8–1.0 m of the exact 0028310 cable** for a bench coupon, not a production cut recommendation. Wrap one pass on a temporary nonconductive fixture near 219.6 mm centreline (219.2 mm if reproducing the clearance-aware concept), splice the three groups exactly as above and keep service tails short. A new production frame or PCB is not needed to answer the first electrical question.

1. Measure jacket OD, mass per length and per-core DC resistance; photograph/record actual core packing/colours. Check all twenty end identities before linking. Verify three isolated groups, J4 endpoints and series-aiding polarity with a small external drive/pickup loop.
2. With C11/CT1/receiver disconnected, measure each winding L at a frequency well below self-resonance. Measure pairwise series-aiding/opposing L if the instrument permits: `M=(L_aiding−L_opposing)/4`, then `k=M/sqrt(L_i L_j)`. Leave the third winding open and identify its state. Repeat RF transfer tests because low-frequency k alone does not capture inter-core capacitance.
3. Sweep W1 impedance through and above 3.56 MHz using a calibrated RF impedance instrument or weakly coupled generator/pickup arrangement. Record first self-resonance, effective L/C and unloaded loss/Q; avoid a direct 50 Ω termination that would mask winding Q. A generator, loose coupling loops and amplitude measurement can compare resonance width with a known external tuning capacitor, without requiring a network analyzer. Keep the bench tuning/damping parts separate from the unchanged receiver. A low-frequency capacitance meter alone cannot qualify RF dielectric loss or distributed resonance.
4. Repeat with a temporary insulating cover and the intended top/outside/underside gapped foil, at the conceptual separations. Record before/after shield changes and keep the **6 mm gap at 90°** intact. A foil wrap directly on the jacket tests a different shield geometry. Where practical compare with the current CuL fallback under the same fixture/instrument conditions.
5. If the passive result fits the nominal CT1 inequalities with useful margin, connect the unchanged Rev-A receiver/J4, E antenna/J9 and normal battery/enclosure. Align CT1 near **3.56 MHz** in released V/R mode. Record weak-signal response and loaded resonance/bandwidth at comparable attenuator settings across 3.500–3.620 MHz; examine raw/audio bandwidth and receiver self-radiation. Receiver loading cannot be inferred from an unpowered DC check.
6. Use the existing M5 distant-transmitter field alignment in normal holding orientation: rear toward transmitter, V/R pressed, RV4 for deepest rear minimum. Record trim margin, pressed/released detuning, phase-related shallow-null behaviour, overload/headroom, and hand/body influence. Compare with the CuL build; do not claim measured sensitivity or null depth until recorded.

**First go/no-go gate:** measured L/effective capacitance and real receiver loading must allow alignment with the existing C11/CT1 and unchanged 6/1/3 turns. If it fails, this LiYY implementation does not meet the frozen receiver interface; do not silently compensate with an electrical redesign. If it passes, loaded response and achievable V/R balance must be satisfactory against the fallback on the same hardware. There is no frozen numerical minimum Q/null-depth/sensitivity acceptance limit to invent here; record the comparison and make an explicit selection.

Electrical success would justify detailed carrier/attachment/splice CAD, actual zero-support PETG slicing, a fit coupon and full-ring handling/creep tests. Until then, retain the complete **71517 individual-CuL fallback**. The multicore architecture is promising mechanically and operationally, with an explicit in-plane stiffness penalty; its principal unresolved question is the **combined capacitance/RF loss/three-winding loaded response**, not DC resistance or bed size.

## 13. Calculation audit

[Calculation data](validation/antenna-multicore/calculations.json) contains inputs/results and the six signed normal-section rectangles for the candidate. With local x measured outward from R102 and z upward from the underside, they are:

```text
carrier: (0,0)-(12,1.6); (0,1.6)-(1.2,12.8); (11.2,1.6)-(12,12.8)
lid:     (0,12.8)-(12,14); (1.4,10.8)-(2.6,12.8); (9.8,10.8)-(11,12.8)
```

For each rectangle of area A, width b and height h, sum `A(z−zc)²+A h²/12` for I_r and `A(x−xc)²+A b²/12` for I_z, after finding the combined centroid. The candidate centroid is x=5.64737, z=7.01053 mm. Uniform plastic volume is `2π(102+xc)A/1000 = 41.1232 cm³`; this uses the material centroid, not the cable centreline. Current 61.2378 cm³ is the committed actual carrier+lid mesh volume, so its local features are already included. Candidate local-feature omission must be retained in mass comparisons.

This report and its figures/data are documentation artifacts. Production mechanical sources/exports, electrical/PCB/fabrication files and immutable `reference/` are unchanged. Historical audit keys containing `accepted` are preserved for data compatibility with an explicit status correction; they do not denote acceptance of the rejected 3.2 mm plate.
