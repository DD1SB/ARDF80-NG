# Block interfaces — through Milestone 6

## Sheet plan for KiCad

All six native sheets exist under `hardware/kicad/`. `01_power` circuitry remains unchanged from M1; M6 updates J1 footprint metadata. `02_antenna_rf` retains M2 loop/tuning/coupling and adds M5 E-antenna, momentary V/R and reserved-winding injection. `03_vfo_clock` implements the analog VFO, buffer and Johnson divider and is unchanged from M3. `04_qsd_baseband` retains the passive QSD and adds one RF attenuation gang plus high-impedance differential preamplifiers. `05_audio` implements fixed phasing, summing/filtering, the ganged AF attenuation, reference and headphones. M5 completes V/R direction sense. M6 implements the in-loop mechanical envelope and PCB placement without routing; receiver features are frozen.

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
| `RF_P` | J4 pin 3 → J6 pin 3 / RV3A CW terminal 3 | Floating W_RX start; RF divider hot end |
| `RF_N` | J4 pin 4 → U4 pin 9/2A | Floating W_RX finish; opposing RF polarity |
| `RX_ATT_P` | RV3A wiper 2 / J6 pin 2 → U4 pin 7/1A and R15 | Attenuated RF input, biased near 1.5 V |
| `QSD_S0` | U5 pin5 → R29/220Ω → U4 pin14; TP5 | 3.0 V CMOS select, 100 kΩ pulldown |
| `QSD_S1` | U5 pin9 → R30/220Ω → U4 pin 2; TP6 | 3.0 V CMOS select, 100 kΩ pulldown |
| `I_BB_P`, `I_BB_N` | U4/C16/C17 → TP8/TP9, U7 pins 3/5 | I+, I−; internal raw samples, MOS inputs only |
| `Q_BB_P`, `Q_BB_N` | U4/C18/C19 → TP10/TP11, U8 pins 3/5 | Q+, Q−; internal raw samples, MOS inputs only |
| `I_PRE_P`, `I_PRE_N` | U7 pins 1/7 → sheet 05 I LP difference amplifier | Differential gain 10.955; common-mode gain one |
| `Q_PRE_P`, `Q_PRE_N` | U8 pins 1/7 → sheet 05 Q HP difference amplifier | Same gain/load philosophy as I |
| `QSD_VCM` | Passive half-supply divider; TP7 | Nominal 1.5 V reference; high-Z consumers only |

`LOOP_W1_P` is internal to sheet 02: J4 pin 1 and the upper ends of C11, CT1 and R12. J4 pin 2 and their lower ends are protected system ground. W1 is external and lies across this parallel tuning/damping circuit. A six-turn W1 / one-turn W_RX is the initial coupling hypothesis; no PCB transformer is fitted.

The clock **S1,S0** progression is **00 → 01 → 11 → 10**, four equal slots. Both select signals are 50% duty at receive frequency (3.500–3.620 MHz), in quadrature. Each decoded slot is 25%; the two banks give each storage capacitor 50% total sampling duty. M3 implements the analog 14.000–14.480 MHz source and Johnson /4 divider before these ports; M2 pin/phase mapping remains unchanged. TI's input limits at this supply are VIH≥2.0 V, VIL≤0.8 V. TP5/TP6 and TP12 permit high-impedance probing. U5 now drives the selects: do not attach a competing external clock, drive an unpowered board or use 5 V logic.

The four amplified ports now connect to sheet 05; only the root `QSD_VCM` export retains its explicit NC. Under normal clocking, raw outputs have approximately 1.5 V common mode. The original conditional unity-coupling calculation gives approximately 413 Ω per output in differential signal mode (826 Ω per pair), and a 1.43 kHz pole with 270 nF. The M4 RF divider changes source resistance: approximately 1.45 kHz at maximum sensitivity and about 229 Hz at an intermediate setting in the nominal model. These are not measured values. The floating input's common-mode impedance is higher; U7/U8 use low-bias MOS inputs with no ground shunts. `QSD_VCM` is not a buffered rail (5 kΩ DC divider impedance) and remains unloaded by M4. Only the selected pair charges with static controls; clocking is required for all four outputs to settle.

See [MILESTONE_2.md](../docs/MILESTONE_2.md) for preserved pin/phase mapping and [MILESTONE_4.md](../docs/MILESTONE_4.md) for the attenuation-dependent source model, high-impedance amplification and fixed lower-sideband selection.

### Implemented audio connections (internal to sheet 05)

| Net | Meaning |
| --- | --- |
| `VREF_DIV` | Bypassed 10 kΩ/10 kΩ half-supply divider; U11 input only |
| `VREF_AUDIO`, TP15 | Buffered approximately 1.5 V audio reference; independent of QSD_VCM |
| `I_LP`, `Q_HP` | TS912 difference-amplifier outputs, complementary 1007 Hz LP/HP |
| `AUDIO_SUM`, TP16 | Equal positive I/Q sum, lower RF sideband; 4.7/branch and 1881 Hz LP pole |
| `AF_HP` | After C45/47 nF; feeds RV3B CW end; 339 Hz nominal HP with 10 kΩ track |
| `AF_LEVEL` | RV3B wiper; high-impedance headphone input |
| `HP_DRIVER` | TS922 output; audio gain 51, DC gain one, before 47 Ω isolation |
| `HP_AC` | After 100 µF output DC block; J7 tip |

Nominal complete weak-setting response is approximately −3 dB at 274/1471 Hz and −6 dB at 178/2005 Hz, including the QSD pole and fixed phasing response. No separate AF volume control or filter switch exists.

### Implemented momentary control

SW2 is a physical DPDT momentary button on sheet02; no `SENSE_SW` voltage interface or digital input is needed. M3 uses `TUNE_V` internally. M4 attenuation uses two passive potentiometer gangs, without a control-voltage interface, AGC or digital control.

## Mechanical external connections

- J_USB: USB-C charge input
- J_BATT: insulated pre-tabbed 1S18650 pack, keyed JST-PH; rear service hatch
- J_LOOP: J4, external W1/W_RX and gapped shield; W_VR injection at pins5/6
- J_SENSE: E-field whip connection
- J_HP: 3.5 mm stereo headphone jack, capsules intended in series where practical

M1 concrete references are **J1 = J_USB** and **J2 = J_BATT**. J1 is GCT USB4105-GF-A; J2 is JST B2B-PH-K-S (pin 1 cell positive, pin 2 raw cell negative). **M2 J4 = J_LOOP**, Harwin M20-9980446 or an equivalent ordinary 2×4/2.54 mm header. **J7 = J_HP** uses XKB PJ-324M0 / LCSC C2884986 in the current Rev-A release, replacing the original M4 Same Sky jack; see [controlled substitution review](../docs/J7_PJ324M0_REVA.md). **M5 J9 = J_SENSE**, Harwin M20-9990246 1×2/2.54 mm: pin1=E_ANT whip, pin2=protected-ground counterpoise.

**J3 is DNP**, a 1×3, 2.54 mm optional future external clock-regulator connection: pin 1 `BATT_SW`, pin 2 `BATT_PROT_N`, pin 3 `3V0_CLK`. Remove R11 before supplying pin 3 from any separate regulator. No second regulator is implemented or populated.

| J4 pin | External assignment | Current connection |
| --- | --- | --- |
| 1 / 2 | W1 start / finish | `LOOP_W1_P` / protected ground |
| 3 / 4 | W_RX start / finish | `RF_P` / `RF_N`, floating DC-biased pair |
| 5 / 6 | M5 W_VR start/dot / finish | `VR_WIND_HI` via SW2 to switched local supply / `VR_WIND_LO` Q5 collector |
| 7 | Gapped electrostatic shield | `BATT_PROT_N`, single-point connection |
| 8 | Spare | NC |

The shield MUST have a gap; never connect it into a shorted turn. Never connect shield or test ground to `BATT_RAW_N`. M6 defines indexed frame grooves, shield gap, winding/foil positions and a ≤80 mm paired harness through the left strut. Physical L/Q remain unmeasured.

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

RV1 is directly PCB-mounted **Bourns PDB181-K420K-103B, 10 kΩ linear**, after the M6 mechanical correction. J5 is a **DNP, board-excluded historical terminal map**: 1=`TUNE_FLOOR`/CCW, 2=`TUNE_WIPER`, 3=`VFO_3V`/CW. There is no ground contact and no fitted tuning harness. Original pin nets and analog tuning law remain; CW raises frequency. Its common-face geometry with RV3 is specified below.

CT2 sets the fully-CW high endpoint; RV2 sets the fully-CCW low endpoint/span. These are the two frequency alignment controls; M5 adds one internal V/R balance trimmer RV4. There is no digital tuning control or additional operator knob. All U5 asynchronous controls are tied HIGH; its two clocks share TP13's master net. Use existing TP5/TP6 for S0/S1, not duplicate pads. The required progression stays **S1,S0=00→01→11→10**; absolute startup phase is arbitrary.

See [MILESTONE_3.md](../docs/MILESTONE_3.md) for supply/timing compatibility, exact U5 pinout, calculations and clock qualification. These connections and the complete M3 sheet remain unchanged through M5.

M4 selects the lower RF sideband. For full carrier-band coverage at a 1 kHz beat, the current construction alignment targets are **14.484 MHz master fully CW (CT2)** and **14.004 MHz fully CCW (RV2)**. LO/select frequency is then 3.501–3.621 MHz; carrier frequency is LO minus 1 kHz, giving 3.500–3.620 MHz. The same two controls and circuit remain; the M4 script verifies the conditional M3 tolerance envelope at these offset targets. Ranges earlier in this document describe the original M3 zero-beat targets.

## Implemented M4 attenuation and headphones

RV3 is **one physical Bourns PDB182-K420K-103A2**, dual 10 kΩ A2/10%-midpoint audio taper. Its A/B schematic units share the same part reference. CW raises level/sensitivity; CCW reduces it. It is included once in purchasing BOM and **mounted directly on the receiver PCB immediately behind the front panel near QSD/coupling**. Footprint `ARDF80:Potentiometer_Bourns_PDB182_K420K` maps nearest-shaft R1 to RF pads1/2/3 and rear R2 to AF pads4/5/6. J6/J8 are DNP and board excluded; no external RF attenuation harness is allowed. Current corrected ERC has no warnings; no check is disabled or excluded.

| Header pin | RV3 terminal | Net / assignment |
| --- | --- | --- |
| J6.1 | 1, gang A CCW | `RF_N`, floating W_RX finish |
| J6.2 | 2, gang A wiper | `RX_ATT_P`, attenuated U4 input and R15 bias |
| J6.3 | 3, gang A CW | `RF_P`, W_RX start |
| J8.1 | 4, gang B CCW (manufacturer 1′) | `VREF_AUDIO` |
| J8.2 | 5, gang B wiper (2′) | `AF_LEVEL` |
| J8.3 | 6, gang B CW (3′) | `AF_HP` |

J6/J8 retain historical Harwin M20-9990346 terminal-map symbols but **must not be assembled or routed as harness headers**. **Neither map has a ground terminal.** RF terminals float near 1.5 V; audio return is buffered 1.5 V. Use short PCB traces at the dual pot; its effective stray capacitance and clock feedthrough require hardware qualification. The earlier 20 pF model allowance is not permission for a long RF harness. Do not ground RF_N or connect pot electrical terminals to its case. Verify the physical CW/wiper assignment from the drawing before wiring; polarity is not inferred from which side of the pot is viewed.

The modeled 1 kHz level reductions are about 11.6/21.7/43.5/66.0/76.8 dB at 90/75/50/10/5% CW travel. With 1% maximum residual in both gangs, the endpoint range is 77.7 dB; actual taper/feedthrough and useful range require qualification. Loading changes modeled loop Q approximately 22.7–27.8 with fixed R12=18 kΩ. The first gang attenuates before QSD/amplification, the second before headphone gain.

| J7 contact | Implemented net | Headphone meaning |
| --- | --- | --- |
| 5, TIP | `HP_AC` | AC output after 47 Ω /100 µF |
| 1, RING + threaded bushing | `BATT_PROT_N` | Capsule-series return; insulated from enclosure foil |
| 2, SLEEVE | Explicit NC | Headphones' internal shared junction connects capsules in series |
| 3, SLEEVE normally closed switch | Explicit NC | Opens from pin 2 with plug inserted |
| 4, TIP normally closed switch | Explicit NC | Opens from pin 5 with plug inserted |

Use ordinary passive stereo headphones approximately 2×32 Ω, shared sleeve; their effective series load is 64 Ω. Electrical polarity between capsules is opposite. No DC is intentionally supplied to them. The design driver allowance is 0.8 V peak into 111 Ω total, about 1.66 mW delivered to the pair; power/distortion/stability and plug transients must be measured. There is no extra user volume control. V/R is implemented in sheet02. M6 adds PCB placement and mechanical fit interfaces, without copper routing.

## Implemented M5 E-antenna and injection interface

| Connection | Electrical requirement |
| --- | --- |
| J9.1 E_ANT | Short 20–22 cm-class whip assumption; high-Z gate feed through low-C D4 and R58=1 kΩ; no long coax; no gate test pad |
| J9.2 | BATT_PROT_N counterpoise; never raw cell negative |
| J4.5 W_VR start/dot | VR_WIND_HI; pressed SW2 connects to locally bypassed VR_3V; released open |
| J4.6 W_VR finish | VR_WIND_LO; Q5 collector; winding supplies the cascode current |
| W_VR | One three-turn insulated winding, same mean area/axis as W1; no connection to W1/W_RX/shield. Nominal L≈5.625 µH/M≈9 µH at assumed k=.8, not measured |
| SW2 | TL2230OAF140 momentary DPDT: REST1–2/4–5,1/4 NC; PRESS2–3/5–6; powers stage and connects winding return. No latch/debounce |
| RV4 | One INTERNAL 1 kΩ balance rheostat; pins2/3 grounded; pin1 through 68 Ω to Q4 emitter; maximum resistance=minimum injection |
| TP17 | VR_3V local switched supply; DC probe |
| TP18 | E_BUFFER Q3 source DC; current≈Vs/1 kΩ; do not use a long RF probe lead during field alignment |

Dots: W1 start=J4.1 and W_VR start=J4.5, same winding circulation viewed from the same face. Reverse only J4.5/J4.6 if the intended front/rear sense reverses. W_RX/QSD/clock mapping remains unchanged. Align CT1 in normal magnetic mode with all windings fitted, then RV4 for rear audio minimum while holding the button in a distant stable transmitter field. Whip/counterpoise and operator/environment affect amplitude/phase; actual rear-null depth is unmeasured.

The former one-turn auxiliary suggestion is replaced by the calculated three-turn M5 electrical requirement; M6 defines the frame/winding geometry concept; construction and RF qualification remain physical-prototype work. Full device-spread, phase/loading/current assumptions and complete receiver qualification questions are in [MILESTONE_5.md](../docs/MILESTONE_5.md). No further receiver feature is planned before prototype hardware.

## Corrected M6 physical interfaces

PCB mm from top-left (+X right/+Y down), origin(100,100); CAD centre (0,0), +Y up, F.CuZ0. PCB **40 ×160 ×1.6 mm**, two layers; no tracks/vias/pours. The previous90 ×100 floorplan was rejected because the enclosure is the one-hand grip inside the loop.

| Interface | Corrected position / requirement |
| --- | --- |
| RV1 frequency | Direct PCB PDB181-K420K-103B,10k linear; anchor(36.4,28),−90°; J5 DNP/board-excluded map |
| RV3 attenuation/level | Direct PCB PDB182-K420K-103A2, anchor(36.2,54),−90°; RF1/2/3,AF4/5/6; J6/J8 DNP/excluded; no RF flying wires |
| Common shaft line | CAD X20/Z12.5,+X; RV1Y52,RV3Y26;26 mm spacing; identical6 mm18-tooth shafts/20 mm projection and18 mm knobs |
| SW2 V/R | Off-board TL2230OAF140, no PCB footprint; cap CAD(−12,34,26), adjacent broad thumb face, not rotary axis |
| J10 switch harness | PCB(7,48);1=SW2.2/3V0_A,2=SW2.3/VR_FEED,3=SW2.5/VR_WIND_HI,4=SW2.6/VR_3V;≤25 mm secured wires;1/4 switch contacts remainNC |
| J4 loop | (13,5), upper end;≤55 mm paired leads to110° keyed comb;6W1/1W_RX/3W_VR and pin/polarity assignments unchanged |
| J9 E antenna | (29,7), upper near gate;≤20 mm feed to CAD(12,84,18) whip base |
| J7 headphone | (−0.25,154.3),0°,lower-left; PJ-324M0 body-front/barrel datum; pin5 HP_AC, pin1 protected GND, pins2/3/4 NC; series2×32Ω |
| J1 USB-C | (36.2,146.5),+90°,lower-right service exit; bottom-facing plug would hit loop |
| J2 pack /RT1 | J2(35,136),RT1(20,115.5),bothF.Cu; insulated longitudinal18650 above low-profile parts; no spring contacts |
| SW1 retained power | (38,119),+90°,recessed side service slide |
| Alignment access | CT1(9,22),CT2(9,67),RV2 screw(8.955,78.65),RV4 screw(16.955,36.15);Ø5 mm cover access |
| TP4 shield ground | (30.5,153.8),removable enclosure foil lead; separate loop foil6 mm gap90°/singleJ4.7 return |
| Mounting holes | FourØ3.2NPTH: (4,4),(36,4),(4,142),(36,156); non-copper keepouts |

Case **47 ×168 ×33 mm** and18650 centre CAD(0,−35.5,12.9) fit inside219.6 mean/228 frame/208 clear-ID loop. Both pots exit one narrow longitudinal control face; V/R is laterally offset on the adjacent thumb face. Four insulating end forks preserve central grip and serviceable loop attachment. Five backside LDO/bypass parts only; future B.Cu ground continuity is required, not implemented.

**Footprint correction:** priorRV3 pad numbers were mirrored relative to manufacturer shaft-side view. Labels1↔3/4↔6 are corrected; lands, circuitry and CW-louder intent remain. Actual part fit/CW law, hand reach, thermal contact and RF behaviour need physical qualification. See [M6](../docs/MILESTONE_6.md) for exact drawing conventions, plug/cell envelopes, shield/service rules and routing constraints.

## M7C released Rev-A PCB interfaces

**CONFIRMED BY DESIGN/DRC:** complete native routing, zero global unrouted/ERC/DRC issues, independent all-pad parity; final three protected-ground zones and five localized RF/VFO exclusions. M7A/M7B track geometry and every corrected-M6 mechanical anchor remain frozen. Two LDO ground stitches and prototype/service legends are the only conductive/legend additions. Historical “future copper” statements above describe their milestone snapshots.

J2.1positive/J2.2raw negative; USB shell, TP12 and TP4 protected ground; **TP1 is USB5V**, not a ground reference. J4.7 is the sole external gapped-loop-shield terminal. TP4 is the sole deliberate removable enclosure-foil lead/contact. Keep foil clear of raw cell metal and at least **3 mm from the complete J7 body/barrel/nut**: its bushing is protected ground, but must not form a second foil bond; sleeve pin2 stays floating. Four mounting holes remain isolated NPTH with insulating forks. Inspect physical shield/pack wiring independently of PCB DRC.

J10 four wires pair1/2 and3/4 where compatible with switch terminals, restrained≤25 mm at the unchanged thumb exit. No PCB SW2 or extra filter. RV1/RV3 remain direct-mounted and collinear, headphone tip/ring series64 Ω, lower-left; charging USB lower-right. Alignment access remains CT1/CT2/RV2/RV4 through frozen cover holes.

[Release files](fabrication/rev-a/README.md), [BOM_REVA.csv](BOM_REVA.csv) and generic positions define final assembly. CPL lower-left,+Xright/+Yup differs from original upper-left plot datum by+160 mmY; native rotations must be checked against the assembly service's tape/library convention. JLC convenience files contain a known-ID subset, not all parts. [Bring-up](../docs/BRINGUP_REVA.md) and [acceptance](../docs/ACCEPTANCE_REVA.md) define unmeasured hardware gates. No hardware order is made.

Current [service legends](../docs/REVA_SERVICE_PATCH.md) are verified against the frozen XML/native pads: J2 `1 CELL+ / 2 CELL-RAW`; J4 `1 W1• / 2 W1 / 3 WRX1 / 4 WRX2 / 5 WVR• / 6 WVR / 7 SHLD / 8 NC`; J9 `1 E-ANT / 2 GND`; J10 `1 3V_A / 2 VR_F / 3 VR_W / 4 VR_3V`. J7 Fab maps ring/bushing protected GND, floating sleeve, unused switches and tip HP_AC. B.Silk service text is read after rear-cover removal; fuller B.Fab tables are separate assembly pages. Battery CAD centre is now (0,−33.8,12.9), with a +1.7 mm local pocket/hatch shift and 2.00 mm nominal J7 end gap. RT1, PCB, controls, alignment holes and jack/foil geometry stay fixed. Earlier coordinate sections remain milestone snapshots.
