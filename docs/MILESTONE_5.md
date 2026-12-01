# Milestone 5 — V/R direction sensing and electrical feature freeze

M5 extends M4 commit `85b4df0b01d5ffad28ff3d1eec940cc6d95f55db`. The six-sheet receiver now includes momentary front/back sense. The only normal controls are **RV1 tuning, RV3 attenuation, SW2 momentary V/R and headphones**, plus the existing power switch. Electrical features are frozen for the first prototype. There are no further receiver features planned before hardware qualification. The PCB remains the unchanged empty foundation; no placement, outline, routing, enclosure or loop/frame CAD is implemented.

The V/R circuit is in `02_antenna_rf.kicad_sch`; the existing root supply connection is used. M1 power and M3 clock sheets are byte-for-byte preserved. All M1–M4 component values and old component-pin connections are preserved except the intentionally reserved **J4.5/J4.6** connections. RV3 receives a manufacturer-derived PCB footprint and both schematic units become board components; J6/J8 become DNP, board-excluded terminal maps. This resolves a physical RF-interconnect problem without changing the M4 attenuation law. Earlier milestone reports are historical records; current interfaces and this report supersede their off-board RV3 and deferred-V/R descriptions.

## Evidence and limits

- **CONFIRMED:** exported connectivity, manufacturer package/pin assignments, lifecycle information checked 2026-10-08, button contact sequence, and deterministic arithmetic under explicitly stated model inputs.
- **DESIGN ASSUMPTION:** 220 mm/six-turn W1, 22.5 µH, unloaded Q=150, three-turn W_VR, coupling 0.7–0.8, whip effective height/capacitance, low-voltage transistor small-signal parameters, parasitics and current allowances. None is an antenna measurement.
- **TO BE VERIFIED ON HARDWARE:** actual balance range, RF phase, null depth, inactive loading, drift, interference, current/runtime and all earlier milestone acceptance items. The model establishes no measured sensitivity, noise figure, field-strength accuracy or front/back ratio.

## Historical Spätzle comparison

The immutable supplied DF1FO schematic/documentation were inspected read-only, including the original embedded schematic image. They use **BF545A T2**, 470 Ω source self-bias, a 100 pF antenna coupling capacitor, 100 kΩ bleed, 5 kΩ P4 amplitude adjustment and **three-turn W2**. A momentary V/R contact energizes the JFET drain through W2 from the original regulated **5 V** supply. The document describes a roughly **10 cm tape-strip** E antenna in that construction; the later 20 cm-class hypothesis is not claimed to be its measured optimum. Its field alignment uses normal holding orientation, a distant transmitter (at least 100 m in that document), rear-facing minimum and winding-lead reversal if the sense is reversed.

M5 preserves that operating principle. It does not copy a 5 V bias point to 3 V. The selected high-impedance follower and current driver separate antenna loading from injection amplitude. A common-base cascode suppresses the loaded winding's Miller feedback, which otherwise causes excessive phase error in the conditional model. Three ordinary SOT-23 transistors avoid an additional phase adjustment, RF gain IC or supply. One DPDT momentary switch additionally isolates the winding in normal receive.

## Circuit and concrete parts

```text
J9 short E whip -> D4 low-C static clamp -> R58 1k -> Q3 gate
  Q3 MMBF4393 source follower; R57 1M gate return; R59 1k source bias
  -> C52 10n C0G -> Q4 BC847B current driver
       R60/R61 47k/22k base bias
       emitter -> R62 68ohm + RV4 0..1k -> protected ground
  -> Q5 BC847B common-base cascode; R64/R65 10k/20k, C55 100n
  -> J4.6 -> external W_VR -> J4.5 -> SW2 pressed -> local VR_3V

SW2 other pole: 3V0_A -> R63 47ohm -> VR_3V, C53/C54 10u/100n
Released: both supply feed and winding return open; unused throws NC
```

| Reference | Manufacturer / exact MPN | Footprint / important metadata |
| --- | --- | --- |
| Q3 | onsemi **MMBF4393LT1G** | `Package_TO_SOT_SMD:SOT-23`; D1/S2/G3; Active G suffix; DigiKey MMBF4393LT1GOSCT-ND, Mouser 863-MMBF4393LT1G |
| Q4/Q5 | Nexperia **BC847B,215** | `Package_TO_SOT_SMD:SOT-23`; B1/E2/C3; Active gain-group B |
| D4 | TI **TPD1E01B04DPYR** | `ARDF80:D_Texas_DPY_X1SON_2`; DPY X1SON, 1×0.6 mm; Active; bidirectional 0.20 pF typical / 0.23 pF maximum |
| SW2 | E-Switch **TL2230OAF140** | `ARDF80:SW_E-Switch_TL2230`; momentary **OA**, not latching EE; DPDT, THT |
| RV4 | Bourns **3296W-1-102LF** | `Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical`; internal 1 kΩ ±10% multi-turn; wiper strapped to grounded end; Mouser 652-3296W-1-102LF |
| J9 | Harwin **M20-9990246** | standard 1×2/2.54 mm vertical header; pin1 whip, pin2 protected-ground counterpoise |
| RV3, physical integration | Bourns **PDB182-K420K-103A2** | `ARDF80:Potentiometer_Bourns_PDB182_K420K`; dual 10 kΩ A2, one shaft; exact M4 part retained |
| R57–R65 | Yageo RC0805FR family; R63 **RC1206FR-0747RL** | 0805, 1%; R63 is 47 Ω /1206/0.25 W for turn-on headroom; exact MPNs in BOM |
| C52 | KEMET **C0805C103G5GACTU** | 0805, 10 nF C0G, 2%, 50 V |
| C53 | Murata **GRM21BR61C106KE15L** | 0805, 10 µF X5R, 16 V |
| C54/C55 | KEMET **C0805C104K5RACTU** | 0805, 100 nF X7R, 50 V |
| TP17/TP18 | PCB copper, no purchased part | standard 2 mm test pads; supply and source DC only |

The [current BOM](../hardware/BOM_M5.csv) records manufacturer, MPN, datasheet, status and known supplier identifiers. Unknown LCSC numbers remain blank. Procurement is not tied to one distributor. Ordinary resistor/capacitor substitutions retain value, tolerance, dielectric and footprint. A different JFET requires equivalent pinout and a new bias/phase check; it is not interchangeable solely because it is N-channel. Do not substitute the obsolete unsuffixed MMBF4393LT1.

The [onsemi device page](https://www.onsemi.com/products/discrete-power-modules/jfets/mmbf4393l) lists LT1G Active. Its [datasheet](https://www.onsemi.com/download/data-sheet/pdf/mmbf4391lt1-d.pdf) gives IDSS=5–30 mA and |VGS(off)|=0.5–3 V. [BC847B data](https://assets.nexperia.com/documents/data-sheet/BC847X_SER.pdf), [TI clamp data](https://www.ti.com/lit/ds/symlink/tpd1e01b04.pdf), [E-Switch drawing](https://configured-product-images.s3.amazonaws.com/Datasheets/TL2230.pdf) and [Bourns trimmer data](https://www.bourns.com/docs/Product-Datasheets/3296.pdf) support the selected packages and functions. The three new local footprints use those manufacturer drawings; they are component land patterns, not receiver mechanics. Check physical part/printed-footprint fit before layout, especially pot orientation and switch recess marking.

## E antenna and bias spread

J9.1 takes a short, directly connected whip in the **20–22 cm class**, with assumed effective height 0.10–0.11 m and capacitance 3–8 pF. J9.2 is protected ground/counterpoise, not raw cell negative. Operator/body/ground influence is expected. Keep the input lead short; long coax adds unacceptable capacitance. Gate DC return is 1 MΩ; no gate probe pad is added. The follower reduces the effective Cgs load, but Cgd and stray capacitance still reduce antenna voltage and add phase.

D4 is a bidirectional clamp at the connector, before the 1 kΩ gate-current limiter. Its ±3.6 V standoff avoids an intentional RF clamp at ordinary weak-signal levels. The very small package is justified by its **0.23 pF maximum** capacitance; generic several-pF TVS substitutes materially alter this input. Place its ground return directly at J9. This is a basic static/handling protection recommendation, not an assembled-system ESD certification or a guarantee against every discharge waveform.

The script solves self-bias with both the saturation and triode branches of a square-law JFET model, then iterates the 47 Ω supply drop and BJT bias. For saturation, `I=IDSS(1−I*Rs/Vp)^2`; if `VDS < Vp−Vs`, the triode expression is used. The 864-point DC grid covers independent IDSS/Vp bounds, assumed BJT beta=110/200/450, VBE=0.55/0.65/0.80 V, 3 V ±1.5%, and three trim settings.

| Quantity | Conditional modeled range |
| --- | ---: |
| Q3 current / source voltage, Rs=1 kΩ | 0.365–2.187 mA / 0.365–2.187 V |
| Q3 gm / VDS | 1.49–14.52 mS / 0.558–2.650 V |
| Local VR_3V | 2.703–3.015 V |
| Q4 collector current, Q5 approximately equal | 0.087–3.548 mA |
| Q4 / Q5 VCE | 0.990–1.162 V / 1.497–1.840 V |
| Whole added pressed-stage current | 0.616–5.629 mA |

The worst |Vp| approaches/exceeds the local rail by 0.30 V; that case is modeled in triode, **not declared guaranteed saturated**. BJT beta, VBE and RF parameters at these currents are assumptions. IDSS/Vp limits specified at the manufacturer's test conditions do not constitute a guaranteed 3 V transfer curve. The broader MMBFJ202 |Vp| up to 4 V is less suitable for this self-biased 3 V follower; the lower-current J201 candidate has poorer drive margin into this circuit. No device selection is prescribed; the conditional spread fits the balance adjustment, with actual production coverage a prototype acceptance requirement.

## W_VR, amplitude, phase and winding polarity

**Electrical construction requirement:** one **three-turn W_VR**, approximately the same mean area/axis as W1, insulated and floating from W1, W_RX and the gapped shield. J4.5 is its start/dot; J4.6 its finish. For the six-turn W1 hypothesis, ideal L_VR≈22.5(3/6)²=**5.625 µH** and M=k·22.5·3/6≈**9 µH** at k=0.8. Winding geometry/wire gauge/frame remain deferred. The third turn provides amplitude margin at 3 V with the assumed low-capacitance whip and device spread; it does not require another winding or transformer.

Define W1 dot at **J4.1**, W_VR dot at **J4.5**, with both windings circulating in the same direction when viewed from the same face. At small signal, the follower is noninverting; positive Q4 base signal increases Q5 current flowing **J4.5→J4.6**. The resonant system sees induced voltage proportional to `jωM*I_VR`. Magnetic loop open-circuit voltage is proportional to `jω*N1*A*E/c*cos(theta)` in the chosen plane-wave polarity convention. Thus the current-injection phase, rather than the inverted collector voltage, is the quantity compared with E. Both sources then traverse the same W1 resonance and W_RX/QSD path.

The RF calculation includes antenna source capacitance, gate clamp/bleed, follower gm/gds/Cgs/Cgd, AC coupling, both BJT hybrid-pi models, emitter feedback, cascode bypass and the winding's reflected loop loss. At 3.56 MHz, the nominal winding equivalent is **1829.6+j45.3 Ω**, using the M4 weak-setting loaded Q≈22.7. The nominal equal-magnitude setting is **RV4≈396 Ω**, gate voltage 53.9 mV/(V/m), winding current 84.5 µA/(V/m), and **−17.5°** relative phase. This finite phase is explicitly retained; the stage is not an ideal amplitude-only injection source.

RV4 controls `Re=68Ω+Rtrim`; approximately `gm_effective≈1/(Re+1/gm+Rbase/(beta+1))`. Increasing resistance decreases injected signal monotonically. At nominal 0/100/250/500/750/1000 Ω, modeled E/H magnitudes are **6.31/2.70/1.45/0.819/0.571/0.438**. The 576 conditional RF cases reach equal magnitude at **10–542 Ω**, with relative phase **−26.9…−13.4°**. A −10% trimmer still provides 900 Ω. One multi-turn rheostat makes this useful range manageable; no second phase trim or normal gain knob exists.

Those RF cases use two explicitly stated parameter scenarios: nominal Cgs/Cgd/Cbc=8/3/3 pF, whip=5 pF, h=0.105 m, k=0.8; and less favorable 12/4/6 pF, 3 pF, 0.10 m, k=0.7. BJT ro=50 kΩ and Cbe=30 pF are model assumptions. The JFET datasheet capacitance limits are specified at much larger reverse gate voltages, not these bias points. This bounded calculation is useful design evidence, **not an exhaustive guaranteed production/antenna envelope**. Unexpected phase or inadequate balance requires hardware investigation, not a new user control.

The deterministic direction model is `D(theta)=cos(theta)+a*exp(j*phi)`. Here theta=0/180 labels the two **magnetic-lobe directions**, not the magnetic figure-eight minima; the later frame marking must use this convention. With a=1, phi=0, front magnitude=2 and rear=0; side magnitude=1. With only amplitude mismatch a=0.8 or 1.2, idealized front/back ratios are 19.1/20.8 dB; with equal amplitudes and phase errors 10°/20°, they are 21.2/15.1 dB. These examples illustrate sensitivity to phase/amplitude, **not actual achievable null depth**. The script also minimizes the nominal rear response separately: field alignment minimizes audio rather than enforcing exact equal magnitude when phase is nonzero. Ground, operator, geometry, enclosure and near-field conditions can dominate the result.

If front and rear are reversed, **swap only the two W_VR leads at J4.5/J4.6**. Do not change W_RX polarity, QSD select order, W1 ground or the shield. There is no front-panel polarity switch.

## Released-mode loading and interference

The [momentary switch](https://www.e-switch.com/product/tl2230-series-subminiature-pushbutton-switch/) rests at **1–2/4–5**, with pins1/4 NC, and presses to **2–3/5–6**. Released, the winding supply return is open immediately, while local bypass charge decays through stage bias. There is no intentional battery-powered sense load in steady normal mode. Gate static return/protection remain connected. Opening the winding as well as stage power avoids assuming an unpowered transistor is an RF open circuit.

**DESIGN ASSUMPTION:** open-contact capacitance 0.2–2 pF, conservative inactive collector capacitance 10 pF, plus 1 pF differential winding/lead allowance and 1 kΩ equivalent loss. Ideal 6:3 reflection yields **0.30–0.66 pF** at W1. At 3.56 MHz the simple model gives **−6.0…−13.2 kHz** shift before alignment and **0.018–0.107 dB** peak loss over Q=22.7–27.8. At the weak setting modeled Q is 22.57–22.71. These parasitics are not specified switch/antenna maxima; short winding/switch connections and measurement are required. Align CT1 in normal mode with all windings and the PCB pot fitted. The 18 kΩ damping value is unchanged.

Pressed, a separate conservative capacitance-only bound reflects 3–6 pF collector capacitance as 0.75–1.5 pF at W1, equivalent to roughly −15…−30 kHz shift. A conservative 50 kΩ output resistance reflected to 200 kΩ would reduce peak response by about 0.48 dB; the cascode model has higher output resistance. Real pressed/released detuning must be checked, since phase and loaded Q also depend on frequency. The already broad ≈128–157 kHz conditional antenna bandwidth does not justify ignoring parasitics.

Keep Q3/J9 away from VFO and selects; place Q4/Q5, switch return and J4.5/6 compactly. C53/C54 isolate the local feed; C55 has a very short protected-ground return. Use continuous protected ground and keep clock/digital return paths out of the loop/E-input area. Do not route 14 MHz or QSD controls beside the whip. No shielding can or elaborate filter is added. Released-mode clock pickup/re-radiation, leakage/rectification and added noise remain qualification items.

Pressing charges local 10 µF through 47 Ω (initial time constant ≈0.47 ms); cascode bias bypass also settles. Injection changes abruptly and can produce an audible click. Break-before-make contacts avoid intentional shorting; release isolates W_VR even while the supply decays. With 3.045 V and −1% feed-resistor tolerance, initial current is at most **65.4 mA**, below SW2's 100 mA contact rating; R63 peak dissipation is below **0.20 W**, within its 0.25 W rating. No digital debounce is needed. Measure transients in headphones; no silent-switching claim is made.

## Practical V/R alignment

1. Complete existing tuning/alignment and check ordinary magnetic-loop minima. Use USB disconnected, a charged cell and normal holding orientation/height. Start RV4 at maximum resistance, minimum contribution.
2. Use a stable transmitter sufficiently far away (the historical ≥100 m is a useful starting recommendation, not a guarantee of far-field conditions). Choose an open area away from metal/buildings and tune a comfortable approximately 1 kHz beat.
3. Point the intended **rear** direction toward the transmitter, press/hold SW2, and reduce RV4 resistance for minimum audio. Set attenuation to a usable unclipped level; it affects both contributions downstream of W1.
4. Check the opposite direction: pressing should reinforce it. If the intended sense is reversed, release the button and swap **only J4.5/J4.6** winding leads, then repeat.
5. Release SW2 and verify the original figure-eight/minimum is retained. Recheck nearby frequencies and ordinary holding positions. A shallow null despite adequate amplitude range suggests phase/environment/loading, not automatically insufficient gain.

No network analyzer, extra user control or component selection is required by this procedure. A development signal generator is optional.

## Complete current budget and runtime context

All values are **DESIGN ASSUMPTIONS**, USB unplugged, LDO regulating. They include bias-divider and estimated dynamic current, not just static CMOS ICC. Signal current depends on level/headphones. The conservative column is an engineering allowance, **not a sum of guaranteed datasheet maxima**.

| Load | Normal typical estimate, mA | Conservative allowance, mA |
| --- | ---: | ---: |
| M1 LDO/protection/charger battery overhead | 0.015 | 0.05 |
| M2 QSD and common-mode/select bias | 0.30 | 1.0 |
| M3 VFO/buffer/Johnson clock | 7.50 | 12.0 |
| M4 baseband/reference/audio idle | 8.41 | 12.0 |
| Average audio signal current | 1.00 | 4.60 |
| M5, released | no intentional added DC | leakage requires measurement |
| M5, pressed | 1.74 nominal balance | 6.76 (modeled 5.63 ×1.2 margin) |
| Total normal / continuously pressed | **17.23 / 18.96** | **36.41 pressed** |

The headphone allowance uses 0.8 V peak into 47+64=111 Ω: Ipk≈7.21 mA, mean output supply current≈2Ipk/π=4.59 mA for an ideal class-B sine. Actual TS922 signal-related consumption and distortion are hardware checks. [TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) IQ is 6.5 µA typical. At 3.7 V cell voltage the nominal regulator dissipation is approximately **12 mW** (about44 mW at4.2 V and the conservative load); linear LDO input current approximately equals output current plus IQ. Do not multiply mAh runtime by 3.0/3.7.

Assume **75% usable stated cell capacity** for regulation/dropout, protection margin, aging and uncertainty:

| Cell | Normal listening | Continuously pressed | Conservative pressed budget |
| --- | ---: | ---: | ---: |
| 3000 mAh 18650 | 131 h | 119 h | 62 h |
| 5000 mAh 21700 | 218 h | 198 h | 103 h |

These are context estimates, not runtime guarantees. Actual capacity, battery voltage/discharge curve, warm/cold behavior, current and regulator dropout need measurement. Charging behavior and the existing NTC/47 kΩ VM review questions remain documented in [POWER.md](POWER.md).

## Complete-schematic integration review

| Area | Finding / qualification boundary |
| --- | --- |
| Power | Existing 3 V analog/clock distribution preserved; every V/R return is protected ground. No raw-negative bypass or second regulator. POWER.md clarifies TI's **1 µF nominal recommendation /0.47 µF effective stability minimum**; fitted 4.7 µF+100 nF is unchanged. |
| Loop / QSD | Original tuning, 18 kΩ damping, floating W_RX, bias and four sampling capacitors unchanged. Only reserved W_VR contacts now used. Clamp/counterpoise do not connect to raw negative. Normal mode opens injection return. |
| VFO / clock | Entire M3 sheet preserved. Johnson **00→01→11→10**, tied asynchronous inputs, common clock and damping preserved. Startup/drift/interference still require hardware. Lower-sideband 1 kHz-beat endpoint targets remain **14.004–14.484 MHz**. |
| I/Q / reference | Raw nodes remain MOS-input-only, nominal 1.5 V common mode; first differential gain 10.955/common-mode gain one. V/R uses neither QSD_VCM nor buffered audio reference. |
| Phasing / audio | Fixed lower-sideband selection and existing transfer/tolerance/noise calculations remain valid under their assumptions. Nominal −3 dB 274–1471 Hz, −6 dB 178–2005 Hz; no added filter/mode. |
| Attenuation | Electrical law/values/terminal nets unchanged. **RV3 must mount directly on receiver PCB immediately behind front panel near QSD/coupling**. R1 nearest shaft=RF pads1/2/3; rear R2=AF pads4/5/6. J6/J8 are DNP and board excluded; no external RF harness or assembled stub headers. |
| Headphones | Existing TS922, 47 Ω isolation and 100 µF DC block retained. Tip output/ring protected return/sleeve NC give two 32 Ω capsules in series. No DC return is missing in the active chain. |
| New headroom | At nominal balance and illustrative E=0.1 V/m, gate/source excursions≈5.4/4.4 mV, winding current≈8.45 µA and collector excursion≈15.5 mV, small relative to modeled DC bias/headroom. This is a conditional field example, not an input rating. Strong fields still require manual attenuation. |
| Whole gain budget | Existing M4 weak/mid/strong test cases still pass: headphone-driver peaks≈110/59/264 mV, summer≈2.3/12/547 mV, versus 0.8/0.9 V allowances. Fully CW overload requires lowering attenuation. V/R can nearly double reinforcing RF amplitude. At maximum attenuation the conditional **main-chain** pre-AF limit is about 1.65 V total, or 0.825 V per matched contribution. A 1 V magnetic-only case that passed M4 can clip the summer when doubled; there is no further attenuation beyond the end stop. Separately, the V/R driver can overload before that main-chain limit because the receiver attenuator is downstream of W1 and does not attenuate the E-whip input. The additional checked pressed example is **E=1 V/m**, plane-wave assumptions, maximum attenuation: magnetic W_RX open peak≈81.7 mV, conservative reinforcing total≈163.5 mV, raw differential≈1.39 mV, amplified differential≈15.2 mV, summer≈89.4 mV and driver≈43.2 mV. Across the 576 aligned device-model cases, minimum DC-to-RF-peak margins are 2.38 for driver current, 19.1 for JFET VDS/source excursion and 9.68 for cascode VCE/collector excursion. This is a conditional headroom example, **not a field-strength rating**. Larger E fields can compress V/R even with attenuation at its end stop; normal released-mode magnetic reception does not energize that driver. No unlimited-overload or measured dynamic-range claim. |
| Connectors / controls | J4 winding pinouts, J9 counterpoise, physical momentary switch and dual pot documented. Unused switch throws/spare have NC markers. Only existing DC tuning pot remains external; all RF attenuation terminals are on PCB. |

The [Bourns drawing](https://www.bourns.com/docs/Product-Datasheets/PDB18.pdf), PDB182-K page, supplies 5 mm terminal/gang pitches, 1 mm leads and shaft/body orientation. The local footprint uses conservative 1.6 mm drills. Confirm terminal numbering/orientation and gang tracking with the actual part before layout. A long unshielded attenuation harness is not an allowed implementation. This requirement resolves M4's board-excluded/missing-footprint ambiguity, not a speculative attenuation redesign.

## Validation and remaining questions

`python3 scripts/verify-m5.py` runs all ERC checks, exports BOM/XML netlist/six-page PDF, audits every assigned footprint's pad coverage, exact transistor pin maps and three new manufacturer-derived patterns, checks all old values/pins against the committed M4 netlist, preserves power/clock/libraries/earlier footprints/empty PCB by hash, runs M5 calculations and reruns M2–M4 deterministic assertions. `python3 scripts/calculate-m5.py` independently reproduces the DC/RF/direction/loading/current results without scientific dependencies. Generated working output is ignored under `build/m5/`; reviewed artifacts are in [validation/m5](validation/m5/).

The final native hierarchy opened in Eeschema without parse or missing-library dialogs. All six sheets were listed; exported root, antenna, QSD and audio pages were visually reviewed. KiCad's PCB/footprint parser loaded the unchanged empty board and all three new footprints successfully.

KiCad **10.0.6** ERC: **0 errors, 1 intentional warning, 0 exclusions, no disabled checks**. The warning is `footprint_filter` for **RV1**, the existing external DC tuning pot with no board footprint, included in purchasing BOM and board excluded through J5. Its mechanical mounting remains deferred. The warning is retained, not suppressed; RV3 now has its real PCB footprint and both former warnings are resolved. All other warnings are rejected by the verifier.

Open hardware questions are acceptance checks, not planned feature additions:

- Real W1/W_RX/W_VR L, Q, mutual coupling, self/lead capacitance, shield-gap effects, loaded bandwidth and pressed/released detuning.
- E-whip effective height/capacitance, operator/ground influence, 3 V transistor bias/capacitance and available balance/phase range across production/temperature; actual rear-null depth and correct polarity.
- Released-mode noise/loading, E-input handling/static protection, clock pickup/re-radiation and press/release pops.
- Existing VFO startup/tuning/drift, I/Q balance/image rejection/noise, full gain/offset/clipping budget, pot taper/tracking/feedthrough, headphone stability/drive/DC leakage, current and runtime.
- Existing protection **47 kΩ VM** behavior, actual charging/NTC limits/thermal coupling, and effective LDO output capacitance.
- Physical part-to-footprint fit and later placement/ground-return constraints before PCB implementation.

No unresolved schematic connectivity error remains. Hardware performance is unmeasured. All five reference files retain their recorded SHA256 hashes and paths. No PCB layout or mechanical implementation is included in M5.
