# Power block v0.1

## Source

The original FoxIdent `BatterySupply` sheet is the reference for USB-C, TP4056 charging, NTC supervision and DW01A/FS8205A cell protection. The topology has already been field-used by the user and should be copied rather than re-invented.

## Changes for ARDF80-NG

### Charger current

The old EasyEDA file has RPROG = 1.2 kΩ (roughly 1 A target). A later design note requires >= 3.1 kΩ after the prototype PCB showed that standard-width charge traces were too marginal at 1 A.

For ARDF80-NG use **3.3 kΩ, 1%** as the default RPROG. This targets roughly 0.36 A and reduces connector/trace/thermal stress. The PCB charge path should nevertheless be routed generously, so a later 2.4 kΩ or 2.0 kΩ option is electrically possible if faster charging is desired and USB source-current handling is deliberately addressed.

### Regulator

Replace AP2112K-3.3 with **TPS7A2030PDBVR** (3.0 V fixed, SOT-23-5) as the receiver LDO.

Recommended local population:

- CIN: 4.7 µF X7R/X5R + 100 nF close to VIN/GND
- COUT: 4.7 µF X7R/X5R + 100 nF close to VOUT/GND
- EN: tied to switched protected battery input
- optional 0 Ω links from 3V0_RX to `3V0_A` and `3V0_CLK`; allow replacement of the clock link by ferrite or a future second regulator.

### Ground naming

Preserve the proven protection topology and explicitly keep the cell-negative/protection-side naming distinct while drawing the charger/protection block. Do not collapse the DW01A/FS8205A low-side protection nodes by convenience.

Suggested names:

- `BATT_RAW_P` — cell positive
- `BATT_RAW_N` — cell negative before protection FETs
- `BATT_PROT_P` — protected positive (same positive rail in the usual topology)
- `BATT_PROT_N` — protected system ground after FS8205A
- `USB_5V`
- `3V0_RX`
- `3V0_A`
- `3V0_CLK`

## USB-C

Reuse the existing TYPE-C 16PIN 2MD(073) footprint if desired. CC1 and CC2 each receive 5.1 kΩ Rd to system USB ground. USB D+/D- are not needed by the receiver and may remain unconnected. Shield tabs go to ground mechanically/electrically as in the proven design.

## Charge / receive behavior

The power switch is downstream of the protected battery so the receiver can be off while charging. No automatic interlock is added in v0.1; documentation should state that receiver measurements/performance assume operation without an attached charger.
