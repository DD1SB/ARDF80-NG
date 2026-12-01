# Milestone 4 — baseband, attenuation and headphone path

M4 extends M3 commit `8eb59b85f1c23dce3b1868545be179a92aed41f6`. The schematic now has a complete signal path from the external loop to headphones. Normal controls are **tuning and one attenuation knob**; clockwise attenuation-knob rotation makes the signal louder. M4 adds no alignment control. The future front/back function remains absent.

`04_qsd_baseband.kicad_sch` retains the QSD and adds the RF attenuator gang and differential preamplifiers. `05_audio.kicad_sch` implements fixed RC phasing, summing/filtering, the second attenuator gang, reference and headphone driver. The power, antenna and VFO/clock sheets, earlier symbol libraries and empty PCB are byte-for-byte preserved. The only changed existing component-pin connections are U4 pin 7 and R15 pin 1: they now follow the inserted RF divider on `RX_ATT_P`. All existing component values, footprints, QSD sampling/clock assignments and other pin connections are preserved.

## Evidence classifications

- **CONFIRMED:** manufacturer operating limits and pinouts; exported connectivity; deterministic calculations given their stated inputs; successful native KiCad parsing, ERC and exports.
- **DESIGN ASSUMPTION:** M2's 22.5 µH loop, unloaded Q=150, ideal six-to-one magnetic coupling and duty-averaged QSD impedance; the approximate pot taper; ideal op amps in the transfer model; signal/current/headroom allowances.
- **TO BE VERIFIED ON HARDWARE:** actual L/Q/coupling, sampled-output balance, RF loading and harness parasitics, attenuation law and usable dynamic range, image suppression, noise, DC offsets, clipping, headphone distortion, stability, current and self-interference. Calculated baseband noise is not a complete receiver noise figure. No measured sensitivity improvement is claimed.

## Differential input and first amplification

The unchanged M2 core uses two opposing banks of **SN74CBTLV3253D** and four 270 nF sampling capacitors. The sequence S1,S0=00→01→11→10 provides four equal decoded slots, with each capacitor driven for two slots. Consequently the M2 differential-mode source estimate is `Rnode ≈ Rsource + 2 Ron`, not four times that resistance. With assumed Ron=5 Ω and ideal coupling, the original approximately 413 Ω/node gives `fp=1/(2π Rnode ×270 nF)≈1.43 kHz`. This is a conditional duty-averaged calculation, not a measured source impedance or a specification valid at every attenuator setting.

U7 and U8 are **TI OPA2320AID**, one dual device per I/Q channel. Each raw node goes directly to a non-inverting MOS input. Two 2.2 kΩ feedback resistors and a shared 442 Ω resistor between the inverting inputs give:

```text
Vout+ − Vout− = G × (Vin+ − Vin−)
G = 1 + 2 × 2200/442 = 10.95475  (20.79 dB)
Common-mode gain = 1
```

The amplified pairs `I_PRE_P/N` and `Q_PRE_P/N` cross to sheet 05. They follow the QSD's approximately 1.5 V common mode; they do not force the raw nodes onto another reference. No input resistor or coupling capacitor unnecessarily loads the QSD, and `QSD_VCM` gains no consumer. TP8–TP11 still expose the raw samples.

The [OPA2320 datasheet](https://www.ti.com/lit/ds/symlink/opa2320.pdf) specifies 1.8–5.5 V operation, rail-inclusive inputs, 20 MHz unity-gain bandwidth and typical noise densities of 8.5 nV/√Hz and 0.6 fA/√Hz at 1 kHz. It supports this 3 V common mode and modest closed-loop gain. Its resistive feedback and roughly 15.8 kΩ subsequent input loads avoid a capacitive-output load. Output excursions are checked per amplifier, at half the differential amplitude. Typical current is 1.45 mA/channel; four channels are used. [TI lists the part Active](https://www.ti.com/product/OPA2320).

R35–R40 are **0.1% thin-film** parts; R51/R52 summing weights are also 0.1%. These eight resistors retain the modest rejection margin when the original ±10% QSD sampling capacitances differ and attenuation changes the integration pole. All eight phasing resistors are ordinary 1%; no resistor selection or trim is required. Substituting 1% gain/weight resistors requires rerunning the tolerance calculation and requalifying rejection.

## Independent audio reference

R41/R42=10 kΩ divide `3V0_A`. C38=10 µF and C39=100 nF bypass `VREF_DIV`; nominal DC Thevenin impedance is 5 kΩ, with an approximately 3.2 Hz bypass pole. **U11 TLV9001IDBVR** buffers it to `VREF_AUDIO`, approximately 1.5 V, tested at TP15.

The reference supplies phasing return arms, the summer non-inverting input, the AF pot return and the AC gain-return branch. An unbuffered 5 kΩ divider would be unnecessarily modulated by these signal currents. Estimated peak signal load is below approximately 0.3 mA in the checked operating cases. Its buffered impedance is small compared with the 2 kΩ minimum branch resistance. There is no large capacitor directly on U11's output: downstream capacitors are isolated by their branch resistances. Reference settling and residual noise require hardware verification.

[TLV9001](https://www.ti.com/lit/ds/symlink/tlv9001.pdf) supports 1.8–5.5 V, unity gain and typical 60 µA current. **Use the non-U DBV pinout:** 1=OUT, 2=V−, 3=IN+, 4=IN−, 5=V+. The similarly named U variant has a different pinout. No precision reference IC or additional regulator is used.

## Minimal fixed image rejection

U9 **ST TS912IDT** contains two symmetrical difference amplifiers. The I branch has matched 15.8 kΩ input/feedback/reference resistors and 10 nF capacitors across the feedback and reference arms. The Q branch uses the same resistors with 10 nF capacitors in series with both inputs. All four capacitors are **2% C0G/NP0**. For differential inputs, ideal transfers are:

```text
fc = 1/(2π ×15.8 kΩ ×10 nF) = 1007.31 Hz
x = f/fc
HI = 1/(1+jx)
HQ = jx/(1+jx)
HQ/HI = jx
```

Relative phase is 90° in this ideal matched model; amplitude is equal at fc and differs by x elsewhere. This deliberately accepts amplitude mismatch away from centre instead of adding a multi-section phase network.

With the preserved M2 mapping, an upper RF sideband has Q/I=+j at positive audio frequency; the lower sideband has Q/I=−j. Equal **positive summing** of the branch outputs therefore selects the **lower RF sideband**:

```text
Hwanted = HI − j HQ = (1+x)/(1+jx)
Himage  = HI + j HQ = (1−x)/(1+jx)
Rejection = 20 log10((1+x)/abs(1−x))
```

Swapping the Q differential polarity selects the other sideband. There is no sideband switch or adjustment. For the selected sideband, set the LO above the transmitter by the desired beat note.

**Band-edge alignment:** M3's historical 14.000–14.480 MHz master range describes zero-beat LO frequencies. A lower-sideband receiver needs a positive LO offset to hear the uppermost carrier at a useful beat note. For a 1 kHz beat, align the unchanged M3 circuit using **CT2 for 14.484 MHz fully CW, then RV2 for 14.004 MHz fully CCW**; repeat these two existing adjustments once if they interact. This gives LO=3.501–3.621 MHz and carriers=3.500–3.620 MHz at 1 kHz. The same M3 typical-C/V model passes all 2048 original tolerance corners at these endpoints: nominal CT2≈12.50 pF, RV2 effective resistance≈5.93 kΩ, bias≈1.541–2.990 V. No component, clock relationship or new alignment control is added. Actual endpoints and startup still require the original M3 hardware qualification. Reception exactly at a band edge limits available beat-note choice unless additional endpoint margin is aligned; the 1 kHz target provides the intended useful tone.

| Beat frequency | Nominal ideal rejection | Extreme-part-corner minimum, weak setting |
| --- | ---: | ---: |
| 700 Hz | 14.89 dB | 12.83 dB |
| 1000 Hz | 48.77 dB | 21.91 dB |
| 1400 Hz | 15.75 dB | 12.35 dB |

The very deep ideal centre cancellation is not a hardware specification. The script evaluates 65,536 extreme combinations at each table frequency, including every resistor/capacitor corner in each difference amplifier, first-stage gain/summing-weight error and independent ±10% sampling-capacitance scaling between I and Q. A separate conservative envelope uses ±3% branch gain, ±3.02% RC time constants and ±10% sampling capacitance, sweeping 700–1400 Hz every 10 Hz and knob travel every 5%. Its minimum is **10.21 dB**. This covers the modeled attenuation-dependent pole and modest design target without adding trim parts.

Finite amplifier gain, real clock phase/duty, capacitor voltage/temperature dependence, unmatched antenna coupling and interference are outside this ideal-op-amp calculation. Hardware must demonstrate at least 10 dB over the useful range; the computed margin is not a production guarantee. Use the same sampling-capacitor part/lot in all four positions. [TS912's 3 V specification](https://www.st.com/resource/en/datasheet/ts912.pdf) provides 0.8 MHz typical bandwidth, 30 nV/√Hz noise at 1 kHz and 200 µA/channel. Its unity-gain stability and resistive loads are appropriate here; the feedback capacitor implements a signal pole, rather than a capacitive load on the output. No communications-grade rejection is targeted.

## Complete audio response

U10A **TS922IDT** sums through R51/R52=10 kΩ, with R53=47 kΩ and C44=1.8 nF feedback. Each branch has gain −4.7 and the additional low-pass pole is **1881.26 Hz**. C45=47 nF feeds the constant 10 kΩ AF pot track referenced to `VREF_AUDIO`, giving a **338.63 Hz** high-pass pole. This separates pre-AF DC offsets from the high headphone AC gain.

U10B has R54=100 kΩ feedback and R55=2 kΩ through C46=10 µF to reference: **DC gain 1, audio gain 51**, with a 7.96 Hz gain shelf. R56=47 Ω and C47=100 µF feed 64 Ω headphones; their coupling pole is **14.34 Hz**. The wanted-sideband transfer, apart from RF divider amplitude, is:

```text
H = Hqsd × 10.95475 × (HI−jHQ)
    × [−4.7/(1+jf/1881.26)]
    × [jf/338.63/(1+jf/338.63)] × AF_wiper_fraction
    × [1+50 jf/7.96/(1+jf/7.96)]
    × [64/(111+1/(j2πf×100 µF))]
```

At the weak-signal setting, the inserted divider changes the conditional QSD pole slightly to **1450 Hz**. The complete nominal cascade has:

| Quantity | Calculated value, weak setting |
| --- | --- |
| Maximum response | approximately 676 Hz |
| −3 dB frequencies, relative to maximum | **274 Hz / 1471 Hz** |
| −6 dB frequencies | **178 Hz / 2005 Hz** |
| 700 / 1000 / 1400 Hz response | −0.01 / −0.72 / −2.61 dB |
| 2000 / 2500 Hz response | −5.96 / −8.69 dB |
| Actual raw QSD sample-pair to headphones at 1 kHz | **65.05 dB** |
| Equivalent pre-integration baseband to headphones at 1 kHz | **63.36 dB**, includes QSD pole |

The lower −3 dB point is in the intended beginner-friendly region, with a gradual low-frequency skirt. The image network's `(1+x)/sqrt(1+x²)` contributes to the broad response. There is one fixed filter and no WIDE/NARROW switch. Track ±20% and C45 ±10% move the AF high-pass pole approximately **257–470 Hz**; the table is nominal, not a guaranteed bandwidth envelope. Attenuated settings have a lower QSD pole and sound darker, as quantified below.

The script integrates the normalized wanted-sideband response over 10 Hz–100 kHz: one-sided equivalent noise bandwidth is approximately **1433 Hz**, with approximately **144 Hz** additional normalized image response. For equal white noise on both sidebands this model gives a residual image-noise penalty of **0.42 dB**, compared with 3.01 dB for equal contributions. This is a conditional transfer/noise-weighting comparison only. The supplied Spätzle reference gives 300 Hz–2.5 kHz at −6 dB, not a complete transfer function or measured noise spectrum; its actual ENBW cannot be derived from those two points. M4 rolls off more above 2 kHz and removes most of the modeled image contribution, while retaining a broad tuning response. No measured sensitivity improvement follows from these numbers.

## One-knob RF and AF attenuation

**RV3 Bourns PDB182-K420K-103A2** is an external **dual 10 kΩ A2 audio-taper pot**. Gang A is a voltage divider across the floating W_RX pair: CW end=`RF_P`, CCW end=`RF_N`, wiper=`RX_ATT_P`. The QSD's RF bias follows that wiper. Gang B divides the AC-coupled audio between `AF_HP` and `VREF_AUDIO`; its wiper feeds the headphone amplifier. Both gangs move together: CW is maximum sensitivity/loudness, CCW is maximum attenuation. There is no separate volume control.

The [Bourns PDB18 specification](https://www.bourns.com/docs/Product-Datasheets/PDB18.pdf) identifies A2 as a 10%-at-midpoint taper, ±20% track tolerance, and maximum 1% residual resistance. This is a **voltage divider with audio taper**, not a linear pot shunting W_RX. For review, x is travel from CCW=0 to CW=1:

```text
nominal taper a(x) = 0.2 x                 for x≤0.5
                    0.1+1.8(x−0.5)       for x>0.5
t(x) = residual + (1−2 residual) a(x)
lower resistance = 10k ×t; upper = 10k ×(1−t)
RF open-circuit voltage fraction = lower/(403.73 +10k)
Rsource_at_QSD = lower || (upper+403.73) || 200k
Rnode = Rsource_at_QSD +10 Ω
fp_QSD = 1/(2π Rnode ×270 nF)
AF voltage fraction = t
```

This piecewise taper approximates the manufacturer's midpoint; it is not a guaranteed angle-by-angle curve or gang-tracking specification. The following 1 kHz table includes the changing QSD pole. RF attenuation includes both divider attenuation and its integration-pole effect, relative to fully CW; AF is the second gang alone. The nominal table uses **0.1% residual as an assumption**.

| CW travel | RF/QSD attenuation | AF attenuation | Total level reduction | QSD pole |
| --- | ---: | ---: | ---: | ---: |
| 100% | 0 dB | 0 dB | 0 dB | 1450 Hz |
| 90% | 9.89 dB | 1.72 dB | 11.61 dB | 340 Hz |
| 75% | 16.51 dB | 5.19 dB | 21.69 dB | 229 Hz |
| 50% | 23.57 dB | 19.92 dB | 43.49 dB | 643 Hz |
| 25% | 26.47 dB | 25.86 dB | 52.33 dB | 1196 Hz |
| 10% | 32.42 dB | 33.56 dB | 65.98 dB | 2740 Hz |
| 5% | 37.66 dB | 39.18 dB | 76.84 dB | 4971 Hz |

A 0.1%-residual ideal endpoint predicts much more attenuation than is credible in a real sensitive receiver; that number is not a product range claim. Using the manufacturer's **maximum 1% residual in both gangs** gives a calculated endpoint range of **77.70 dB**, approximately **38 dB RF/QSD +40 dB AF**. The practical design target is approximately **70–80 dB usable control**, conditional on actual gang taper, residual resistance and feedthrough. The script checks monotonic response at 1 kHz over 1001 travel points. Useful attenuation is spread through substantial rotation; the small-resistance region of a linear RF shunt is avoided.

RF attenuation occurs before the switch and first gain stage. Moderate pre-AF gain avoids relying solely on the final audio pot for overload protection. Stronger fields still require the operator to reduce the knob; there is no AGC and no unlimited input-voltage guarantee.

## Loop loading and RF harness

The unchanged **18 kΩ R12** damps W1. For each pot setting, the script computes the commutated input resistance with the same conditional model as M2, adds the divider, reflects its load by 36 and parallels it with R12 and the assumed unloaded loss. Nominal loaded Q changes from approximately **22.7 fully CW to 27.8 at high attenuation**, corresponding to approximately **157–128 kHz RF bandwidth** at 3.56 MHz. This is a modest loading change compared with the original conditional M2 Q≈23.5. Track-tolerance corners are included in the exported calculation. Nothing changes L/C in the resistive model, so it predicts no frequency detuning.

**DESIGN ASSUMPTION:** keep total effective RF pot/harness stray capacitance at or below approximately 20 pF. Ideal 6:1 reflection maps this to 0.56 pF on W1, versus 88.83 pF nominal tuning, giving approximately **−11 kHz** resonant shift if it were fully effective. A 100 pF harness would instead shift approximately −54 kHz and is unacceptable to assume harmless. These are simple bounds, not a distributed RF model. Mount the future panel pot close to the RF interface and keep its RF wiring very short; align CT1 with the actual pot/harness installed at the weak-signal setting. Test detuning and Q over the knob range. No mechanical location or harness geometry is implemented here.

J6 pins 1/2/3 connect gang A's physical CCW/wiper/CW terminals 1/2/3. **None is ground**: both winding ends float near 1.5 V. Grounding RF_N or the pot's electrical terminal would disturb the QSD bias. J8 pins 1/2/3 connect gang B's corresponding terminals 4/5/6 (manufacturer's second-gang 1′/2′/3′). Its CCW return is `VREF_AUDIO`, also not ground. Keep the two gangs' wiring separated and do not connect a metal case to an electrical terminal.

## Gain, offsets and clipping budget

Differential gain is 10.955, phasing magnitude is about 0.71 per branch at 1 kHz, the coherent wanted sum is about 1.414, summer gain is 4.7 with its low-pass factor, headphone AC gain is 51, and the 64 Ω load receives approximately 64/111 of the driver voltage. Gain is concentrated after the AF attenuator where practical. No additional broadband high-gain stage is added.

These test cases use **peak** open-circuit W_RX voltage at a 1 kHz wanted beat note, not field strength. The model includes divider, M2 fundamental factor `2√2/π`, sampling pole and all downstream transfers:

| Setting / W_RX open peak | Raw QSD differential | Amplified differential | Largest phasing output | Summer | HP driver | Headphone pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weak / 50 µV | 35.6 µV | 0.390 mV | 0.277 mV | 2.29 mV | 110 mV | 63.7 mV |
| Mid, 50% CW / 4 mV | 0.189 mV | 2.07 mV | 1.47 mV | 12.1 mV | 59.1 mV | 34.1 mV |
| Maximum attenuation, 1% residual / 1 V | 8.51 mV | 93.2 mV | 66.2 mV | 547 mV | 264 mV | 152 mV |

Each first-stage output moves by half the amplified differential value. Script allowances are 1.2 V peak per first-stage output, **0.9 V peak before the AF pot**, and **0.8 V peak at the driver**. All cases fit. The full exported budget also lists limiting input amplitudes by knob setting; fully CW the headphones reach the allowance at roughly 0.36 mV W_RX open peak, requiring attenuation for larger signals. At maximum attenuation the pre-AF allowance is reached at approximately 1.65 V in this model. These are small-signal headroom estimates, not RF-input ratings or guaranteed overload limits.

DC headroom is checked separately. Ungraded TS912 has a **12 mV maximum offset over temperature**, not the 2 mV headline applicable to the B grade. Allowing this, OPA2320 offset plus maximum drift, TS922 offset and a bias/reference/mismatch allowance gives approximately **0.293 V** conservative summer DC displacement. The 0.9 V AC allowance leaves room for it. C45 blocks that displacement before the headphone stage. C46 makes headphone **DC noise gain unity**, preventing its offset from being multiplied by 51; its own offset/bias allowance is approximately 15 mV. C47 blocks the remaining output DC from the capsules. Actual sampled DC imbalance and reference settling still require measurement.

## Headphones and selected driver

TS912 is suitable for the high-impedance phasing loads, but its 3 V/100 Ω typical swing is too limited to choose it as the final headphone driver on the strength of its short-circuit current. **U10 TS922IDT** provides the summer and output driver in one dual SOIC. Its [3 V datasheet](https://www.st.com/resource/en/datasheet/ts922.pdf) includes output swing and distortion curves into 32 Ω, stronger drive, 4 MHz typical bandwidth and unity-gain stability. The headphone design load is lighter: **47 Ω isolation +64 Ω capsules**. Its short-circuit rating is not used as a linear-drive guarantee.

At the **0.8 V peak driver design allowance**, current is **7.21 mA peak** and the 64 Ω pair receives **1.66 mW**, approximately **0.83 mW per 32 Ω capsule**. This is a practical listening-level estimate; headset efficiency, distortion at the chosen gain and worst-case rail/temperature remain hardware questions. Required slew at 2 kHz and 0.8 V peak is only about 0.010 V/µs.

R56=47 Ω is outside feedback and isolates cable capacitance and plug transients. C47 **Nichicon UWT1A101MCL1GB**, 100 µF/10 V, has its positive terminal toward the driver. Its [manufacturer listing](https://www.nichicon.com/en-us/part/uwt1a101mcl1gb/4154/) confirms 6.3×5.4 mm and mass-production status. At a 14.3 Hz coupling pole it contributes little in the useful band. Leakage and plug/switch-on transients must be checked on the actual assembly.

J7 **Same Sky SJ1-3533NG** is a three-contact 3.5 mm stereo jack: **tip=HP_AC, ring=protected ground, sleeve=NC**. Ordinary shared-sleeve stereo headphones connect the two capsules in series through their internal sleeve junction. The left/right electrical polarities are opposite; this is acceptable for binaural ARDF listening. The receiver does not supply DC through them. Mono plugs, powered headset inputs and bridged external equipment are not the specified load. [Manufacturer connector drawing](https://jp.sameskydevices.com/product/resource/sj1-353xng.pdf) was checked against standard footprint T/R/S pads.

## First-order noise and power

At the weak-signal setting, 300 K and 1 kHz, referred to one **differential raw pair**:

| Contribution | Calculated density |
| --- | ---: |
| Two duty-averaged QSD source resistances | 3.67 nV/√Hz |
| Two OPA2320 voltage-noise sources | 12.02 nV/√Hz |
| OPA2320 current noise through source impedance | 0.00035 nV/√Hz |
| First-stage feedback/gain resistors | 2.58 nV/√Hz |
| RSS first-stage total | **12.83 nV/√Hz** |

OPA voltage noise dominates this simplified check; low current noise and MOS inputs avoid an obvious source-loading mistake. Conservatively referring the phasing op amp's 60 nV/√Hz noise-gain allowance through the first gain gives approximately 5.48 nV/√Hz, and a four-resistor allowance approximately 2.95 nV/√Hz. The 9 nV/√Hz TS922 summer/driver follows substantial signal gain, so it is secondary at the weak setting. Reference noise, 1/f noise, switch noise folding and real antenna losses are not modeled as a complete receiver noise figure. Attenuated settings intentionally trade sensitivity for headroom.

All M4 parts use `3V0_A` and `BATT_PROT_N`. C35/C36, C48–C50 provide **100 nF at each IC**; C37=1 µF and C51=10 µF provide local bulk. M1's single TPS7A2030 LDO, charger/protection and analog/clock boundaries are unchanged. Typical M4 idle current estimate is **8.41 mA**: four OPA channels 5.8 mA, TS912 dual 0.4 mA, TS922 dual 2 mA, reference buffer 0.06 mA and divider 0.15 mA. Allow **12 mA quiescent plus approximately 3 mA tone-dependent current** for M4 pending measurement. This is additional to M3's 5–10 mA allowance and earlier loads, comfortably below the main LDO/switch ratings while regulated. It is not a measured battery-life calculation.

## Concrete parts and reproducibility

Manufacturer lifecycle/catalogue information was checked on 2026-10-08; exact fields, known supplier identifiers, datasheets and notes are in [BOM_M4.csv](../hardware/BOM_M4.csv). Unknown supplier codes remain blank. TI and ST list the selected amplifiers Active; ST lists SO8 variants in volume production. The [Bourns part](https://www.mouser.com/en/ProductDetail/Bourns/PDB182-K420K-103A2?qs=HVbQlW5zcXWpDtp7pu4gfg%3D%3D) was available in ordinary small quantities; distributor stock is only a snapshot. Procurement is not restricted to one distributor.

| References | Concrete parts | Footprints |
| --- | --- | --- |
| U7/U8 | TI OPA2320AID | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` |
| U9 | ST TS912IDT | same SOIC-8 |
| U10 | ST TS922IDT | same SOIC-8 |
| U11 | TI TLV9001IDBVR | `Package_TO_SOT_SMD:SOT-23-5` |
| R35/R36/R38/R39 | Yageo RT0805BRD072K2L, 2.2 kΩ, 0.1% | `Resistor_SMD:R_0805_2012Metric` |
| R37/R40 | Yageo RT0805BRD07442RL, 442 Ω, 0.1% | same 0805 |
| R51/R52 | Yageo RT0805BRD0710KL, 10 kΩ, 0.1% | same 0805 |
| R43–R50 | Yageo RC0805FR-0715K8L, 15.8 kΩ, 1% | same 0805 |
| Remaining resistors | Yageo RC0805, 1%; exact MPNs in BOM | same 0805 |
| C40–C43 | KEMET C0805C103G5GACTU, 10 nF/50 V, 2% C0G | `Capacitor_SMD:C_0805_2012Metric` |
| C44 | KEMET C0805C182G5GACTU, 1.8 nF/50 V, 2% C0G | same 0805 |
| C45 | KEMET C0805C473K5RACTU, 47 nF/50 V, 10% X7R | same 0805 |
| Bypass / C46 | Existing Murata/KEMET families, exact MPNs in BOM | same 0805 |
| C47 | Nichicon UWT1A101MCL1GB, 100 µF/10 V/20% | `Capacitor_SMD:CP_Elec_6.3x5.4_Nichicon` |
| RV3 | Bourns PDB182-K420K-103A2, dual 10 kΩ A2 | external; no board footprint; J6/J8 harnesses |
| J6/J8 | Harwin M20-9990346, 1×3 /2.54 mm | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` |
| J7 | Same Sky SJ1-3533NG | `Connector_Audio:Jack_3.5mm_CUI_SJ1-3533NG_Horizontal` |
| TP15/TP16 | VREF_AUDIO / AUDIO_SUM bare pads | `TestPoint:TestPoint_Pad_D2.0mm` |

Standard KiCad symbols/footprints are used where available. `ardf80-m4.kicad_sym` adds three exact-part aliases using standard op-amp geometry and manufacturer pinouts; it does not change pin electrical types or ERC rules. TS912 and the connector/pot/passive symbols are standard. No new footprint is invented. SOIC and 0805 keep assembly convenient; SOT-23-5 is used only for the small reference buffer. Equivalent capacitors/resistors are allowed with the specified tolerance/dielectric/rating. A pot replacement must retain two 10 kΩ tracks, **10% midpoint taper**, low residual resistance and the documented pin order; a linear or generic A-taper replacement is not electrically qualified.

## Later PCB guidance and hardware acceptance

Keep QSD, sampling capacitors and U7/U8 compact and symmetrical. Place the phasing R/C pairs together, away from master/select clock paths. Keep protected RF ground continuous; do not run headphone or digital return currents through the loop/input area. Place bypass capacitors directly at supply pins. Give VREF_DIV and the buffered reference quiet short routes; keep RF gang wiring short and separate from AF wiring. Keep headphone output/cable and clock edges away from W1 and the high-impedance raw nodes. Retain M3 series edge damping and M1 analog/clock supply boundaries. No shielding can or elaborate filter is added.

On the first assembly, qualify:

- Loop L/Q/shield gap, coupling and resonant centre/loaded bandwidth throughout attenuation, including real pot/harness capacitance.
- Raw common-mode settling, I/Q amplitude/phase, sampling pole and offset with normal clocking; verify selected lower sideband and ≥10 dB image rejection over 700–1400 Hz.
- Actual pot law/gang tracking, monotonic listening response and practical strong-signal range; check every active-stage headroom using the documented cases and beyond them.
- Reference noise/settling, op-amp stability, audio response, headphone power/distortion/leakage and plug/startup transients at battery/temperature corners.
- Current, antenna clock/audio feedthrough, M3 startup/alignment/warm-up/outdoor drift, and the existing M1 NTC/protection review questions.

No unresolved connectivity error remains. These are hardware qualification questions, not measured facts. V/R electronics/pushbutton, PCB placement/routing, antenna frame/enclosure and all mechanical CAD remain deferred. There is no AGC, MCU, firmware, display, PLL/DDS, mode system or extra user control.

## Validation and intentional ERC warnings

Validation uses **KiCad 10.0.6**. The complete six-sheet hierarchy opens in Eeschema without parse or missing-library errors. CLI exports BOM, XML netlist and six-page schematic PDF successfully. Pin-to-pad audits cover every board component, exact new op-amp pin maps, jack contacts and both external pot harness orders. The native empty PCB has zero footprints, tracks or zones and is unchanged.

ERC with **all checks enabled** reports **0 errors, 3 warnings, 0 exclusions**. All three are `footprint_filter`: an empty assigned footprint does not match the standard pot symbol's `Potentiometer*` filter:

1. **RV1**, existing external tuning potentiometer: included in purchasing BOM, excluded from board, connected through J5; its mechanical mounting is deferred.
2. **RV3A**, external RF gang: part of one purchased dual pot, excluded from board, connected through J6.
3. **RV3B**, the same external pot's AF gang: connected through J8; KiCad reports its separate schematic unit independently.

These warnings are retained, not suppressed. Assigning a guessed PCB footprint would misrepresent the external controls and prematurely fix mechanical design. No other warning is accepted. M1 power retains its original clean circuit; its historical exports and all earlier milestone exports remain unchanged.

From the repository root:

```sh
python3 scripts/calculate-m4.py
python3 scripts/verify-m4.py
sha256sum -c docs/validation/reference.sha256
```

Outputs go to ignored `build/m4/`. Committed review artifacts are in [validation/m4/](validation/m4/): `calculations.json`, `erc.json`, `erc.rpt`, `netlist.xml`, `BOM_M4.csv`, `schematic.pdf` and `summary.json`. Refresh with `python3 scripts/verify-m4.py --output docs/validation/m4`, then copy its BOM to `hardware/BOM_M4.csv`. The verifier checks all existing pin connections against M3, permitting only the two specified RF-divider changes, exact new-component scope, metadata, footprints, calculations and unchanged source hashes/paths. Historical M1–M3 verifiers are for their respective checkouts.

All five immutable `reference/` files retain their recorded SHA-256 hashes and paths. M4 ends here at schematic implementation and reviewable calculations; it does not begin M5.
