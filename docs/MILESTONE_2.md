# Milestone 2 — tuned loop input and passive QSD

This is the historical M2 snapshot at commit `64f0cf54fcdbe268ab597aeb1c3a8c01b214ec22`. Current status is [M4](MILESTONE_4.md). M2's antenna sheet and original exports remain preserved; M4 extends sheet 04 with attenuation and high-impedance amplification while preserving the QSD core values and sampling assignments. Run the M2-only verifier in the M2 checkout; current validation uses `scripts/verify-m4.py`. The descriptions below record the M2 implementation before those extensions.

M2 extends the native KiCad 10 hierarchy from M1 commit `6a132f63f9169e2ac0268d6b2c563db728a3fbe7`. It implements the antenna connector, parallel resonance and fixed loading network in `02_antenna_rf.kicad_sch`, and the double-balanced QSD in `04_qsd_baseband.kicad_sch`. It ends at **raw differential I/Q**, before any amplification or image-reject processing. The clock sheet exposes connections only. Power, the M1 FS8205A library and the empty PCB are byte-for-byte unchanged.

The DF1FO Spätzle remains the immediate architectural reference. Its supplied document attributes roughly 4 dB of its sensitivity deficit to antenna size, 3 dB to image-sideband noise, and the remainder to AF bandwidth. A larger magnetic loop and quadrature detection provide the architecture for addressing the first two losses. **M2 does not yet reject an image sideband and establishes no sensitivity improvement.** The later phase-combination stage remains necessary. No FJRX85 feature set is reproduced.

## Evidence classifications

- **CONFIRMED:** manufacturer supply limits, pinout, connector/trimmer dimensions, exported connectivity and deterministic arithmetic *given the stated inputs*.
- **DESIGN ASSUMPTION:** 22.5 µH nominal loop inductance (starting range 20–25 µH), unloaded Q=150, six main turns, one RX turn, 2–8 pF additional capacitance, and the ideal coupling/resistive-source model below.
- **TO BE VERIFIED ON HARDWARE:** actual L, Q, shield capacitance/loss, mutual coupling, QSD loading, useful bandwidth, switch artifacts, matching and sampled-output balance. None is a measurement in this report.

## Antenna interface and resonance

J4 is an ordinary 2×4, 2.54 mm header, **Harwin M20-9980446**. No antenna frame, cable length, mounting or winding geometry is fixed by its PCB footprint. The external construction hypothesis is an approximately 220 mm air-core loop, W1 approximately six turns, W_RX a separate floating one-turn winding. There is no additional ferrite core or PCB transformer.

| J4 pin | Assignment | Implemented PCB connection |
| --- | --- | --- |
| 1 | W1 start | `LOOP_W1_P`, C11/CT1/R12 upper ends |
| 2 | W1 finish | `BATT_PROT_N`, C11/CT1/R12 returns |
| 3 | W_RX start | `RF_P`, U4 1A/pin 7 |
| 4 | W_RX finish | `RF_N`, U4 2A/pin 9 |
| 5, 6 | Future W_VR start/finish | Explicit NC; leave open in M2 |
| 7 | Electrostatic shield | Protected system ground only |
| 8 | Spare | Explicit NC; leave open |

The copper electrostatic shield **must contain a deliberate gap and must never form a shorted turn**. Connect it to pin 7 at one point. Do not connect it to raw battery negative. The future W_VR winding and its orientation remain reservations; no V/R electronics or electric antenna is fitted. Reversing W_RX reverses both differential signal polarities; a final winding orientation must be documented with later sense circuitry.

**CONFIRMED calculation:** `C_total = 1 / ((2πf)² L)`. C_total includes fixed C, trimmer, winding self-capacitance, shield, connector and PCB parasitics.

| Assumed L | C at 3.500 MHz | C at 3.560 MHz | C at 3.620 MHz |
| --- | ---: | ---: | ---: |
| 18 µH, tolerance corner | 114.88 pF | 111.04 pF | 107.39 pF |
| 20 µH | 103.39 pF | 99.93 pF | 96.65 pF |
| **22.5 µH nominal** | **91.90 pF** | **88.83 pF** | **85.91 pF** |
| 25 µH | 82.71 pF | 79.95 pF | 77.32 pF |
| 27 µH, tolerance corner | 76.58 pF | 74.02 pF | 71.59 pF |

Fit **C11=56 pF, C0G/NP0, 2%, 50 V**, KEMET C0805C560G5GACTU, plus **CT1=5.5–65 pF**, Vishay BFC280832659. The earlier 68 pF fixed hypothesis leaves less adjustment margin for the upper L/parasitic corner. With nominal 5 pF stray capacitance, total C is **66.5–126 pF**, giving **2.989–4.115 MHz** at 22.5 µH. This is an alignment range; the required receive band remains 3.500–3.620 MHz.

Including C11 ±2% and the **assumed** 2–8 pF stray bounds, every tolerance combination can cover at least **70.62–121.88 pF**. That interval covers both band edges for 18–27 µH. It is not a guarantee about the unbuilt shielded loop: self-capacitance may exceed this allowance. If measured parameters fall outside it, replace C11 with an ordinary adjacent C0G value, such as 39/47/68 pF, and realign; no capacitor bank or PCB change is needed.

CT1 is a polypropylene film alignment part, with top adjustment and limited adjustment life. Respect its 180° travel and manufacturer limit of ten adjustment cycles. The [Vishay drawing and specifications](https://www.vishay.com/docs/28528/bfc2808-10mm.pdf) define the project footprint: 5×10 mm pattern, 1.3 mm drills, pad 1 stator at (0,5), two pad 2 rotor contacts at (−5,0)/(5,0), both grounded. No matching standard footprint was installed. This part is stocked through multiple distributors; recorded IDs include DigiKey BC2772-ND, Mouser 594-2222-808-32659 and LCSC C3273327.

Align the completed loop near 3.56 MHz with the normal RX connection attached. CT1 is a construction control, not the eventual user frequency control. M2 itself has no oscillator.

## Passive coupling and loading

**DESIGN ASSUMPTION:** W1:W_RX=6:1; unity coupling is the reference calculation, not a measured coupling coefficient. The voltage steps down 6:1 and impedance 36:1. Separate magnetic coupling also keeps the grounded resonant winding separate from the floating, DC-biased detector input. The winding is the transformer; its core material is air.

At 3.56 MHz and 22.5 µH, `X_L=503.28 Ω`. For assumed unloaded Q=150, the equivalent parallel loss resistance is `R_p≈Q X_L=75.49 kΩ`. Fit **R12=18 kΩ** across W1 to provide a simple, repeatable loading baseline:

```text
R_primary = 75.49k || 18k = 14.534 kΩ
Q_before_QSD = 14.534k / 503.28 = 28.88
RF bandwidth before additional QSD loading ≈ 3.56MHz / 28.88 = 123.27 kHz
R_RX_source ≈ (R_primary / 36) || 200k = 402.92 Ω differential
```

The 200 kΩ term is R15+R16, which bias the floating RX winding. This is deliberately not a 50 Ω termination. R12 trades resonant voltage enhancement for a band-wide alignment setting and tolerance to unknown detector loading. It is a **fixed damping resistor**, not the deferred attenuation system. For Q=100–250, the same pre-detector calculation gives Q≈26.3–31.3; the response is broad enough for a sensible first build, with edge loss still requiring measurement.

The QSD has a **commutated, frequency-dependent input impedance**, not an intrinsic fixed resistor. Its four capacitors are nearly open at DC/baseband with high-Z outputs, but switching still draws RF current. `scripts/calculate-m2.py` solves an ideal two-bank commutator with a **broadband resistive 402.92 Ω Thevenin source**, two assumed 5 Ω switches and 270 nF capacitors. Its carrier-frequency fundamental input estimate is **approximately 1.78 kΩ**, almost real. Reflecting that *conditional* load through 6:1 gives approximately 64 kΩ at W1; combined with loss/R12, Q≈23.5 and bandwidth≈151 kHz.

These numbers are useful loading estimates, **not a full simulation of the resonant antenna**. The model omits harmonic source impedances, leakage inductance, shield loss, switch parasitics, charge injection and clock-transition overlap. It cannot establish actual input resistance or optimum matching. R12 defines a conservative broad response even when those estimates change; no conjugate power match or noise optimum is claimed.

For non-unity coupling, the first-order source resistance is approximately `k² R_primary / 36`, and received voltage also decreases with k. The script's k=0.6/0.8/1 assumption sweep gives nominal baseband poles about **3.80/2.20/1.43 kHz**. This variation is a reason to measure the first loop, not add another transformer now.

Use one RX turn for the default build. The same two header contacts permit a **two-turn alternative** if measurements justify it; its ideal transformed source resistance increases approximately fourfold, so 270 nF would narrow the pole to about 0.36 kHz. Approximately 68 nF in all four positions would restore the original RC scale. This is a documented winding/substitution option, not another fitted configuration. R12 can likewise be substituted after measuring bandwidth. Keep the initial build at the documented single population.

## QSD switch and sampling sequence

**CONFIRMED:** [TI SN74CBTLV3253 datasheet](https://www.ti.com/lit/ds/symlink/sn74cbtlv3253.pdf) specifies a **2.3–3.6 V** recommended supply range. M1's regulated **3.0 V**, including its stated ±1.5% regulation allowance (2.955–3.045 V), is compatible. The [TI product page](https://www.ti.com/product/SN74CBTLV3253) lists it ACTIVE. Below 2.3 V operation is not guaranteed; the M1 regulator must remain in its valid receive operating range. No claim is made for operation throughout battery depletion.

Fit **SN74CBTLV3253D**, SOIC-16, or DR packaging of the same part. The standard `Analog_Switch:SN74CBT3253` symbol supplies the identical pin geometry; Value, MPN, datasheet and notes explicitly specify the **CBTLV** device. A plain 5 V CBT3253 is not an acceptable substitution. VCC/pin 16 uses `3V0_A`; GND/pin 8 and both active-low enables/pins 1 and 15 use protected ground.

Both poles receive opposite ends of W_RX. Their throws share four capacitors with opposite polarity. The required **S1,S0** sequence is **00 → 01 → 11 → 10 → 00**, with four equal intervals. Only one select bit changes at each transition. The wiring deliberately maps B4 before B3 for this Gray sequence:

| Phase slot | S1 S0 | RF_P, bank 1 | RF_N, bank 2 |
| --- | --- | --- | --- |
| 0° | 00 | 1B1/pin 6 → I+ | 2B1/pin 10 → I− |
| 90° | 01 | 1B2/pin 5 → Q+ | 2B2/pin 11 → Q− |
| 180° | 11 | 1B4/pin 3 → I− | 2B4/pin 13 → I+ |
| 270° | 10 | 1B3/pin 4 → Q− | 2B3/pin 12 → Q+ |

Each decoded slot lasts 25% of a receive-frequency period; each capacitor is connected for two slots, **50% total**, because both banks operate together. This is the double-balanced extension described by [Dan Tayloe](https://www.norcalqrp.org/files/Tayloe_mixer_x3a.pdf). Opposing samples naturally provide the raw differential channels.

`QSD_S0` connects pin 14/TP5; `QSD_S1` connects pin 2/TP6. Each future select waveform is 50% duty at **3.500–3.620 MHz**, with quadrature phase. A future 14.000–14.480 MHz source/divider will generate them, but neither exists here. The interface requires 3.0 V CMOS levels: at this supply, TI specifies VIH≥2.0 V and VIL≤0.8 V. Do not apply 5 V logic or drive an unpowered receiver. R17/R18=100 kΩ hold 00 when no clock is connected. The empty clock sheet's NC markers identify the absent source, not an absent connection to U4. External stimulus may be applied at TP5/TP6 for first tests; no special clock connector/test platform is fitted.

## Sampling capacitors and raw outputs

Fit **C16–C19=270 nF**, KEMET C0805C274K5RACTU, **0805, 50 V, X7R, 10%**, all the same part/lot. These are integration/storage capacitors, not frequency-critical RF tuning capacitors. Their approximately 1.5 V DC bias is small relative to rating, but effective capacitance, tolerance and channel matching still require verification. Substitute all four together with 220/330/470 nF if needed; no jumper bank is implemented. C0G is required for C11, not for these large values. See [KEMET X7R](https://content.kemet.com/datasheets/KEM_C1002_X7R_SMD.pdf) and [C0G](https://content.kemet.com/datasheets/KEM_C1003_C0G_SMD.pdf) specifications.

For a balanced source, each selected capacitor sees roughly half the differential source resistance plus one switch. Its 50% duty doubles that resistance:

```text
R_BB_per_node ≈ (R_RX_source/2 + R_on) / 0.5
              = R_RX_source + 2 R_on ≈ 412.92 Ω
f_pole ≈ 1 / (2π R_BB C) = 1.428 kHz for 270 nF
```

**DESIGN ASSUMPTION:** R_on=5 Ω is a model input, not a guaranteed resistance at the 1.5 V bias point. The script also evaluates 10/15 Ω assumptions, giving approximately 1.394/1.362 kHz. Do not apply a single-bank 25%-duty formula to this two-bank circuit. The equivalent differential source resistance is approximately **826 Ω**, with differential capacitance C/2; it gives the same pole. Antenna impedance and coupling, rather than R_on, dominate this estimate.

| Four fitted capacitor values | Conditional pole, k=1 |
| --- | ---: |
| 220 nF | 1.752 kHz |
| **270 nF default** | **1.428 kHz** |
| 330 nF | 1.168 kHz |
| 470 nF | 0.820 kHz |

The intended useful raw bandwidth is low kHz, with a natural first-order sampling roll-off. This is not the final AF bandwidth or filter. Capacitance tolerance and actual coupling change it. Both RF sidebands still produce baseband here.

R13/R14=10 kΩ derive passive **QSD_VCM≈1.5 V**, bypassed by C12=10 µF/C13=100 nF. R15/R16=100 kΩ bias the RX pair to it. Under normal sequential clocking the four outputs settle around this common mode. Without clocking, only the selected pair charges; the other capacitors can retain charge, so the static M2 schematic alone is not a functioning receiver.

| Raw interface | Sampling capacitor | Test pad | U4 pins |
| --- | --- | --- | --- |
| `I_BB_P` / I+ | C16 | TP8 | 6, 13 |
| `I_BB_N` / I− | C17 | TP9 | 3, 10 |
| `Q_BB_P` / Q+ | C18 | TP10 | 5, 12 |
| `Q_BB_N` / Q− | C19 | TP11 | 4, 11 |
| `QSD_VCM` | C12/C13 | TP7 | Bias reference, not a buffered supply |
| `BATT_PROT_N` | — | TP12 | Local test return |

The approximately 413 Ω per-node figure describes the differential signal half-circuit, not the common-mode source impedance of the floating winding. Use a later differential first amplifier with **preferably at least 1 MΩ per input**, low input bias current, and input common-mode range including approximately 1.5 V at 3.0 V supply. Avoid added shunts to ground or long output wires; use high-Z probes. The reference's DC Thevenin resistance is 5 kΩ, so later circuitry must not draw appreciable current from it. No amplifier is fitted in M2. Root NC markers intentionally leave raw outputs/reference unconsumed for the later implementation; they do not disconnect the test pads or capacitors.

## Power, EMC and assembly

M1's charger, protection, switch, LDO and distribution links are unchanged. U4 receives analog power through R10. **C14=100 nF plus C15=1 µF** provide local bypassing. #FLG06 declares that physically supplied rail for ERC after the passive distribution link; it adds no electrical function and does not waive a check.

Future placement/routing must keep U4 close to W_RX termination, and C16–C19 immediately adjacent to its switch pins. Keep commutating-current paths and bypass returns very short. Route S0/S1 together away from J4, W1 and CT1, with no large clock current loops near the antenna. Use continuous protected RF ground and local ground vias where appropriate. Do not bridge raw battery negative with shield/system ground. Keep the loop connection short and the floating RX pair together. No ground-plane split, shielding can or additional regulator is introduced. These are **future layout requirements**, not completed copper.

All passives use ordinary 0805 footprints. U4 uses `Package_SO:SOIC-16_3.9x9.9mm_P1.27mm`; J4 uses `Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical`; test pads use `TestPoint:TestPoint_Pad_D2.0mm`. CT1's documented project footprint is the only new nonstandard footprint. Significant parts have Manufacturer, MPN, datasheet, ratings and substitution notes. Known supplier IDs are recorded; unknown IDs are left blank. [BOM_M2.csv](../hardware/BOM_M2.csv) is the **complete current project BOM**, including M1 and DNP J3, not an incremental M2 shopping list. M2 adds 19 purchasing lines and eight bare test pads; totals are 51 purchasing lines, 50 normally fitted, plus 12 bare pads excluded from purchasing.

## Validation and remaining work

Validation used **KiCad 10.0.6**. The Schematic Editor opened the project and six-sheet hierarchy without error or missing-library dialogs. PDF pages were visually reviewed. KiCad's PCB parser loaded the unchanged empty board; its footprint parser loaded CT1 and reported the expected three pads. All physical symbol pins, including NC pins, are covered by the assigned footprint pads.

**ERC: 0 errors, 0 warnings, 0 exclusions; all checks enabled.** No intentional ERC warnings remain. NCs on reserved contacts, absent clock-source ports and unconsumed root outputs are documented interface endpoints, not suppressions of ERC violations.

Run from the repository root:

```sh
python3 scripts/calculate-m2.py
python3 scripts/verify-m2.py
```

The verifier exports ERC JSON/report, XML netlist, BOM, six-sheet PDF, calculations and summary into ignored `build/m2/`. It audits every M1 pin against the retained M1 netlist; checks exact QSD phase mapping, RF/clock/raw-output nets, bias/ground connections, component scope/values, footprint pin coverage, preserved M1 hashes, and all five immutable reference file paths/hashes. It requires zero ERC violations and no ignored checks/exclusions. `verify-m1.py` remains the historical M1-only verifier and should be run in the M1 checkout.

Committed review exports are in [validation/m2/](validation/m2/). To intentionally refresh them:

```sh
python3 scripts/verify-m2.py --output docs/validation/m2
cp docs/validation/m2/BOM_M2.csv hardware/BOM_M2.csv
```

**TO BE VERIFIED ON HARDWARE:** measure the assembled gapped/shielded loop's L/Q/self-capacitance; confirm alignment with W_RX attached; check loading/band edges and the one-turn coupling compromise; measure raw pole/common mode and I/Q balance with external quadrature stimulus; check clock feedthrough, thermal drift and strong-signal behavior. Adjust ordinary winding/passive values only if these tests justify it. M1's protection/NTC review questions remain in [POWER.md](POWER.md). No calculation here predicts sensitivity, noise figure, sideband rejection or field strength.

**Deliberately deferred:** user tuning/VFO, 14 MHz oscillator, divide-by-four clock generator, V/R electronics and electric auxiliary antenna, RF attenuation, first baseband amplifier, image-reject phase/summation network, AF filtering/gain/volume/headphones, PCB placement/routing, enclosure/frame/loop mechanical CAD and all digital UI/firmware. `reference/` remains byte-for-byte unchanged. No M3 functionality is implemented.
