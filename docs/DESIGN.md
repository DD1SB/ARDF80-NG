# Design definition v0.1

Milestones 1–3 implement power, the external loop/tuned input interface, passive magnetic coupling, double-balanced QSD, and the analog VFO/buffer/Johnson clock. Power and M2 antenna/QSD sheets remain unchanged. Raw differential I/Q ends at sheet 04; attenuation, sense, baseband amplification/image rejection and audio remain future design definitions. See [MILESTONE_3.md](MILESTONE_3.md) for current implementation and hardware qualification items, [MILESTONE_2.md](MILESTONE_2.md) for loop/QSD assumptions, and [MILESTONE_1.md](MILESTONE_1.md) for power.

## 1. Reference target

The receiver is intended as a durable replacement for simple 80 m beginner/Foxoring receivers (PRX80/PRX80S class). The FJRX85 remains a performance reference, not a feature target.

The DF1FO Spätzle is the immediate design reference because it already minimizes operation and construction. Its documented functions are: resonant magnetic antenna, manual attenuation, direct conversion, F/B sense antenna, audio low-pass and headphone output.

## 2. Architecture freeze

Signal chain:

```
printed shielded loop
  -> fixed/tunable resonant input circuit
  -> passive coupling (M2) / RF attenuation (future)
  -> double-balanced QSD (Tayloe)
  -> raw differential I+/I-/Q+/Q- (M2 ends here)
  -> differential I/Q baseband preamplifier
  -> minimal I/Q phase-combination network around ~1 kHz
  -> audio filtering / gain / second attenuation section
  -> headphone output
```

Clock chain:

```
14.00 ... 14.48 MHz BC847B Colpitts LC VFO + dual-varactor knob
  -> AC-coupled 74LVC1G14 buffer
  -> two-flip-flop 74LVC74A Johnson /4
  -> QSD select inputs
```

Sense chain:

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
- exact shape of the manual RF attenuation law;
- VFO startup, actual tuning envelope and drift after first-hardware qualification (M3 values implemented);
- exact I/Q phase-combiner R/C values and audio filter order;
- final headphone coupling arrangement.

Pads/options for one adjacent value on critical passives are acceptable on PCB v0.1. Dedicated SMA test architecture is not.

## 4. Important correction from early concept discussion

A plain 10 kΩ linear pot used directly as a shunt across a one-turn RF coupling winding would concentrate most useful attenuation in a very small part of the mechanical rotation. Therefore the earlier '10 kΩ ganged pot as direct RF shunt + audio attenuator' is NOT frozen as the final attenuator solution.

The goal remains a single attenuation control, but the RF law must be made usable. Preferred directions, in order:

1. passive shaped shunt network around one pot gang;
2. a current-production small-signal FET/MOSFET used as voltage-controlled RF shunt, driven by the attenuation pot;
3. stepped passive RF attenuation only if continuous control cannot be made simple.

No obsolete dual-gate MOSFET dependency is allowed.

## 5. Power philosophy

The receiver should contain no switching regulator during receive operation. A 3.0 V rail is compatible with the selected QSD switch, CMOS clock logic, OPA2320 baseband amplifier and TS912 audio stage.

A second LDO is not populated by default. The PCB should contain a 0-ohm/ferrite-link boundary that makes a later separate clock rail possible without a board revision.

## 6. Implemented M2 design

The external air-core loop has a documented J4 interface for W1, floating W_RX, gapped shield ground and unconnected future W_VR/spare contacts. The approximately 220 mm/six-turn hypothesis does not define PCB mechanics. The shield must never form a shorted turn.

**DESIGN ASSUMPTION:** nominal L=22.5 µH, unloaded Q=150. C11=56 pF C0G/NP0, 2%, plus CT1=5.5–65 pF provides construction alignment. Including the assumed 2–8 pF parasitics, the tolerance calculation covers 18–27 µH over 3.500–3.620 MHz. Actual loop parameters are not measured. R12=18 kΩ provides fixed damping for band-centre alignment; the attenuation control remains absent.

Default magnetic step-down is six W1 turns to one W_RX turn, with no PCB transformer. The ideal-coupling calculation gives approximately 403 Ω differential source resistance after loss/damping. The commutated QSD input is frequency dependent; the simple model's approximately 1.78 kΩ input and Q≈23.5 are conditional estimates, not hardware facts. Winding/passive substitutions are documented without extra jumpers or regulators.

**CONFIRMED:** SN74CBTLV3253D supports 2.3–3.6 V and is compatible with M1's regulated 3.0 V rail. Two opposing switch banks share four 270 nF/50 V X7R capacitors. Gray-code selects run 00→01→11→10; each decoded state is 25% duty and each storage capacitor is driven 50% of the time. M3 now supplies the documented Johnson clock; the M2 circuit itself is unchanged.

Raw differential outputs have nominal 1.5 V common mode and an estimated 1.43 kHz integration pole in the unity-coupling model. The later amplifier must have high input impedance and low bias current; no image-reject network is present, so both sidebands still reach baseband.

**TO BE VERIFIED ON HARDWARE:** loop L/Q/parasitics, effective turns ratio/coupling, actual QSD loading and pole, clock artifacts and I/Q balance. There is no simulated or measured sensitivity, noise-figure or sideband-rejection claim. PCB placement/routing, mechanical design and every later receiver stage remain deferred.

## 7. Implemented M3 design

**CONFIRMED:** U5 Nexperia 74LVC74AD operates over 1.65–3.6 V, U6 74LVC1G14GV over 1.65–5.5 V, compatible with regulated M1 3 V. Both FF clocks share the buffered master; D0=not S1 and D1=S0 produce 00→01→11→10 from any binary startup state. All asynchronous inputs are tied HIGH; decoded sampling intervals are 25%, preserving M2's opposing banks and 50% total sampling duty per capacitor. Existing TP5/TP6 test S0/S1; TP13 tests the master.

The VFO uses Q2 BC847B, L1 Coilcraft 1008CS-182XGRC, 1.8 µH ±2%, C23/C24=27/220 pF C0G, CT2=5.5–65 pF, and D3 MACOM MAVR-000405-0287FT dual common-cathode varactor through 100 pF C0G. RV1 is a 10 kΩ linear off-board knob through J5; CW increases frequency. CT2 aligns the high end, RV2=20 kΩ sets span/low end. One primary LDO remains; 10 Ω / 10 µF / 100 nF isolates the VFO from the existing clock rail.

**DESIGN ASSUMPTION:** typical MACOM below 3 V curve and 18 pF effective loading give 14.000–14.480 MHz with 1.540–2.990 V bias. All 2,048 conditional tolerance corners fit the two adjustments; the actual diode curve/active parasitics are not guaranteed by this model. Allow 5–10 mA additional M3 current including sine-drive buffer current. Limited transient evidence supports startup/buffer crossing under its stated assumptions.

**TO BE VERIFIED ON HARDWARE:** production startup, actual large-signal C/V, alignment range, warm-up/outdoor drift, supply pulling, clock duty/current and antenna feedthrough. Practical operation without continuous retuning is an acceptance goal, not a measured result. M3 implements no attenuation, V/R, I/Q phase cancellation, baseband/audio amplification, routing or mechanical design.
