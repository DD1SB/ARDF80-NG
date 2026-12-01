# Design definition v0.1

Milestones 1–4 implement the schematic signal path from tuned-loop coupling and clocked QSD through differential amplification, fixed image rejection, one-knob attenuation and headphones. Power, antenna and VFO/clock sheets remain byte-for-byte unchanged. M4 extends the QSD sheet at its RF input and raw outputs without changing existing core values or sampling assignments. See [MILESTONE_4.md](MILESTONE_4.md) for the current implementation, calculations and hardware qualification items, [MILESTONE_3.md](MILESTONE_3.md) for the clock, [MILESTONE_2.md](MILESTONE_2.md) for loop/QSD assumptions, and [MILESTONE_1.md](MILESTONE_1.md) for power. V/R, routing and mechanics remain deferred.

## 1. Reference target

The receiver is intended as a durable replacement for simple 80 m beginner/Foxoring receivers (PRX80/PRX80S class). The FJRX85 remains a performance reference, not a feature target.

The DF1FO Spätzle is the immediate design reference because it already minimizes operation and construction. Its documented functions are: resonant magnetic antenna, manual attenuation, direct conversion, F/B sense antenna, audio low-pass and headphone output.

## 2. Architecture freeze

Signal chain:

```
external shielded air-core loop (mechanics deferred)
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

Future sense chain (not implemented):

```
E-field whip
  -> low-current JFET sense stage
  -> dedicated one-turn loop coupling winding
  -> momentary F/B button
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

## 3. Decisions intentionally NOT frozen yet

These are resolved in the schematic design, not by building separate experimental boards:

- exact loop inductance / turn geometry after CAD geometry is fixed;
- final loop coupling strength/winding substitution after measurement (M2 default: six W1 turns to one W_RX turn; no PCB transformer);
- actual dual-pot law/gang tracking, RF stray capacitance and useful strong-signal range (M4 electrical topology implemented);
- VFO startup, actual tuning envelope and drift after first-hardware qualification (M3 values implemented);
- actual I/Q balance and image rejection with the implemented fixed R/C network;
- headphone stability, power/distortion and completed receiver current/noise performance.

Pads/options for one adjacent value on critical passives are acceptable on PCB v0.1. Dedicated SMA test architecture is not.

## 4. Important correction from early concept discussion

A plain linear-pot shunt would compress useful RF attenuation into a small part of rotation. M4 instead implements a **dual 10 kΩ A2 audio-taper voltage divider**: one gang divides the floating W_RX voltage before the QSD; the second divides filtered audio before headphone gain. No active RF variable-gain device is needed. The manufacturer specifies 10% midpoint taper; the documented approximate law gives 43.5 dB total level reduction at half travel and 77.7 dB endpoint range with 1% residual resistance. CW is louder. No second level knob is added.

The first gang changes QSD source resistance and hence the sampling pole; the model explicitly includes this. Fixed 18 kΩ loop damping is unchanged. Nominal modeled loaded Q varies about 22.7–27.8, with no LC detuning in the resistive model. RF harness parasitics remain a qualification item; keep that harness very short. Actual attenuation/overload performance is not guaranteed by the taper approximation.

## 5. Power philosophy

The receiver should contain no switching regulator during receive operation. A 3.0 V rail is compatible with the selected QSD switch, CMOS clock logic, OPA2320 preamplifiers, TS912 phasing, TS922 summer/driver and TLV9001 reference buffer. The independent audio half-supply reference does not load `QSD_VCM`.

A second LDO is not populated by default. The PCB should contain a 0-ohm/ferrite-link boundary that makes a later separate clock rail possible without a board revision.

## 6. Implemented M2 design

The external air-core loop has a documented J4 interface for W1, floating W_RX, gapped shield ground and unconnected future W_VR/spare contacts. The approximately 220 mm/six-turn hypothesis does not define PCB mechanics. The shield must never form a shorted turn.

**DESIGN ASSUMPTION:** nominal L=22.5 µH, unloaded Q=150. C11=56 pF C0G/NP0, 2%, plus CT1=5.5–65 pF provides construction alignment. Including the assumed 2–8 pF parasitics, the tolerance calculation covers 18–27 µH over 3.500–3.620 MHz. Actual loop parameters are not measured. R12=18 kΩ provides fixed damping for band-centre alignment; M4 adds attenuation downstream of W_RX without modifying this sheet.

Default magnetic step-down is six W1 turns to one W_RX turn, with no PCB transformer. The ideal-coupling calculation gives approximately 403 Ω differential source resistance after loss/damping. The commutated QSD input is frequency dependent; the simple model's approximately 1.78 kΩ input and Q≈23.5 are conditional estimates, not hardware facts. Winding/passive substitutions are documented without extra jumpers or regulators.

**CONFIRMED:** SN74CBTLV3253D supports 2.3–3.6 V and is compatible with M1's regulated 3.0 V rail. Two opposing switch banks share four 270 nF/50 V X7R capacitors. Gray-code selects run 00→01→11→10; each decoded state is 25% duty and each storage capacitor is driven 50% of the time. M3 supplies the documented Johnson clock. M4 inserts RF division before pin 7 and adds MOS amplifier inputs; core values/pin-phase assignments remain unchanged.

Raw differential outputs have nominal 1.5 V common mode and an original estimated 1.43 kHz integration pole in the unity-coupling model. M4's OPA2320 inputs are high impedance/low bias; no raw-node shunts are added. With the attenuator fitted, the conditional weak-setting pole is about 1.45 kHz and varies with the knob. The fixed M4 phase/sum network rejects the upper RF sideband.

**TO BE VERIFIED ON HARDWARE:** loop L/Q/parasitics, effective turns ratio/coupling, actual QSD loading and pole, clock artifacts and I/Q balance. There is no measured sensitivity, noise-figure or sideband-rejection claim. PCB placement/routing, mechanics and V/R remain deferred.

## 7. Implemented M3 design

**CONFIRMED:** U5 Nexperia 74LVC74AD operates over 1.65–3.6 V, U6 74LVC1G14GV over 1.65–5.5 V, compatible with regulated M1 3 V. Both FF clocks share the buffered master; D0=not S1 and D1=S0 produce 00→01→11→10 from any binary startup state. All asynchronous inputs are tied HIGH; decoded sampling intervals are 25%, preserving M2's opposing banks and 50% total sampling duty per capacitor. Existing TP5/TP6 test S0/S1; TP13 tests the master.

The VFO uses Q2 BC847B, L1 Coilcraft 1008CS-182XGRC, 1.8 µH ±2%, C23/C24=27/220 pF C0G, CT2=5.5–65 pF, and D3 MACOM MAVR-000405-0287FT dual common-cathode varactor through 100 pF C0G. RV1 is a 10 kΩ linear off-board knob through J5; CW increases frequency. CT2 aligns the high end, RV2=20 kΩ sets span/low end. One primary LDO remains; 10 Ω / 10 µF / 100 nF isolates the VFO from the existing clock rail.

**DESIGN ASSUMPTION:** typical MACOM below 3 V curve and 18 pF effective loading give 14.000–14.480 MHz with 1.540–2.990 V bias. All 2,048 conditional tolerance corners fit the two adjustments; the actual diode curve/active parasitics are not guaranteed by this model. Allow 5–10 mA additional M3 current including sine-drive buffer current. Limited transient evidence supports startup/buffer crossing under its stated assumptions.

**TO BE VERIFIED ON HARDWARE:** production startup, actual large-signal C/V, alignment range, warm-up/outdoor drift, supply pulling, clock duty/current and antenna feedthrough. Practical operation without continuous retuning is an acceptance goal, not a measured result. The M3 sheet is unchanged by M4.

## 8. Implemented M4 design

**CONFIRMED:** all chosen amplifiers support the regulated 3 V rail and mid-rail signals; exported pin/footprint maps match the exact parts. Two OPA2320AID duals use 2.2 kΩ/442 Ω bridges for differential gain 10.955 and common-mode gain one. TLV9001IDBVR buffers a separate bypassed 10 kΩ/10 kΩ reference. TS912IDT implements complementary LP/HP difference amplifiers with 15.8 kΩ 1% resistors and 10 nF 2% C0G capacitors, followed by positive equal summing selecting the lower RF sideband. Gain-setting/summing-weight resistors are 0.1%; no M4 alignment is needed.

**DESIGN ASSUMPTION / conditional calculation:** nominal rejection is 14.9/48.8/15.7 dB at 700/1000/1400 Hz; a conservative component/knob sweep gives a 10.2 dB minimum over 700–1400 Hz. Ideal centre cancellation is not a hardware guarantee. The complete nominal weak-setting response, including QSD integration, is −3 dB around 274–1471 Hz and −6 dB around 178–2005 Hz. The model's differential first-stage white-noise density is 12.8 nV/√Hz at 1 kHz; it does not establish receiver noise figure or field sensitivity.

U10 TS922IDT supplies a gain-4.7/branch summer with 1.88 kHz pole and a headphone stage with audio gain 51/DC gain one. C45/10 kΩ pot gives a 339 Hz high-pass pole. The headphone output uses 47 Ω isolation and 100 µF coupling into series 2×32 Ω capsules: tip output, ring protected ground, sleeve NC. A 0.8 V peak driver allowance gives about 1.66 mW total capsule power; distortion/stability must be verified. M4 idle estimate is 8.4 mA; allow 12 mA plus approximately 3 mA signal-dependent current until measured.

**TO BE VERIFIED ON HARDWARE:** image rejection with real I/Q mismatch/clock phase, audio/reference noise, DC offsets, all-stage clipping, actual dual-pot law/range, loop detuning/Q with its RF harness, headset transients/drive/distortion, current and antenna self-interference. See the reproducible gain/loading/tolerance calculations in [MILESTONE_4.md](MILESTONE_4.md). No V/R, AGC, extra user control, PCB routing or mechanical design is implemented.

The fixed lower-sideband choice requires LO above the carrier. Align the existing M3 controls at 14.004–14.484 MHz master to cover 3.500–3.620 MHz carriers with a 1 kHz beat. The conditional M3 model passes all original 2048 tolerance corners at these targets. Its schematic, values and number of adjustments remain unchanged; actual alignment and drift still require hardware qualification.
