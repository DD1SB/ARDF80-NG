# Design definition v0.1

Milestone 1 implements only the documented power chain in `hardware/kicad/01_power.kicad_sch`. The remaining signal/clock chains below remain design definitions, with empty hierarchical placeholders. See [MILESTONE_1.md](MILESTONE_1.md) for implementation and validation results.

## 1. Reference target

The receiver is intended as a durable replacement for simple 80 m beginner/Foxoring receivers (PRX80/PRX80S class). The FJRX85 remains a performance reference, not a feature target.

The DF1FO Spätzle is the immediate design reference because it already minimizes operation and construction. Its documented functions are: resonant magnetic antenna, manual attenuation, direct conversion, F/B sense antenna, audio low-pass and headphone output.

## 2. Architecture freeze

Signal chain:

```
printed shielded loop
  -> fixed/tunable resonant input circuit
  -> passive coupling / RF attenuation
  -> double-balanced QSD (Tayloe)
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
- exact loop-to-QSD transformer ratio;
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
