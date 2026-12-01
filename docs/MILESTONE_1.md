# Milestone 1 completion report

This is the historical M1 snapshot at commit `6a132f63f9169e2ac0268d6b2c563db728a3fbe7`. Current project status is [Milestone 2](MILESTONE_2.md). The M1 circuit and its original validation exports remain preserved. Run the M1-only verifier in the M1 checkout; current validation uses `scripts/verify-m2.py`.

M1 implements the KiCad foundation and complete power schematic only. Validation used **KiCad 10.0.6** on 2026-10-07. Open `hardware/kicad/ardf80-ng.kicad_pro` with the standard KiCad 10 libraries installed.

## Deliverables

The native project directory contains `ardf80-ng.kicad_pro`, `ardf80-ng.kicad_sch`, `ardf80-ng.kicad_pcb`, `ardf80-ng.kicad_sym`, `sym-lib-table`, `fp-lib-table`, and these child sheets:

- `01_power.kicad_sch`: complete power circuit.
- `02_antenna_rf.kicad_sch`: supply interfaces and future signal names only.
- `03_vfo_clock.kicad_sch`: supply interfaces and future signal names only.
- `04_qsd_baseband.kicad_sch`: supply interfaces and future signal names only.
- `05_audio.kicad_sch`: supply interfaces and future signal names only.

The PCB is a valid, empty native board: no footprints, outline, tracks, vias or zones. No antenna, RF, VFO, divider, QSD, I/Q, audio or headphone circuitry is implemented.

Other new deliverables are [the exact BOM](../hardware/BOM_M1.csv), `scripts/verify-m1.py`, `.gitignore`, [reference hashes](validation/reference.sha256), and [validation artifacts](validation/m1/) (`erc.json`, `erc.rpt`, `netlist.xml`, `summary.json`, `schematic.pdf`). Existing README, design/power documents, interfaces, implementation task, design-state JSON and candidate BOM reflect M1.

## Concrete components and footprints

| References | Selected parts | Standard KiCad footprints |
| --- | --- | --- |
| J1 | GCT USB4105-GF-A | Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal |
| J2 | JST B2B-PH-K-S | Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical |
| J3, DNP | Harwin M20-9990345 | Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical |
| U1 | UMW TP4056, LCSC C725790 | Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm |
| U2 | PUOLOP DW01A, C351410 | Package_TO_SOT_SMD:SOT-23-6 |
| Q1 | FUXINSEMI FS8205A, C908265, six-pin variant | Package_TO_SOT_SMD:SOT-23-6 |
| U3 | TI TPS7A2030PDBVR | Package_TO_SOT_SMD:SOT-23-5 |
| SW1 | C&K/Littelfuse JS102011SAQN, C221660 | Button_Switch_SMD:SW_SPDT_CK_JS102011SAQN |
| RT1 | Vishay NTCS0805E3103JMT, C3153983 | Resistor_SMD:R_0805_2012Metric |
| D1/D2 | NationStar NCD0805R1/NCD0805G1, C84256/C84260 | LED_SMD:LED_0805_2012Metric |
| R1–R11 | Yageo RC0805; exact MPNs in BOM | Resistor_SMD:R_0805_2012Metric |
| C1–C3 | Murata GRM21BR61C106KE15L, 10 µF/16 V X5R | Capacitor_SMD:C_0805_2012Metric |
| C4/C6/C8 | KEMET C0805C104K5RACTU, 100 nF/50 V X7R | Capacitor_SMD:C_0805_2012Metric |
| C5/C7 | Murata GRM21BR71C475KA73L, 4.7 µF/16 V X7R | Capacitor_SMD:C_0805_2012Metric |
| C9/C10 | Murata GRM21BR71C105KA01L, 1 µF/16 V X7R | Capacitor_SMD:C_0805_2012Metric |
| TP1–TP4 | Bare pads: USB, protected battery, RX, ground | TestPoint:TestPoint_Pad_D2.0mm |

The BOM has **32 purchasing line items**, including DNP J3; **31 are fitted by default**. Four test pads and five ERC power flags are excluded from the purchasing BOM. Every purchasing item has Manufacturer, MPN and Notes; known supplier codes are recorded and unknown codes blank. Notes capture ratings, polarity, thermal mounting, unusual pinouts and the J3/R11 dependency.

Only the six-pin FS8205A symbol is project-specific. The generic standard TPS7A20xxxDBV symbol carries the exact 3.0 V MPN. All footprints are standard. USB and switch mechanics are documented substitutions for the original SHOU HAN parts; no reference board or footprint was imported wholesale.

## Final architecture

USB-C 5 V charges a 1S cell through TP4056 with **3.3 kΩ RPROG, 1%, approximately 0.364 A nominal**. The original 4.7 kΩ / (10 kΩ NTC parallel 51 kΩ) network and DW01A/FS8205A low-side protection remain. Raw negative stays distinct from protected system ground. SW1 switches the receiver positive supply while charging can continue with receive off.

One TPS7A2030PDBVR creates **3V0_RX=3.0 V**, with **4.7 µF + 100 nF on each side** and EN tied to switched battery. Fitted 0805 zero-ohm links feed separate `3V0_A`/`3V0_CLK`, each with 1 µF boundary bypass. DNP J3 permits a later external clock LDO after removing R11. USB-only status LEDs and four test pads complete the section. No second regulator or switching converter is implemented.

## Verification

- **Native load:** the Schematic Editor opened without error/missing-library dialogs and displayed all six sheets. KiCad's PCB parser loaded the empty native board. All schematic files were resaved to the current native format by `kicad-cli sch upgrade --force`.
- **ERC:** all checks enabled; **0 errors, 0 warnings, 0 exclusions**. No justified warnings remain.
- **Connectivity:** exported netlist audit verifies raw/protected return isolation, exact six-pin MOSFET mapping, raw-ground DW01A bypass, independent CC resistors, NTC divider, LED supply/polarity, switch, LDO and separate distribution rails.
- **Footprints:** every assigned library file exists and contains all symbol pin numbers, including unused pins, charger pad and USB shell.
- **Scope:** 36 power components/test pads in the netlist; no components on root/future sheets; no PCB implementation beyond the empty native foundation.
- **Reference integrity:** all five file paths/hashes match the pre-implementation snapshot and original Git baseline. Nothing under `reference/` was modified, renamed, generated or normalized.
- **Review exports:** KiCad exported all six pages to PDF; root, power and placeholder pages were inspected. Native connectivity, ERC and BOM are reproducible via `python3 scripts/verify-m1.py`.

Ordinary validation writes ignored `build/m1/` outputs. To refresh the committed artifacts intentionally:

```sh
python3 scripts/verify-m1.py --output docs/validation/m1
cp docs/validation/m1/BOM_M1.csv hardware/BOM_M1.csv
kicad-cli sch erc hardware/kicad/ardf80-ng.kicad_sch --severity-all \
  --units mm --exit-code-violations --format report \
  --output docs/validation/m1/erc.rpt
```

The script also exports a BOM alongside its reports for comparison; `hardware/BOM_M1.csv` is the committed purchasing copy. Native KiCad files are authoritative; PDF/CSV/XML are exports.

## Remaining hardware questions

The schematic milestone has no unresolved ERC issue. [POWER.md](POWER.md) records later hardware review needs:

1. Confirm the source's **47 kΩ VM resistor** population and protection/recovery behavior; the supplied DW01A typical circuit uses 1 kΩ. M1 retains the proven source value.
2. Resolve **cell charging limits and NTC mounting**, then validate temperature endpoints. The retained divider's nominal B-value estimate is approximately 0–49 °C, not a guaranteed 0–45 °C window.
3. Finalize **mechanical fit, charge-path/thermal layout and receiver current budget** later. The LDO and switch impose a 300 mA ceiling before thermal review; regulation requires sufficient cell voltage.

No hardware measurement, fabrication readiness, charge-path routing or receive-noise performance is claimed. Charge with receive off; evaluate receive performance with USB disconnected. At this report's M1 snapshot, later receiver milestones had not been implemented.
