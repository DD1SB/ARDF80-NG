# Block interfaces v0.1

## Sheet plan for KiCad

All six native sheets now exist under `hardware/kicad/`. Only `01_power` contains components. The four future blocks have actual supply hierarchical pins; future signal/control interfaces below are recorded as text reservations on the placeholders. Add their signal pins together with their circuits in later milestones.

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

The root connects `3V0_A` and `BATT_PROT_N` to all future blocks, and `3V0_CLK` additionally to the VFO/clock sheet. `USB_5V`, `BATT_PROT_P`, `BATT_SW`, and `3V0_RX` exports have explicit NC markers at the root because no future block consumes them in M1. These markers do not disconnect their implemented power-sheet circuitry or test points.

`BATT_RAW_N` remains internal to the protection/cell wiring. `BATT_RAW_P` is the cell-side description of the same copper net as `BATT_PROT_P`; it is not a separate positive-side protection node. All system and future analog/clock grounds are `BATT_PROT_N`.

### RF / QSD
- RF_P
- RF_N
- QSD_S0
- QSD_S1
- I_BB
- Q_BB

### Audio
- AUDIO_SUM
- AUDIO_OUT

### Controls
- TUNE_CTRL
- ATTEN_CTRL
- SENSE_SW

## Mechanical external connections

- J_USB: USB-C charge input
- J_BATT: 1S cell / holder connection (or solder pads depending final mechanical design)
- J_LOOP: loop winding interface if frame is not soldered directly
- J_SENSE: E-field whip connection
- J_HP: 3.5 mm stereo headphone jack, capsules intended in series where practical

M1 concrete references are **J1 = J_USB** and **J2 = J_BATT**. J1 is GCT USB4105-GF-A; J2 is JST B2B-PH-K-S (pin 1 cell positive, pin 2 raw cell negative). J_LOOP, J_SENSE and J_HP are future interface names only.

**J3 is DNP**, a 1×3, 2.54 mm optional future external clock-regulator connection: pin 1 `BATT_SW`, pin 2 `BATT_PROT_N`, pin 3 `3V0_CLK`. Remove R11 before supplying pin 3 from any separate regulator. No second regulator is implemented or populated.
