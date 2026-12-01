# Power block — implemented Milestone 1

The complete circuit is `hardware/kicad/01_power.kicad_sch`, electrically unchanged through M6; only J1 footprint metadata changes in M6. The historical M1 purchasing list is [BOM_M1.csv](../hardware/BOM_M1.csv); [BOM_M6.csv](../hardware/BOM_M6.csv) includes the current complete project. M2 powers U4/local bypass from `3V0_A`; M3 powers its buffer/divider from `3V0_CLK` and adds a local 10 Ω / 10 µF / 100 nF quiet VFO feed. M4 powers the baseband/audio/reference chain from `3V0_A` with bypassing at every IC. M5 adds a button-switched 47 Ω /10 µF /100 nF V/R branch from `3V0_A`, with no intentional steady released-mode load. No second regulator is added. M6 placed the components; M7A/M7B routed them and M7C freezes final copper/thermal review. Historical layout requirements below are now implemented; hardware thermal/protection questions remain open. See [MILESTONE_3.md](MILESTONE_3.md) for the 5–10 mA M3 allowance and [MILESTONE_4.md](MILESTONE_4.md) for M4's approximately 8.4 mA typical idle estimate, 12 mA idle allowance plus approximately 3 mA signal-dependent allowance. These are additional loads, not measured battery-life figures.

## Architecture

```text
USB-C J1, 5 V
  -> U1 TP4056, RPROG = 3.3 kΩ, approximately 0.364 A nominal
  -> 1S, 4.2 V-charge Li-ion cell at J2
  -> U2 DW01A + Q1 FS8205A low-side protection
  -> SW1 physical receiver switch
  -> U3 TPS7A2030PDBVR, fixed 3.0 V
  -> 3V0_RX
       -> R10, 0 Ω / 0805 -> 3V0_A   + C9, 1 µF
       -> R11, 0 Ω / 0805 -> 3V0_CLK + C10, 1 µF
```

Protection switches the **negative return**, not the positive conductor. All USB, charger, LDO and future receiver ground connections use `BATT_PROT_N`.

| Net | Implemented meaning |
| --- | --- |
| `USB_5V` | USB input; U1 VCC/CE, NTC divider and status LEDs |
| `BATT_PROT_P` | U1 BAT, J2 cell positive and SW1 input; unswitched |
| `BATT_RAW_P` | Descriptive cell-positive alias of `BATT_PROT_P`, not a second copper net |
| `BATT_RAW_N` | J2 cell negative; U2 GND and C4 return; Q1 S1 only |
| `PROT_D_COMMON` | Q1 pins 2 and 5; internal common drain, also wired together |
| `BATT_PROT_N` | Q1 S2; protected system/USB ground |
| `BATT_SW` | SW1 output; U3 VIN/EN and optional J3 input |
| `3V0_RX` | U3 output before distribution links |
| `3V0_A`, `3V0_CLK` | Separate nets after their links; no second regulator |

Never bridge `BATT_RAW_N` to `BATT_PROT_N` through a pour, shield, test connection or sensor return. J2 pin 1 is positive, pin 2 raw negative; check actual cell cable polarity independently of its connector housing.

## FoxIdent reconciliation

The immutable EasyEDA Pro archive's `BatterySupply` sheet was inspected directly, including device metadata, symbols, wires and footprints. M1 retains its UMW TP4056, PUOLOP DW01A, FUXINSEMI FS8205A and Vishay NTC variants. Passives move from the source's largely 0603 packages to ordinary 0805 parts.

| Function | FoxIdent source | M1 |
| --- | --- | --- |
| Charger | U2 TP4056, C725790 | U1 TP4056, ESOP-8 with grounded pad 9 |
| RPROG | R7 1.2 kΩ, plus later minimum-resistance note | R3 **3.3 kΩ, 1%** |
| TEMP feed | R2 4.7 kΩ | R4 4.7 kΩ |
| NTC parallel resistor | R3 51 kΩ | R5 51 kΩ |
| NTC | U1 NTCS0805E3103JMT | RT1, same MPN |
| Protection VCC feed | R9 100 Ω | R8 100 Ω |
| Protection bypass | C4 100 nF to raw negative | C4, same topology |
| VM sense resistor | R8 47 kΩ to protected negative | R9 **47 kΩ**, retained |
| Protection FET | Q1 FS8205A, C908265 | Q1 **six-pin SOT-23-6**, same device |
| Receiver regulator | AP2112K-3.3 | U3 **TPS7A2030PDBVR**, 3.0 V |
| USB connector | SHOU HAN TYPE-C 16PIN 2MD(073) | GCT USB4105-GF-A, standard footprint |
| Receiver switch | SHOU HAN SK12D07VG3 | C&K JS102011SAQN, standard footprint |

The initial candidate BOM's SOP/TSSOP-8 FS8205A description was ambiguous. Actual source **C908265 is SOT-23-6**: S1=1, D-common=2/5, S2=3, G2=4, G1=6. A project symbol implements this mapping; an eight-pin 8205A is not footprint-compatible. See the manufacturer's [FS8205A datasheet](https://atta.szlcsc.com/upload/public/pdf/source/20201027/C908265_C6F1A5E0FB14735EF799FEF607A99450.pdf).

U2 pin 1 OD drives Q1 G1/pin 6; U2 pin 3 OC drives Q1 G2/pin 4. U2 pin 2 **CS** in KiCad is **VM** in the source. U2 pin 6 and its VCC bypass return use raw negative. TD/pin 4 remains unconnected.

**Protection review question:** the supplied [DW01A typical circuit](https://atta.szlcsc.com/upload/public/pdf/source/20190109/C351410_3E9B9491D1909DF24C48D1B9CD871392.pdf) uses **1 kΩ** from VM to system negative, while the proven FoxIdent archive uses **47 kΩ**. M1 preserves the source value. Before hardware release, confirm the field-used population and measure overcurrent, short-circuit and charger-detection/recovery behavior with the selected device. ERC cannot validate thresholds or timing.

## USB and charging

R1/R2 are separate **5.1 kΩ, 1%** CC pull-downs. All four VBUS contacts are joined; all ground contacts and shell tabs go to protected ground. Data and SBU contacts have explicit NC markers. [GCT USB4105](https://gct.co/connector/usb4105) replaces the source connector mechanically while retaining its power topology.

R3 is **Yageo RC0805FR-073K3L, 3.3 kΩ, 1%**. Nominal `Icharge = 1200 / 3300 = 0.364 A`; actual current includes IC tolerance and thermal regulation. Do not fit the old 1.2 kΩ / approximately 1 A population. CE is tied to USB_5V. C1 connector bulk, C2 local input and C3 BAT bypass are each 10 µF/16 V. U1 exposed pad 9 goes to protected ground. See the [selected UMW charger datasheet](https://atta.szlcsc.com/upload/public/pdf/source/20260112/BFDDE94816D572E50DF64828AB6A22F7.pdf).

D1 red/D2 green and their 1 kΩ resistors are USB-only charging/completion indicators. There is no USB data enumeration, PD negotiation or source-current detection; use a **5 V charging adapter capable of at least 0.5 A**.

There is no load-sharing circuit or automatic interlock. SW1 is downstream of protection, allowing charging with receive off. Keep **SW1 off while charging**, since receive loads can affect termination. Receiver noise/performance measurements assume USB is disconnected.

## NTC supervision

RT1 is **Vishay NTCS0805E3103JMT**, 10 kΩ at 25 °C, 5% resistance tolerance, B25/85=3570 K. R4 feeds TEMP through 4.7 kΩ from USB; RT1 and R5=51 kΩ are in parallel from TEMP to **protected ground**. This copies the source; TEMP is not grounded to disable supervision.

```text
TEMP / USB_5V = (RT1 || 51 kΩ) / (4.7 kΩ + RT1 || 51 kΩ)
```

The ratio is approximately **0.640 at 25 °C**. Applying nominal 80%/45% TEMP limits to a nominal B-value approximation gives about **29.8 kΩ / 4.16 kΩ**, or **0.1 °C / 48.6 °C**. These are calculated indications, not guaranteed or measured trip temperatures. Resistor, NTC and IC tolerances and mounting matter. Check the actual [Vishay resistance curve](https://www.vishay.com/docs/29044/ntcs0805e3t.pdf) against the selected cell's charging limits.

**Mechanical/thermal review question:** RT1 must reliably track cell temperature and be isolated from charger self-heating. M1 retains its 0805 footprint; the corrected M6 places RT1 on F.Cu beneath the insulated cell with a defined compliant thermal pad, but thermal response remains unqualified. A TEMP short to ground disables sensing by TP4056 behavior, so this is not independent fail-safe protection. Verify both temperature endpoints and assembled coupling before charging a prototype; an arbitrary NTC or a 0–45 °C cell cannot be assumed to match the retained network.

## Low-noise receiver supply and separation

U3 is **Texas Instruments TPS7A2030PDBVR**, fixed 3.0 V, SOT-23-5 DBV. VIN/pin 1 and EN/pin 3 use BATT_SW; GND/pin 2 uses BATT_PROT_N; pin 4 NC remains unconnected; OUT/pin 5 is 3V0_RX. C5/C6 at the input and C7/C8 at the output each provide **4.7 µF + 100 nF**. The [TI datasheet](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) specifies 300 mA maximum output and **1 µF nominal output capacitance** in its recommended operating table; the stability footnote requires **at least 0.47 µF effective output capacitance** (Rev. H, July 2024); account for ceramic DC bias and thermal limits.

Regulation is lost as the cell approaches LDO dropout; DW01A cutoff does not guarantee 3.0 V. The M5 conservative approximately 37 mA design allowance fits U3 and SW1's **0.3 A at 6 V** rating. No buck, boost, secondary LDO or other receiver conversion is present.

R10/R11 are fitted **0 Ω in standard 0805 footprints**, permitting same-size ferrites after current/impedance review. C9/C10 provide 1 µF at the boundaries; later blocks still need local bypassing.

**J3 is DNP.** The 1×3, 2.54 mm footprint reserves an external clock LDO interface: 1=BATT_SW, 2=BATT_PROT_N, 3=3V0_CLK. **Remove R11** before separately supplying pin 3. This allows a future external regulator without revising the main board or paralleling outputs. M1 implements no second regulator. Analog/clock grounds remain continuous protected ground.

## Footprints, sourcing and later layout

All footprints are standard KiCad 10; only the FS8205A symbol is local. U1 uses `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm`; its exposed-pad dimensions match the selected ESOP-8 package. U2/Q1 use `Package_TO_SOT_SMD:SOT-23-6`, U3 `Package_TO_SOT_SMD:SOT-23-5`. Passives, thermistor and LEDs use ordinary 0805 footprints.

Manufacturer, MPN and Notes are supplied for every purchasing item; known LCSC codes are recorded and unknown codes left blank. GCT, TI, C&K, JST, Vishay, Yageo, Murata and KEMET provide options beyond LCSC/JLCPCB, including DigiKey/Mouser; equivalent passives may also come from Reichelt. No single supplier is mandatory. Verify stock and exact package/pinout before ordering, especially the Chinese charger/protection variants. M6 selects an insulated pre-tabbed 18650 pack and removable cradle; see the M6 thermal/mechanical handoff.

At the later PCB milestone, use generous charge/cell copper; solder U1's pad to protected ground with thermal vias; isolate raw negative except through Q1; place U3 capacitors at its pins; keep charger return current away from RF returns; retain both supply boundaries and J3. **No current-carrying traces or thermal layout have been implemented or validated in M1.**

## ERC

At the M1 checkout, `python3 scripts/verify-m1.py` runs ERC, audits KiCad-exported connectivity and footprint pad coverage, and verifies source hashes. The final KiCad 10.0.6 result is **0 errors, 0 warnings, 0 exclusions, no disabled checks**; [reports are committed](validation/m1/).

NC markers identify unused USB data/SBU pins, DW01A TD, LDO NC, SW1's unused throw, unused root exports and component-free future supply endpoints. Power flags identify USB, raw negative, protected return, switched battery and the resistor-fed DW01A supply; they create no copper connection between those nets. No warning has been suppressed.

Current full-project validation uses `scripts/verify-m6.py`; M1 power retains its zero-error/zero-warning circuit. The corrected complete project has 0 errors and 0 warnings. RV1 and RV3 are directly PCB-mounted; SW2 is correctly board-excluded and terminated through J10. No ERC exclusion or disabled check is used.

## Complete-receiver budget at M5 freeze

See [MILESTONE_5.md](MILESTONE_5.md) and `scripts/calculate-m5.py` for the explicit per-block budget. With USB disconnected, typical design estimates are **17.23 mA normal listening /18.96 mA V/R pressed**, with a **36.41 mA conservative pressed allowance**. M5 itself adds about 1.74 mA at nominal balance; its bounded DC model spans 0.62–5.63 mA. These are assumptions, not measurements or guaranteed maxima. Protection/charger battery leakage and logic sine-drive current are included as allowances.

At 3.7 V cell voltage the nominal LDO loss is about 12 mW. A linear regulator draws approximately its output current plus IQ; runtime is not scaled by 3.0/3.7. Assuming 75% usable capacity gives a 3000 mAh cell about 131 h normal/119 h continuously pressed (62 h at the conservative allowance), and a 5000 mAh cell about 218/198 h (103 h conservative). Actual dropout, cell capacity/temperature, clock current and audio consumption remain hardware checks.

TI distinguishes **1 µF nominal recommended output capacitance** from the **0.47 µF effective stability minimum** in its table footnote; both are recorded here to avoid confusing nominal capacitance with its DC-biased effective value. Native C7=4.7 µF and C8=100 nF remain unchanged; verify effective ceramic capacitance after DC bias/tolerance. J3 remains the original DNP reservation, not a planned additional regulator/feature before prototype. All charging, NTC and 47 kΩ protection VM review questions above remain open hardware acceptance items.

## M6 battery and thermal handoff

Primary prototype: factory/qualified-assembler tabbed and insulated **Molicel INR-18650-P30B** 3000 mAh pack, keyed JST-PH, no spring contacts. Manufacturer envelope is at most 18.6 ×65.2 mm; reserve 18.8 ×65.5 mm including wrapper. The published charging window is 0–60 °C. The original NTC network's calculated nominal endpoints are not guaranteed cell-temperature limits: verify component tolerances, cold/hot trip thresholds and lag before charging hardware. No charger/protection/resistor value changes are made.

At board **(20,115.5), F.Cu RT1** contacts the longitudinal cell above low-profile components. A soft electrically insulating thermal pad is nominally **3.5 mm uncompressed /2.6 mm compressed**, against the insulated can. Cell bottom is3.5 mm above the board; the cradle leaves0.8 mm over nominal1.8 mm components. Trim THT tails to≤0.5 mm belowPCB and inspect sharp points. U3 and its four bypass capacitors are the only backside components, leaving1.1 mm rear-wall clearance. Charger-to-NTC distance≈30.5 mm does not guarantee isolation from charger heat: assembled thermal qualification is required. All power component values and pin nets remain unchanged.

Raw negative/can must never touch protected enclosure foil, PCB ground, fasteners or conductive thermal pads. J2.1positive /J2.2raw negative; keying assumes correctly built harnesses, not reverse-cell protection. The component-side battery hatch permits service without disturbing windings. See [M6](MILESTONE_6.md) for corrected grip, service/retention and fit drawings. USB disconnected during reception; receiver off during charging.

## M7C final power-layout review

**CONFIRMED BY DESIGN/DRC:** charge/cell/common-drain copper0.60 mm (short USB escapes0.25 mm), two protected-ground spreading layers, grounded U1 EP and four bottom-tented0.60/0.30 mm thermal vias. Raw negative has only J2.2/Q1.1/U2.6/C4.2; USB shell/TP4 are protected. Isolated NPTH holes/insulating forks prevent an intentional mechanical domain bridge. LDO capacitors remain beside U3 on B.Cu; two new protected stitches at(24.25,124.8)/(34.4,126.4) strengthen opposite-layer return continuity. R10/R11 still branch analog/clock supply separately. No circuit/value/protection topology changes are made.

**DESIGN CALCULATION:** U1 at5 V input/3 V cell/0.364 A dissipates approximately0.727 W;5.25 V/2.9 V with current/resistor allowance gives approximately0.949 W before foldback. The [selected UMW datasheet](https://www.umw-ic.com/static/pdf/f5956b63399d772bf88e62b3e89eb312.pdf) documents package/charging/thermal regulation, but establishes no enclosure-specific temperature. EP area7.953 mm² and stencil opening5.1604 mm² are audited. U1 is manual assembly; tented vias are not filled/capped. Verify solder wetting and actual heating/current foldback.

**TO BE VERIFIED ON REV-A HARDWARE:** retained47 kΩ VM behavior, current thresholds/recovery, cold/hot NTC limits and installed cell thermal lag, charging heat, dropout/clock noise and actual runtime. These open qualification items do not become measured facts at fabrication release. Use [staged bring-up](BRINGUP_REVA.md); a failed protection/NTC result blocks routine live-cell use. No second pack protection PCB is assumed. USB disconnected for reception, SW1 off for charging. Final native audit and package are described in [M7C](MILESTONE_7C.md).
