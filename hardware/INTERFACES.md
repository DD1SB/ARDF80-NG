# Block interfaces — through Milestone 3

## Sheet plan for KiCad

All six native sheets exist under `hardware/kicad/`. `01_power` remains unchanged from M1. `02_antenna_rf` implements the external loop/tuning/coupling interface; `04_qsd_baseband` implements the passive QSD only. `03_vfo_clock` implements the analog VFO, buffer and Johnson divider; `05_audio` remains an empty supply/interface placeholder. No baseband amplifier or image-reject stage is fitted.

- `ardf80-ng.kicad_sch` — root hierarchy / title / inter-sheet nets
- `01_power.kicad_sch`
- `02_antenna_rf.kicad_sch`
- `03_vfo_clock.kicad_sch`
- `04_qsd_baseband.kicad_sch`
- `05_audio.kicad_sch`

## Inter-sheet nets

### Power
- USB_5V
- BATT_PROT_P
- BATT_PROT_N (system GND)
- 3V0_RX
- 3V0_A
- 3V0_CLK
- BATT_SW — switched protected battery, exported for the optional future clock-supply interface

The root connects `3V0_A` and `BATT_PROT_N` to receiver sheets, and `3V0_CLK` additionally to the implemented VFO/clock sheet. `USB_5V`, `BATT_PROT_P`, `BATT_SW`, and `3V0_RX` exports retain their explicit M1 NC markers because no receiver sheet consumes those exports yet. These markers do not disconnect the implemented power-sheet circuitry or test points.

`BATT_RAW_N` remains internal to the protection/cell wiring. `BATT_RAW_P` is the cell-side description of the same copper net as `BATT_PROT_P`; it is not a separate positive-side protection node. All system and future analog/clock grounds are `BATT_PROT_N`.

### Implemented RF / QSD connections

| Net | Source / destination | Electrical meaning |
| --- | --- | --- |
| `RF_P` | J4 pin 3 → U4 pin 7/1A | Floating W_RX start; biased near 1.5 V in QSD sheet |
| `RF_N` | J4 pin 4 → U4 pin 9/2A | Floating W_RX finish; opposing RF polarity |
| `QSD_S0` | U5 pin5 → R29/220Ω → U4 pin14; TP5 | 3.0 V CMOS select, 100 kΩ pulldown |
| `QSD_S1` | U5 pin9 → R30/220Ω → U4 pin 2; TP6 | 3.0 V CMOS select, 100 kΩ pulldown |
| `I_BB_P`, `I_BB_N` | U4/C16/C17 → TP8/TP9 and raw output ports | I+, I−; unamplified differential samples |
| `Q_BB_P`, `Q_BB_N` | U4/C18/C19 → TP10/TP11 and raw output ports | Q+, Q−; unamplified differential samples |
| `QSD_VCM` | Passive half-supply divider; TP7 | Nominal 1.5 V reference; high-Z consumers only |

`LOOP_W1_P` is internal to sheet 02: J4 pin 1 and the upper ends of C11, CT1 and R12. J4 pin 2 and their lower ends are protected system ground. W1 is external and lies across this parallel tuning/damping circuit. A six-turn W1 / one-turn W_RX is the initial coupling hypothesis; no PCB transformer is fitted.

The clock **S1,S0** progression is **00 → 01 → 11 → 10**, four equal slots. Both select signals are 50% duty at receive frequency (3.500–3.620 MHz), in quadrature. Each decoded slot is 25%; the two banks give each storage capacitor 50% total sampling duty. M3 implements the analog 14.000–14.480 MHz source and Johnson /4 divider before these ports; M2 pin/phase mapping remains unchanged. TI's input limits at this supply are VIH≥2.0 V, VIL≤0.8 V. TP5/TP6 and TP12 permit high-impedance probing. U5 now drives the selects: do not attach a competing external clock, drive an unpowered board or use 5 V logic.

Root NCs on raw outputs/reference identify absent later consumers; the QSD capacitors and test pads remain connected. Under normal clocking, outputs have approximately 1.5 V common mode. The conditional unity-coupling calculation gives approximately 413 Ω per output in differential signal mode (826 Ω per pair), and a 1.43 kHz pole with 270 nF. The floating input's common-mode impedance is higher; later inputs must have low bias current and preferably ≥1 MΩ per node, without shunts to ground. `QSD_VCM` is not a buffered rail (5 kΩ DC divider impedance). Only the selected pair charges with static controls; clocking is required for all four outputs to settle.

See [MILESTONE_2.md](../docs/MILESTONE_2.md) for pin/phase mapping and for the assumptions behind these impedance/bandwidth estimates. The first baseband amplifier will be implemented later; M2 does not perform I/Q summation or image rejection.

### Future audio reservations only
- AUDIO_SUM
- AUDIO_OUT

### Future control reservations only
- TUNE_CTRL — legacy future name only; implemented M3 uses TUNE_V internally
- ATTEN_CTRL
- SENSE_SW

## Mechanical external connections

- J_USB: USB-C charge input
- J_BATT: 1S cell / holder connection (or solder pads depending final mechanical design)
- J_LOOP: J4, external W1/W_RX and gapped shield; future W_VR contacts reserved
- J_SENSE: E-field whip connection
- J_HP: 3.5 mm stereo headphone jack, capsules intended in series where practical

M1 concrete references are **J1 = J_USB** and **J2 = J_BATT**. J1 is GCT USB4105-GF-A; J2 is JST B2B-PH-K-S (pin 1 cell positive, pin 2 raw cell negative). **M2 J4 = J_LOOP**, Harwin M20-9980446 or an equivalent ordinary 2×4/2.54 mm header. J_SENSE and J_HP remain future names only.

**J3 is DNP**, a 1×3, 2.54 mm optional future external clock-regulator connection: pin 1 `BATT_SW`, pin 2 `BATT_PROT_N`, pin 3 `3V0_CLK`. Remove R11 before supplying pin 3 from any separate regulator. No second regulator is implemented or populated.

| J4 pin | External assignment | M2 connection |
| --- | --- | --- |
| 1 / 2 | W1 start / finish | `LOOP_W1_P` / protected ground |
| 3 / 4 | W_RX start / finish | `RF_P` / `RF_N`, floating DC-biased pair |
| 5 / 6 | Reserved W_VR start / finish | NC; no V/R circuit or winding required in M2 |
| 7 | Gapped electrostatic shield | `BATT_PROT_N`, single-point connection |
| 8 | Spare | NC |

The shield MUST have a gap; never connect it into a shorted turn. Never connect shield or test ground to `BATT_RAW_N`. Mechanical frame, wire diameter, winding placement and cable geometry remain unimplemented.

## Implemented M3 clock and tuning interface

| Net / connection | Meaning |
| --- | --- |
| `VFO_3V` | Internal quiet oscillator/pot supply after R19=10 Ω; C20/C21=10 µF / 100 nF; no new regulator |
| `VFO_TANK` | Q2 collector/L1 resonator; do not connect a normal counter/probe here |
| `TUNE_V`, TP14 | Filtered analog varactor bias; nominal aligned 1.54–2.99 V; high-Z voltmeter |
| `VFO_MASTER`, TP13 | U6 → R28 / 100 Ω → both U5 clocks; nominal 0–3 V CMOS at 14.000–14.480 MHz |
| `JQ0`, `JQ1` | Internal FF Q outputs before select damping; S0/S1 respectively |
| `JQ1_N`, `JD0`, `JD1` | Internal Johnson feedback; D0=not S1, D1=S0 via 470 Ω / 10 pF hold-margin networks |
| `QSD_S0`, TP5 | R29 output; existing QSD pin 14, 3.500–3.620 MHz / 50% |
| `QSD_S1`, TP6 | R30 output; existing QSD pin 2, 3.500–3.620 MHz / 50%, quadrature |
| `BATT_PROT_N`, TP12 | Continuous protected ground for every M3 return/test |

J5 is a Harwin M20-9990346 or equivalent 1×3 / 2.54 mm header for **external RV1**. Pin 1 goes to RV1's CCW terminal 1 (`TUNE_FLOOR`), pin 2 to wiper 2 (`TUNE_WIPER`), pin 3 to CW terminal 3 (`VFO_3V`). There is **no ground pin on J5**. Use a 10 kΩ linear pot; CW raises receive frequency. RV1 is included in purchasing BOM but excluded from board, with no footprint pending mechanical design. Keep this harness at DC and away from RF/clock traces.

CT2 sets the fully-CW high endpoint; RV2 sets the fully-CCW low endpoint/span. Only these are internal alignment controls. There is no digital tuning control or additional operator knob. All U5 asynchronous controls are tied HIGH; its two clocks share TP13's master net. Use existing TP5/TP6 for S0/S1, not duplicate pads. The required progression stays **S1,S0=00→01→11→10**; absolute startup phase is arbitrary.

See [MILESTONE_3.md](../docs/MILESTONE_3.md) for supply/timing compatibility, exact U5 pinout, calculations, the single justified off-board-pot ERC warning and hardware qualification. Every later baseband/audio/sense/attenuation interface remains unimplemented.
