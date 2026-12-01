# Block interfaces v0.1

## Sheet plan for KiCad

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
