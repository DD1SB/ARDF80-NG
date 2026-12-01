# Milestone 3 — analog VFO and quadrature clock

This is the historical M3 snapshot at commit `8eb59b85f1c23dce3b1868545be179a92aed41f6`. Current status is [M4](MILESTONE_4.md). The M3 clock sheet and its original exports remain preserved. Run the M3-only verifier in the M3 checkout; current validation uses `scripts/verify-m4.py`. The descriptions below record the M3 implementation before the baseband/audio extension.

M3 extends M2 commit `64f0cf54fcdbe268ab597aeb1c3a8c01b214ec22`. It implements `03_vfo_clock.kicad_sch`: a 3 V common-base Colpitts VFO, analog varactor tuning, an isolated Schmitt buffer and a two-flip-flop Johnson divider connected to the existing QSD selects. The normal control is **one linear tuning potentiometer**, clockwise for increasing receive frequency. Only **CT2 and RV2** are internal frequency adjustments.

M1 power, M2 antenna/QSD sheets, the audio placeholder, the M1 custom symbol library and the empty PCB are byte-for-byte preserved. Parent changes are annotations only; existing hierarchical clock connections are reused. No attenuation, V/R, image-reject processing, baseband/audio amplifier, routing or mechanical CAD is implemented.

## Evidence and design choice

**CONFIRMED:** component pinouts/recommended supply ranges, deterministic calculations given their inputs, the Johnson progression from every binary startup state, KiCad-exported connectivity and footprint pin coverage.

**DESIGN ASSUMPTION:** MACOM's *typical* low-voltage capacitance curve, its assumed ±10% scaling below 3 V, effective parasitics of 12–20 pF, tank RF loss, and the current allowance. These are not measurements or guaranteed manufacturer limits.

**TO BE VERIFIED ON HARDWARE:** oscillator startup, actual large-signal varactor behaviour, buffer margin, tuning range after alignment, warm-up/environmental drift, supply pulling, current and clock interference. Neither the LC calculation nor the limited transient simulation qualifies these quantities for production.

The [Nexperia 74HCU04](https://assets.nexperia.com/documents/data-sheet/74HCU04.pdf) is current and supports 2–6 V. Its analog oscillator guidance gives typical characteristics, without a minimum loop-gain/startup specification for this 3 V/14 MHz LC use. This does not establish that an HCU04 oscillator cannot work. A single **BC847B common-base Colpitts** was selected because it provides explicit DC bias, ordinary components, a reviewable transistor model and low oscillator current without loading the tank with the divider. No specialist oscillator IC is needed.

Q2 base is biased through R20/R21=22 kΩ and RF grounded by C22=100 nF. R22=1 kΩ sets emitter bias. L1 supplies collector DC and resonates with the feedback/tuning capacitances. C23 connects collector to emitter; C24 connects emitter to ground. CT2 and the capacitively coupled varactor branch are parallel tank loads. This is an analog LC oscillator, not a crystal oscillator, PLL or digital tuning system.

## Parts, availability and footprints

Manufacturer documents and distributor listings were reviewed on 2026-10-08. Availability is a snapshot, not a promise of perpetual stock. Exact purchasing fields are exported in [BOM_M3.csv](../hardware/BOM_M3.csv); unknown supplier codes are left blank.

| Ref | Selected part / status | Package and KiCad footprint |
| --- | --- | --- |
| Q2 | Nexperia **BC847B,215**, Production | SOT-23; `Package_TO_SOT_SMD:SOT-23`; 1=B, 2=E, 3=C |
| D3 | MACOM **MAVR-000405-0287FT**, current catalogue, distributor ACTIVE | Dual common-cathode varactor, SOT-23; same standard footprint; anodes 1/2, cathode 3 |
| L1 | Coilcraft **1008CS-182XGRC**, current catalogue, 1.8 µH ±2% | Ceramic-core 1008CS; `ARDF80:L_Coilcraft_1008CS` |
| U6 | Nexperia **74LVC1G14GV,125**, Active | SC-74A/SOT753; `Package_TO_SOT_SMD:SOT-23-5` |
| U5 | Nexperia **74LVC74AD,118**, Active | SO14/SOT108-1; `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` |
| CT2 | Vishay **BFC280832659**, current catalogue, 5.5–65 pF | PP film; existing `ARDF80:C_Trimmer_Vishay_BFC280832659` |
| RV1 | Bourns **PTV09A-4020U-B103**, 10 kΩ linear | External control, excluded from board; no PCB footprint; connected through J5 |
| RV2 | Bourns **3296W-1-203LF**, 20 kΩ span trimmer | `Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical` |
| J5 | Harwin **M20-9990346**, 1×3 header | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` |
| C23/C24/C25/C26 | KEMET **C0805C270G5GACTU / C0805C221G5GACTU / C0805C101G5GACTU / C0805C220G5GACTU** | 27/220/100/22 pF C0G, 2%, 50 V; `Capacitor_SMD:C_0805_2012Metric` |
| C27/C32/C33 | KEMET **C0805C100G5GACTU** | 10 pF C0G, 2%, 50 V; same 0805 footprint |
| R19–R34 | Yageo RC0805, exact MPNs in BOM | 1%, 0.125 W; `Resistor_SMD:R_0805_2012Metric` |
| C20–22/C28–31/C34 | Murata/KEMET, exact MPNs in BOM | 10 µF/100 nF/1 µF supply/bias capacitors, X5R/X7R; standard 0805 |
| TP13/TP14 | Bare master-clock / tuning-voltage pads | `TestPoint:TestPoint_Pad_D2.0mm`; no purchased component |

[D3 manufacturer information](https://www.macom.com/products/product-detail/MAVR-000405-0287FT), [DigiKey](https://www.digikey.com/en/products/detail/macom-technology-solutions/MAVR-000405-0287FT/12631146) and [Mouser](https://www.mouser.com/ProductDetail/MACOM/MAVR-000405-0287FT?qs=sPbYRqrBIVmAHkGDU6UGEA%3D%3D) provide normal procurement routes: DigiKey **1465-MAVR-000405-0287FTCT-ND**, Mouser **937-MAVR0004050287FT**, LCSC **C3272764**. This avoids the obsolete BB629 and recently discontinued Skyworks SMV123x/SMV1405 families. D3 substitution requires rechecking the **dual pinout, low-voltage C/V curve, RF loss and alignment envelope**; a generic single varactor is not interchangeable.

L1 is available through [Coilcraft](https://www.coilcraft.com/en-us/products/rf/ceramic-core-chip-inductors/1008-%282520%29/1008cs/1008cs-182/), DigiKey and Mouser (**994-1008CS-182XGRC**). The [manufacturer drawing 101-1](https://www.coilcraft.com/getmedia/9b59774c-05d4-40c5-99c9-417bb8e881ea/1008cs.pdf) specifies a 2.92×2.79 mm maximum body and lands 2.54×1.02 mm with a 1.27 mm inside gap. The local footprint rotates that drawing 90°, uses pad centres ±1.145 mm and rounded corners. The generic installed 2520 footprint has different geometry. SRF≥160 MHz and Q≥28 **at 50 MHz** are confirmed; Q at 14 MHz is not guaranteed by that limit. The simulations assume 5/15 Ω RF loss (approximately Q=33/11 at 14.5 MHz), rather than using DCR as RF loss.

The standard dual common-cathode diode symbol correctly represents D3 connectivity; its value/notes identify varactor use. `ARDF80_M3:74LVC74AD` preserves standard KiCad 74HC74 geometry/pins but assigns the exact LVC part and SO14 filter. The installed HC74 symbol allows only DIP in its footprint filter. A separate M3 library avoids altering M1's FS8205A library; no pin or ERC rule is changed to conceal an error.

## Resonance and tuning calculation

**CONFIRMED arithmetic:** `C_total[pF] = 10^6 / ((2π f[MHz])² L[µH])`, with **L1=1.8 µH**.

| Master frequency | Receive frequency, /4 | Required effective tank C |
| --- | --- | ---: |
| 14.000 MHz | 3.500 MHz | **71.7979 pF** |
| 14.240 MHz | 3.560 MHz | **69.3981 pF** |
| 14.480 MHz | 3.620 MHz | **67.1167 pF** |

The required change is **4.6812 pF**. C23=27 pF and C24=220 pF give a first-order series feedback capacitance **24.0486 pF**. The active transistor changes the exact resonance; its effect is included in an assumed effective parasitic term for endpoint arithmetic, and treated explicitly in the separate transient model.

The [MACOM series datasheet, V6](https://cdn.macom.com/datasheets/MAVR-000400%20Series.pdf) specifies **22 pF ±10% per junction at 4 V**, Q≥175 at 4 V/50 MHz and a 30 V maximum reverse rating. Its **typical**, per-junction table gives 47.47/36.55/28.57 pF at 1/2/3 V. The advertised 3–8 V linear region is **not** used here. `calculate-m3.py` interpolates the table below 3 V; no guaranteed low-voltage C/V tolerance is claimed.

The common cathode is fed through R24=100 kΩ. One anode is grounded; the other has R23=100 kΩ DC return and connects to the collector through **C25=100 pF C0G**. The two junctions are in RF series: `C_pair=C_junction/2`, then `C_tune=C25*C_pair/(C25+C_pair)`. **Do not bypass the shared cathode at RF**: doing so changes the topology to one diode. C34 bypasses the upstream DC tuning feed instead. C25 prevents the collector's DC voltage from forward biasing D3. Positive bias reverses both junctions; large-signal RF excursions must also be checked.

The nominal arithmetic model uses **18 pF effective parasitics**, including buffer loading, transistor capacitances and PCB strays. At an assumed **2.99 V quiet rail**, CT2 aligns at **12.538 pF**, RV2 at approximately **5.914 kΩ**, and the knob bias covers **1.5395–2.990 V**. Per-junction C changes **41.5785→28.6498 pF**; the effective tuning branch changes **17.2112→12.5300 pF**, producing **14.000–14.480 MHz**, or **3.500–3.620 MHz** receive.

RV1's pin 3/CW connects to `VFO_3V`; pin 1/CCW connects through R33=4.7 kΩ and RV2=0–20 kΩ to ground. Pin 2 is the wiper. J5 pins 1/2/3 mirror those assignments; **there is no ground contact on J5**. RV2 wiper/pin 2 is strapped to grounded pin 3. Increasing RV2 raises the bottom-end voltage and narrows the span, while the ideal high-end voltage stays constant. This makes the two adjustments largely independent. Mechanical knob mounting is deferred.

With R34=10 kΩ and C34=1 µF, the tuning filter has a 15.9 Hz unloaded pole; pot source resistance makes it somewhat lower. R24 then feeds the essentially unloaded diode DC bias. This reduces wiper/contact noise without affecting normal knob operation. Diode leakage and U6 input leakage/bias are hardware checks.

| CW fraction | Nominal tuning voltage | Calculated receive frequency |
| --- | ---: | ---: |
| 0 | 1.540 V | 3.500000 MHz |
| 0.25 | 1.902 V | 3.534120 MHz |
| 0.50 | 2.265 V | 3.563136 MHz |
| 0.75 | 2.627 V | 3.590875 MHz |
| 1 | 2.990 V | 3.620000 MHz |

The sampled law is monotonic; maximum deviation from a straight frequency-versus-angle line is approximately **4.75 kHz receive**, under 4% of the 120 kHz span. This is an intuitive single-knob control, not a calibrated frequency scale.

**DESIGN ASSUMPTION tolerance audit:** 2,048 combinations include L ±2%, C23/C24/C25 ±2%, diode curve scaled ±10%, effective parasitics 12–20 pF, quiet rail 2.94–3.04 V, knob track ±20%, R33 ±1%, span pot ±10%, and 0/500 Ω endpoint residual resistance. All are alignable without component selection in this model: required CT2 **7.151–21.650 pF**, RV2 **0.491–10.273 kΩ**, low-end bias **1.274–1.685 V**. The actual diode's below-3 V curve and active/parasitic loading can fall outside these assumed bounds; qualification of the first build is required before asserting reproduction without selection. CT2's 5.5–65 pF part reuses the stocked M2 part and footprint, with ample centre adjustment.

## Alignment

Use a charged cell, USB disconnected, and a high-impedance counter/probe at **TP13**. Allow initial warm-up. Leave the sensitive tank unprobed.

1. Put RV1 fully clockwise. Adjust **CT2** for **14.480 MHz** at TP13 (3.620 MHz at S0/S1).
2. Put RV1 fully counterclockwise. Adjust **RV2** for **14.000 MHz** (3.500 MHz receive). Increasing RV2 raises this endpoint.
3. Recheck both ends and midpoint; repeat the two endpoint adjustments if pot residual resistance produces interaction. No other frequency adjustments or selected components are required within the stated model.

CT2 has 180° travel and a ten-adjustment-cycle limit per [Vishay](https://www.vishay.com/docs/28528/bfc2808-10mm.pdf); use a suitable insulated tool and avoid repeated laboratory trimming. RV2 is an internal multi-turn setting, not a second user control. A failure to reach either endpoint or to maintain reliable clocking is a hardware qualification failure to investigate, not permission to advance to later stages.

## Buffer, divider and QSD relationship

U6 is an AC-coupled [74LVC1G14 Schmitt inverter](https://assets.nexperia.com/documents/data-sheet/74LVC1G14.pdf). C26=22 pF limits tank loading; R25=470 Ω isolates/damps the input. R26=130 kΩ/R27=100 kΩ bias the input at approximately **1.304 V**. C27=10 pF plus typical 5 pF input capacitance gives an approximate 0.59 capacitive division; R25 reduces it further. The bias puts the sine excursion across the Schmitt threshold window. Input slow transitions are permitted; their **additional supply current is not the static ICC specification**.

U6 outputs approximately **0–3 V CMOS**, through R28=100 Ω to `VFO_MASTER`, TP13 and both U5 clocks. Only these clocks and the test pad load the master. Schmitt hysteresis provides clean logic transitions without making the resonator supply the QSD load. The buffer input remains between about 0.034 and 2.80 V in the tested transient cases, crossing the 3 V threshold limits VT+≤1.71 V and VT−≥0.88 V. This is model evidence, not a guaranteed amplitude.

[74LVC74A](https://assets.nexperia.com/documents/data-sheet/74LVC74A.pdf) supports **1.65–3.6 V**, and U6 supports **1.65–5.5 V**. Both fit M1's regulated **2.955–3.045 V** allowance. VIH≥2.0 V/VIL≤0.8 V for the divider and M2 QSD are compatible with these lightly loaded 3 V outputs. QSD pulldowns draw approximately 30 µA high, giving only 6.6 mV drop in a 220 Ω output resistor. The LDO must remain in regulation; no full-depleted-cell operation is claimed.

U5 is wired as a Johnson ring, on the **same rising master edge**:

- FF A: pin 5/Q → internal `JQ0`/S0; pin 2/D ← FF B pin 8/Q-bar through R31/C32.
- FF B: pin 9/Q → internal `JQ1`/S1; pin 12/D ← FF A pin 5/Q through R32/C33.
- Clocks: pins 3 and 11, `VFO_MASTER`.
- All asynchronous active-low set/reset pins **1/4/10/13 tied directly HIGH**. Unused FF A Q-bar/pin 6 has NC; power is pin 14, ground pin 7.

The recurrence is **S0(next)=¬S1; S1(next)=S0**:

| Current S1 S0 | Next S1 S0 | Existing M2 sample slot |
| --- | --- | --- |
| 00 | 01 | RF_P→I+, RF_N→I− |
| 01 | 11 | RF_P→Q+, RF_N→Q− |
| 11 | 10 | RF_P→I−, RF_N→I+ |
| 10 | 00 | RF_P→Q−, RF_N→Q+ |

All four binary startup states are in the same cycle. No particular absolute starting phase is required, so no startup reset/RC power-on circuit is fitted. Analog power-up can be metastable initially; valid clock edges must resolve it in hardware. There is no invalid persistent binary state. A stopped VFO leaves static selects; R17/R18 remain the unchanged M2 pulldowns.

The 14.000–14.480 MHz master period is **71.429–69.061 ns**. Each decoded state occupies one master period, **25% of a receive period**; S0 and S1 each run at **3.500–3.620 MHz, 50% duty, quadrature**. Because M2 uses opposing banks, **each existing storage capacitor is driven for two slots, 50% total**, as documented in M2. M3 preserves that wiring and order.

Timing has ample setup margin: even the conservative lower-voltage table values (8.5 ns propagation, 2.5 ns setup, and approximately 21.31 ns feedback RC settling allowance including an assumed 10 pF input/trace allowance) fit within 69.061 ns. The 2.3–2.7 V table guarantees fmax≥100 MHz over −40..125 °C; at 2.7 V and 3.0–3.6 V it is ≥120 MHz. Using lower-voltage values for the small 2.955 V rail corner is a conservative engineering assumption, not an invented interpolation guarantee. Master pulse widths must exceed 4.5 ns; a buffered sine supplies roughly half-period pulses, with duty/startup verified on hardware.

R31/R32=470 Ω and **C32/C33=10 pF** provide explicit feedback hold margin: minimum R/C gives approximately **1.28 ns additional delay before leaving a valid input level**, beyond the ≥1 ns clock-to-Q minimum. This covers the 1–1.5 ns hold requirement with short matched common-clock branches. These two small RCs are not another timing generator. Feedback is taken **before** R29/R30=220 Ω, which damp QSD select edges; U4 and long clock stubs cannot pull the Johnson feedback directly. Keep common-clock skew small; the modeled allowance is not a substitute for later layout review.

Existing **TP5=S0, TP6=S1, TP12=protected ground** complete the output test interface; no duplicate select pads are needed. Do not drive those pads from an external clock while U5 is driving them, or apply 5 V / drive an unpowered board.

## Supply, current and later placement

R11/C10 remain the M1 clock-rail boundary. U5/U6 run from `3V0_CLK`, each with **100 nF + 1 µF local bypass**. R19=10 Ω and C20/C21=10 µF+100 nF isolate the oscillator/tuning rail; approximately 1 mA oscillator-plus-pot demand gives about 10 mV drop. C22 RF grounds the base; C34 filters tuning DC. There is **one primary LDO**, with no changes to charger/protection/analog distribution. The unused `3V0_A` clock-sheet port remains explicitly NC.

**DESIGN ASSUMPTION current:** allow **5–10 mA additional M3 current**, approximately 15–30 mW at 3 V, excluding M1/M2 loads. Typical power-capacitance arithmetic gives about 0.67 mA U6 internal + 0.52 mA master load + 1.66 mA U5 internal + 0.43 mA select/feedback loads. Add roughly 1.0 mA modeled oscillator demand, 0.15 mA pot, input bias and several mA allowance for U6 sine-drive crossover current. This is not a measured current or maximum rating. Verify receive current and LDO dropout in the complete later receiver.

For the future PCB: keep L1/Q2/C23/C24/CT2/D3 compact and mechanically stable; place C22 at Q2. Place C26/R25/U6 at the oscillator boundary, followed by a compact U5/common-clock branch. Put feedback caps at D pins and bypass caps directly across each IC's supply/ground. Place series damping at driving outputs. Keep master/select traces and digital return loops away from J4, W1/CT1 and RF_P/N. Use continuous protected RF ground with short local returns, without forcing clock currents through the tuned-input area. Keep the pot harness to DC nets only. No shield can, second regulator or PCB copper is implemented.

## Drift and practical limits

C0G/NP0 fixed tank capacitors have the usual ±30 ppm/°C dielectric coefficient; feedback and blocking capacitances are intentionally not X7R. L1's specified coefficient is **+25..+125 ppm/°C**. CT2's PP part specifies **−200±500 ppm/°C**; it is not C0G. At the nominal high endpoint CT2 represents about 18.7% of effective C, so its contribution is roughly −131..+56 ppm/°C to tank C. Inductor plus trimmer and fixed-cap contributions alone can therefore amount to a few hundred hertz/°C at receive frequency. This partial estimate is **not a full-circuit drift bound** and excludes the varactor, transistor and parasitics.

The varactor branch's temperature behaviour below 3 V is not guaranteed in the chosen data. Its RF-swing-dependent capacitance and transistor junction capacitances can cause drift/pulling. Keep oscillator dissipation low and separate the resonator from U5/U6 heating; avoid hand pressure and moving the tank after alignment. Voltage-controlled tuning gives approximately **82–91 kHz receive per tuning volt** at the nominal endpoints, so a 10 mV tuning change alone means roughly 0.8–0.9 kHz receive shift. Initial LDO tolerance is removed by alignment; supply/temperature variation after alignment is not. R19 limits digital supply transients but is not a precision tuning reference.

**TO BE VERIFIED ON HARDWARE:** cold start, several-minute warm-up, outdoor temperature changes, handling and battery-voltage sweep. The practical acceptance goal is useful Foxoring operation without continuous retuning after warm-up. That goal cannot yet be asserted from an ideal LC equation or this unbuilt circuit. There is no guaranteed drift, sensitivity, noise figure or image-rejection claim; later qualification may justify ordinary passive-value compensation, within a separately authorized task.

## Reproducible validation and remaining questions

```sh
python3 scripts/calculate-m3.py
python3 scripts/simulate-m3.py
python3 scripts/verify-m3.py
```

Normal outputs go to ignored `build/m3/`. The complete BOM contains 91 purchasing rows (90 default-fitted, including external RV1; J3 remains DNP). Fourteen test pads are excluded from purchasing. The preserved [M3 exports](validation/m3/) include ERC JSON/report, complete BOM, XML netlist, six-page schematic PDF, calculation JSON, summary and the transient summary. The attributed BJT model and simulation script are in `scripts/`; generated SPICE netlists/logs are reproducible scratch outputs rather than committed junk. Historical M1/M2 verifiers/exports remain for their respective checkouts.

- **Native load:** KiCad 10.0.6 Schematic Editor opened the project and displayed the complete six-sheet hierarchy without parse/missing-library dialogs. Root and M3 PDF pages were visually reviewed. Native footprint pad coverage includes NC pins and all U5 units. KiCad’s PCB parser loaded the unchanged empty board and both local footprints. The headless pcbnew module emits three PROPERTY_ENUM initialization diagnostics even on import without any project; these were reproduced independently and are not native-file or ERC failures.
- **ERC, all checks enabled:** **0 errors, 1 intentional warning, 0 exclusions, 0 disabled checks**. The sole warning is `footprint_filter` on **RV1**: its empty footprint does not match the standard `Potentiometer*` filter. RV1 is explicitly **excluded from board**, appears in the purchasing BOM, and is wired off-board through J5. No speculative mechanical/PCB assignment is appropriate yet. The warning is retained and checked by exact identity; no ERC suppression is used.
- **Connectivity:** every M1/M2 pin/value/footprint/datasheet is audited against the M2 export; RF/raw-IQ/bias nets remain unloaded. Every M3 tank/bias/control/feedback/select net is checked, including nonfloating asynchronous inputs and the unchanged QSD mapping.
- **Calculation:** required L/C, endpoints, tuning law, all four Johnson startup cycles and 2,048 conditional tolerance corners reproduce the stated results.
- **Limited ngspice42 transient:** the typical BJT plus constant junction-capacitance model starts from a 1 mV perturbation. After a 3 ms transient for nominal supply/base RC settling, two simulated alignment settings give CT2≈**13.572 pF**, low bias≈**1.465 V**, **14.00025 / 14.47974 MHz**. Its active phase/loading model differs from the simplified 18 pF arithmetic assumption; both settings fit the provided controls. Nine cases include 5/15/25 Ω loss, gain parameter 200/280/450 and 2.955 V rail. All cross the selected Schmitt limits and retain positive reverse bias in this limited model. Changed-loss cases shift frequency and require realignment. No nonlinear diode or switching-kickback model is present; these cases do not guarantee manufacture or thermal behaviour.
- **Integrity/scope:** all five reference paths/hashes match the unchanged snapshot. Power, antenna, QSD, audio placeholder, M1 library and empty PCB hashes match M2. No later receiver stage is present.

Remaining technical questions are hardware qualification of startup over part/temperature variation, actual diode C/V/RF swing, two-control alignment across real assemblies, warm-up/field stability, buffer duty/current and antenna feedthrough. M1 protection/NTC and M2 loop/coupling questions remain unchanged. There is no unresolved schematic error or unimplemented M3 interface. Milestone 4 has not been started.
