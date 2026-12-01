# Design definition v0.1

Milestones 1 and 2 implement power, the external loop/tuned input interface, passive magnetic coupling and the double-balanced QSD through raw differential I/Q. Power is unchanged from M1. Clock, attenuation, sense, baseband amplification/image rejection and audio remain future design definitions. See [MILESTONE_2.md](MILESTONE_2.md) for calculations, assumptions and validation, and [MILESTONE_1.md](MILESTONE_1.md) for the historical power foundation.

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
14.00 ... 14.48 MHz analog LC VFO
  -> /4 quadrature divider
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
- exact 14 MHz VFO L/C/varactor values;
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

**CONFIRMED:** SN74CBTLV3253D supports 2.3–3.6 V and is compatible with M1's regulated 3.0 V rail. Two opposing switch banks share four 270 nF/50 V X7R capacitors. Gray-code selects run 00→01→11→10; each decoded state is 25% duty and each storage capacitor is driven 50% of the time. No clock generator is implemented.

Raw differential outputs have nominal 1.5 V common mode and an estimated 1.43 kHz integration pole in the unity-coupling model. The later amplifier must have high input impedance and low bias current; no image-reject network is present, so both sidebands still reach baseband.

**TO BE VERIFIED ON HARDWARE:** loop L/Q/parasitics, effective turns ratio/coupling, actual QSD loading and pole, clock artifacts and I/Q balance. There is no simulated or measured sensitivity, noise-figure or sideband-rejection claim. PCB placement/routing, mechanical design and every later receiver stage remain deferred.
