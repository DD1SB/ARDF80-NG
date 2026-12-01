# Design definition v0.1

This engineering record follows the original design brief through the Rev-A electrical freeze. The [project overview](../README.md) lists current development targets alongside implemented behaviour. The [antenna guide](ANTENNA_REVA.md) defines the current mechanical build.

Milestones 1–5 implement the complete schematic from tuned-loop coupling and clocked QSD through differential amplification, fixed image rejection, one-knob attenuation, headphones and momentary V/R sense. Power circuitry and VFO/clock circuitry are preserved; M6 corrects mechanical control/connector metadata and RV3 pad numbering, with one passive panel-switch termination; M5 extends the reserved antenna winding contacts. M4 extends the QSD sheet at its RF input and raw outputs without changing existing core values or sampling assignments. See [MILESTONE_5.md](MILESTONE_5.md) for the final electrical freeze, [MILESTONE_4.md](MILESTONE_4.md) for baseband/audio, calculations and hardware qualification items, [MILESTONE_3.md](MILESTONE_3.md) for the clock, [MILESTONE_2.md](MILESTONE_2.md) for loop/QSD assumptions, and [MILESTONE_1.md](MILESTONE_1.md) for power. [M6](MILESTONE_6.md) implements the in-loop mechanical envelope and PCB placement; M7A/M7B complete routing and M7C releases a hardware-validation prototype. There are no additional receiver features planned before prototype qualification.

## 1. Reference target

The receiver is intended as a durable replacement for simple 80 m beginner/Foxoring receivers (PRX80/PRX80S class). The FJRX85 remains a performance reference, not a feature target.

The DF1FO Spätzle is the immediate design reference because it already minimizes operation and construction. Its documented functions are: resonant magnetic antenna, manual attenuation, direct conversion, F/B sense antenna, audio low-pass and headphone output.

## 2. Architecture freeze

Signal chain:

```
external shielded air-core loop (M6 indexed frame concept)
  -> fixed/tunable resonant input circuit
  -> six-to-one passive coupling (M2 hypothesis) / audio-taper RF divider (M4)
  -> double-balanced QSD (Tayloe)
  -> raw differential I+/I-/Q+/Q- (M2 ends here)
  -> OPA2320 differential preamplifiers, gain 10.955
  -> TS912 complementary RC phasing at 1007 Hz, lower RF sideband
  -> TS922 summing / fixed filtering / ganged AF attenuation
  -> TS922 headphone gain / AC coupling / 64-ohm series stereo load
```

Clock chain:

```
14.00 ... 14.48 MHz BC847B Colpitts LC VFO + dual-varactor knob
  -> AC-coupled 74LVC1G14 buffer
  -> two-flip-flop 74LVC74A Johnson /4
  -> QSD select inputs
```

Implemented M5 sense chain:

```
E-field whip / low-C static protection
  -> MMBF4393 source follower
  -> BC847B emitter-degenerated driver + BC847B cascode
  -> dedicated three-turn W_VR injection winding
  -> one internal balance adjustment; momentary power + winding-return isolation
```

Power chain:

```
USB-C 5 V
  -> TP4056 charger (about 0.4 A target)
  -> 1S Li-ion cell
  -> DW01A + FS8205A protection (copy proven FoxIdent topology)
  -> mechanical receiver power switch
  -> TPS7A20 3.0 V low-noise LDO
  -> 3V0_RX
```

## 3. Hardware qualification within the electrical feature freeze

The receiver features/topology are frozen. These component/antenna assumptions require measurement on the first prototype:

- exact loop inductance / turn geometry after CAD geometry is fixed;
- final loop coupling strength/winding substitution after measurement (M2 default: six W1 turns to one W_RX turn; no PCB transformer);
- actual dual-pot law/gang tracking, RF stray capacitance and useful strong-signal range (M4 electrical topology implemented);
- VFO startup, actual tuning envelope and drift after first-hardware qualification (M3 values implemented);
- actual I/Q balance and image rejection with the implemented fixed R/C network;
- headphone stability, power/distortion and completed receiver current/noise performance;
- V/R transistor bias/phase, whip effective height/capacitance, W_VR coupling/parasitics, inactive loading and actual rear-null balance.

Pads/options for one adjacent value on critical passives are acceptable on PCB v0.1. Dedicated SMA test architecture is not.

## 4. Important correction from early concept discussion

A plain linear-pot shunt would compress useful RF attenuation into a small part of rotation. M4 instead implements a **dual 10 kΩ A2 audio-taper voltage divider**: one gang divides the floating W_RX voltage before the QSD; the second divides filtered audio before headphone gain. No active RF variable-gain device is needed. The manufacturer specifies 10% midpoint taper; the documented approximate law gives 43.5 dB total level reduction at half travel and 77.7 dB endpoint range with 1% residual resistance. CW is louder. No second level knob is added.

The first gang changes QSD source resistance and hence the sampling pole; the model explicitly includes this. Fixed 18 kΩ loop damping is unchanged. Nominal modeled loaded Q varies about 22.7–27.8, with no LC detuning in the resistive model. **M5 hard requirement:** RV3 mounts directly on the receiver PCB immediately behind the front panel, close to QSD/coupling. A long RF harness is not permitted; J6/J8 are DNP and board excluded. The manufacturer-derived dual-pot footprint resolves the previous external-control ambiguity. Actual attenuation/overload performance is not guaranteed by the taper approximation.

## 5. Power philosophy

The receiver should contain no switching regulator during receive operation. A 3.0 V rail is compatible with the selected QSD switch, CMOS clock logic, OPA2320 preamplifiers, TS912 phasing, TS922 summer/driver and TLV9001 reference buffer. The independent audio half-supply reference does not load `QSD_VCM`.

A second LDO is not populated by default. The PCB should contain a 0-ohm/ferrite-link boundary that makes a later separate clock rail possible without a board revision.

## 6. Implemented M2 design

The external air-core loop has a documented J4 interface for W1, floating W_RX, gapped shield ground and M5 W_VR injection contacts and one unconnected spare contact. The approximately 220 mm/six-turn hypothesis does not define PCB mechanics. The shield must never form a shorted turn.

**DESIGN ASSUMPTION:** nominal L=22.5 µH, unloaded Q=150. C11=56 pF C0G/NP0, 2%, plus CT1=5.5–65 pF provides construction alignment. Including the assumed 2–8 pF parasitics, the tolerance calculation covers 18–27 µH over 3.500–3.620 MHz. Actual loop parameters are not measured. R12=18 kΩ provides fixed damping for band-centre alignment; M4 adds attenuation downstream of W_RX without modifying this sheet.

Default magnetic step-down is six W1 turns to one W_RX turn, with no PCB transformer. The ideal-coupling calculation gives approximately 403 Ω differential source resistance after loss/damping. The commutated QSD input is frequency dependent; the simple model's approximately 1.78 kΩ input and Q≈23.5 are conditional estimates, not hardware facts. Winding/passive substitutions are documented without extra jumpers or regulators.

**CONFIRMED:** SN74CBTLV3253D supports 2.3–3.6 V and is compatible with M1's regulated 3.0 V rail. Two opposing switch banks share four 270 nF/50 V X7R capacitors. Gray-code selects run 00→01→11→10; each decoded state is 25% duty and each storage capacitor is driven 50% of the time. M3 supplies the documented Johnson clock. M4 inserts RF division before pin 7 and adds MOS amplifier inputs; core values/pin-phase assignments remain unchanged.

Raw differential outputs have nominal 1.5 V common mode and an original estimated 1.43 kHz integration pole in the unity-coupling model. M4's OPA2320 inputs are high impedance/low bias; no raw-node shunts are added. With the attenuator fitted, the conditional weak-setting pole is about 1.45 kHz and varies with the knob. The fixed M4 phase/sum network rejects the upper RF sideband.

**TO BE VERIFIED ON HARDWARE:** loop L/Q/parasitics, effective turns ratio/coupling, actual QSD loading and pole, clock artifacts and I/Q balance. There is no measured sensitivity, noise-figure or sideband-rejection claim. M5 implements the reserved V/R function; M6 adds PCB placement and mechanical interfaces. Copper routing remains deferred.

## 7. Implemented M3 design

**CONFIRMED:** U5 Nexperia 74LVC74AD operates over 1.65–3.6 V, U6 74LVC1G14GV over 1.65–5.5 V, compatible with regulated M1 3 V. Both FF clocks share the buffered master; D0=not S1 and D1=S0 produce 00→01→11→10 from any binary startup state. All asynchronous inputs are tied HIGH; decoded sampling intervals are 25%, preserving M2's opposing banks and 50% total sampling duty per capacitor. Existing TP5/TP6 test S0/S1; TP13 tests the master.

The VFO uses Q2 BC847B, L1 Coilcraft 1008CS-182XGRC, 1.8 µH ±2%, C23/C24=27/220 pF C0G, CT2=5.5–65 pF, and D3 MACOM MAVR-000405-0287FT dual common-cathode varactor through 100 pF C0G. RV1 is a directly PCB-mounted 10 kΩ linear Bourns PDB181-K420K-103B knob after the M6 mechanical correction; J5 is a DNP terminal map. CW increases frequency. CT2 aligns the high end, RV2=20 kΩ sets span/low end. One primary LDO remains; 10 Ω / 10 µF / 100 nF isolates the VFO from the existing clock rail.

**DESIGN ASSUMPTION:** typical MACOM below 3 V curve and 18 pF effective loading give 14.000–14.480 MHz with 1.540–2.990 V bias. All 2,048 conditional tolerance corners fit the two adjustments; the actual diode curve/active parasitics are not guaranteed by this model. Allow 5–10 mA additional M3 current including sine-drive buffer current. Limited transient evidence supports startup/buffer crossing under its stated assumptions.

**TO BE VERIFIED ON HARDWARE:** production startup, actual large-signal C/V, alignment range, warm-up/outdoor drift, supply pulling, clock duty/current and antenna feedthrough. Practical operation without continuous retuning is an acceptance goal, not a measured result. The M3 sheet is unchanged through M5.

## 8. Implemented M4 design

**CONFIRMED:** all chosen amplifiers support the regulated 3 V rail and mid-rail signals; exported pin/footprint maps match the exact parts. Two OPA2320AID duals use 2.2 kΩ/442 Ω bridges for differential gain 10.955 and common-mode gain one. TLV9001IDBVR buffers a separate bypassed 10 kΩ/10 kΩ reference. TS912IDT implements complementary LP/HP difference amplifiers with 15.8 kΩ 1% resistors and 10 nF 2% C0G capacitors, followed by positive equal summing selecting the lower RF sideband. Gain-setting/summing-weight resistors are 0.1%; no M4 alignment is needed.

**DESIGN ASSUMPTION / conditional calculation:** nominal rejection is 14.9/48.8/15.7 dB at 700/1000/1400 Hz; a conservative component/knob sweep gives a 10.2 dB minimum over 700–1400 Hz. Ideal centre cancellation is not a hardware guarantee. The complete nominal weak-setting response, including QSD integration, is −3 dB around 274–1471 Hz and −6 dB around 178–2005 Hz. The model's differential first-stage white-noise density is 12.8 nV/√Hz at 1 kHz; it does not establish receiver noise figure or field sensitivity.

U10 TS922IDT supplies a gain-4.7/branch summer with 1.88 kHz pole and a headphone stage with audio gain 51/DC gain one. C45/10 kΩ pot gives a 339 Hz high-pass pole. The headphone output uses 47 Ω isolation and 100 µF coupling into series 2×32 Ω capsules: tip output, ring protected ground, sleeve NC. A 0.8 V peak driver allowance gives about 1.66 mW total capsule power; distortion/stability must be verified. M4 idle estimate is 8.4 mA; allow 12 mA plus approximately 3 mA signal-dependent current until measured.

**TO BE VERIFIED ON HARDWARE:** image rejection with real I/Q mismatch/clock phase, audio/reference noise, DC offsets, all-stage clipping, actual dual-pot law/range, loop detuning/Q with the PCB-mounted RF pot, headset transients/drive/distortion, current and antenna self-interference. See the reproducible gain/loading/tolerance calculations in [MILESTONE_4.md](MILESTONE_4.md). M5 adds only the planned momentary V/R control. No AGC or extra mode is implemented; M6 adds mechanical integration without routing.

The fixed lower-sideband choice requires LO above the carrier. Align the existing M3 controls at 14.004–14.484 MHz master to cover 3.500–3.620 MHz carriers with a 1 kHz beat. The conditional M3 model passes all original 2048 tolerance corners at these targets. Its schematic, values and number of adjustments remain unchanged; actual alignment and drift still require hardware qualification.

## 9. Implemented M5 direction sense and freeze

**CONFIRMED:** current-production MMBF4393LT1G and BC847B,215 package/pin maps; momentary TL2230 OA contact sequence; TPD1E01B04DPYR 0.23 pF maximum capacitance; native connections and reproducible conditional arithmetic. One internal RV4=1 kΩ rheostat controls current-driver emitter feedback. A DPDT button energizes the local 47 Ω/10 µF/100 nF supply and connects the three-turn W_VR return only while pressed. Released, both paths open. Every return is protected ground; M1–M4 electrical values and sampling polarity are retained.

**DESIGN ASSUMPTION:** 20–22 cm E whip, 0.10–0.11 m effective height, 3–8 pF antenna capacitance; three-turn W_VR on the same mean loop area, nominal M=9 µH. W1 dot=J4.1 / W_VR dot=J4.5, same circulation. If front/rear sense reverses, swap only J4.5/6. The bounded model reaches equal magnitude with RV4 approximately 10–542 Ω and phase −26.9…−13.4°, rather than assuming perfect phase. Expected added current is 1.74 mA at nominal balance, with a modeled 0.62–5.63 mA full-setting range. Whole-receiver estimates are 17.23 mA normal, 18.96 mA pressed and 36.41 mA conservative allowance.

**TO BE VERIFIED ON HARDWARE:** DC/RF device spread at 3 V, actual balance and rear-null depth, inactive winding loading/detuning, E-input protection, operator/environment influence, clock pickup/re-radiation and switch clicks. Field alignment uses a distant transmitter, normal holding orientation and one rear-minimum adjustment. No phase knob or polarity switch is added. See [MILESTONE_5.md](MILESTONE_5.md) for the phasor model, current/runtime budget, complete integration review and all acceptance checks. Receiver electrical features are frozen; later work is prototype/layout/mechanical implementation and qualification of this design.

## 10. Corrected M6 electromechanical handoff

The original M6 90 × 100 mm PCB /98 × 108 × 56 mm body was rejected after ergonomic review: the enclosure must be a one-hand grip inside the loop. The corrected two-layer PCB is **40 × 160 × 1.6 mm**, with a **47 × 168 × 33 mm** central body. All 174 schematic board footprints plus four mounting holes fit without fitted courtyard overlap; zero tracks, vias or copper pours. The 35 × 170 and 38 × 164 alternatives were compared as envelopes; only 40 × 160 is populated/DRC-verified.

**CONFIRMED BY CAD:** both direct PCB pots have parallel +X shafts on one narrow control face, at CAD (20,52,12.5) and (20,26,12.5). RV1 becomes the mechanically matching PDB181-K420K-103B, preserving 10 kΩ linear function/pin nets; J5 DNP. RV3 remains PDB182-K420K-103A2; a manufacturer-view audit corrects mirrored pad labels1↔3/4↔6 without moving lands or changing circuitry. SW2 is off-board in an offset thumb-face carrier, four short wires to passive J10. M1–M5 component values and original pin connections are preserved and calculations rechecked.

**DESIGN ASSUMPTION:** one insulated pre-tabbed 18650 lies longitudinally above low-profile front parts, centre CAD (0,−35.5,12.9), with a removable hatch and F.Cu RT1 thermal contact. Five LDO/bypass parts are on B.Cu; the future substantially continuous protected-ground plane remains a routing requirement. Loop219.6 mm mean /228 mm frame, indexed6/1/3 windings and6 mm foil gap are retained. Four insulating forks attach the body at its ends; lower-left headphones/lower-right service USB avoid grip and loop. Separate gapped loop foil and grounded enclosure foil remain distinct.

**TO BE VERIFIED ON PHYSICAL PROTOTYPE:** small-hand reach, rapid rotation, purchased pots/knobs/plug and carrier fit, clamp/attachment stiffness, mass/balance, cell restraint/insulation, NTC thermal response and charger heat. All electrical/RF qualification questions remain. [MILESTONE_6.md](MILESTONE_6.md) documents correction history, dimensions, drawings, alignment access, service and routing constraints. Receiver features remain frozen. M6 ended with an unrouted board; the current routing status follows below.

## 11. M7A/M7B layout status

**CONFIRMED BY DESIGN/DRC:** M7A sensitive copper is preserved and M7B completes the remaining routing on the frozen two-layer 40 × 160 mm board. Global unrouted count is zero; ERC, physical DRC and schematic/PCB parity have zero errors/warnings, with no disabled checks or exclusions. The schematic, assigned libraries, corrected-M6 mechanical CAD and locked positions remain unchanged. Nineteen unlocked ordinary passive placements are adjusted; no M7A routed endpoint moves.

One protected-ground network extends over B.Cu with clock and lower-board F.Cu returns. Raw cell negative remains separate through the protection FETs. The five RF/VFO pour keepouts, single J4.7 loop-shield terminal, separate TP4 enclosure-shield contact and isolated mounting holes remain authoritative. [MILESTONE_7B.md](MILESTONE_7B.md) records supply/audio/charging routes, return paths and remaining review constraints.

**TO BE VERIFIED ON REV-A HARDWARE:** all earlier RF, audio, direction-sense, thermal and ergonomic assumptions remain open. M7C still owns final copper/manufacturing/assembly/mechanical review and release artifacts. This fully connected board is not fabrication-released; no hardware has been ordered.

## 13. M7C Rev-A prototype release freeze

**CONFIRMED BY DESIGN/DRC:** final two-layer40×160×1.6 mm PCB,1775 track segments/315 through vias/72 ground vias; three protected-ground fills, five unchanged RF/VFO exclusions, zero ERC/DRC warnings/errors/unconnected items and independent parity/domain checks pass. All M7A/M7B tracks and corrected-M6 placements/geometry remain unchanged. Two local LDO-return stitches and release legends complete the computer-design freeze. See [M7C](MILESTONE_7C.md) for final copper/return/thermal/footprint/mechanical evidence, [release](../hardware/fabrication/rev-a/README.md) for outputs and [BOM_REVA](../hardware/BOM_REVA.csv) for assembly intent.

**DESIGN ASSUMPTION:** plane geometry, local bypasses and source damping sufficiently control return impedance/pickup. U1 exposed pad/four thermal vias spread approximately0.73–0.95 W calculated high-loss charging heat; enclosed thermal regulation is not guaranteed. The final regenerated mechanical envelopes fit the frozen47×168×33 mm grip and18650, but purchased-part/hand fit remains unmeasured.

**TO BE VERIFIED ON REV-A HARDWARE:** every RF/noise/drift/direction/thermal/current/ergonomic target in [acceptance](ACCEPTANCE_REVA.md), including no audible interference at10 m. Rev A is PROTOTYPE; files are fabrication-released, hardware validation is pending, and no production readiness, orders, additional features or second revision are claimed. Earlier milestone sections describe their historical stages.
