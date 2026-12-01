# ARDF80-NG

A next-generation 80 m ARDF receiver based on a Tayloe quadrature sampling detector (QSD), designed for high sensitivity and intuitive operation. Project owner and amateur radio callsign **DD1SB**.

**Rev A is a routed, fabrication-ready first-article design. Physical validation is pending.** The repository contains the board artwork, assembly data and antenna construction drawings. Sensitivity, bearing accuracy, front/back ratio, tuning range and battery life still need receiver measurements.

![Component-side KiCad rendering of Rev A with component and mechanical envelope models](hardware/presentation/rev-a/board.png)

[KiCad project](hardware/kicad/ardf80-ng.kicad_pro) · [Schematic PDF](hardware/fabrication/rev-a/assembly/ARDF80-NG_RevA_schematic.pdf) · [PCB layout](hardware/kicad/ardf80-ng.kicad_pcb) · [Engineering BOM](hardware/BOM_REVA.csv) · [Fabrication package](hardware/fabrication/rev-a/) · [Engineering guide](docs/README.md)

## Finding a transmitter

A small portable receiver should let the operator hear a weak beacon, find the sharp magnetic null and resolve which side of the loop faces the transmitter. Rev A gives the operator a continuous frequency knob, a second knob that varies RF and audio attenuation together, a momentary front/back button and headphones. The internal RV4 trimmer sets the sense balance. Operation is entirely analog, without a display, encoder or menus.

| Design objective | Rev-A implementation and evidence |
| --- | --- |
| High sensitivity and practical direction finding in the FJRX84 class or better | Benchmark for future side-by-side measurements. No measured field strength threshold or comparison is available. |
| 3.500–3.700 MHz reception, nominal reference 3.579 MHz | Documented carrier alignment is **3.500–3.620 MHz** at a 1 kHz beat. The alignment procedure peaks the antenna near **3.56 MHz**. Actual coverage awaits measurement. |
| Shielded 220 mm magnetic frame, fixed resonance and balanced high-impedance input | A gapped shield surrounds a winding with a 219.6 mm major centreline. A floating pickup drives a passive RF divider and the QSD. A dedicated high-impedance magnetic buffer remains an evaluation item. |
| Compact rechargeable portable receiver using obtainable parts | 40 × 160 mm two-layer board inside the grip, one longitudinal 18650 cell with on-board protection and USB-C charging. Supplier part numbers and open sourcing items are recorded in the purchasing guide. |

## Signal path

```mermaid
flowchart LR
    H["Magnetic field"] --> W1["Six-turn resonator<br/>C11 + CT1"]
    E["E-field whip"] --> S["Switched sense amplifier<br/>RV4 balance"]
    S --> WVR["Three-turn injection winding"]
    WVR -. magnetic coupling .-> W1
    W1 -. magnetic coupling .-> P["Floating one-turn pickup<br/>RV3 RF attenuation"]
    P --> QSD["SN74CBTLV3253D<br/>four sampling capacitors"]
    V["RV1 / Colpitts VFO"] --> J["Schmitt buffer<br/>Johnson divide-by-four"]
    J --> QSD
    QSD --> IQ["Differential I/Q gain<br/>RC phasing and sum"]
    IQ --> AF["RV3 audio attenuation<br/>headphone driver"]
```

The antenna follows DF1FO's shielded-frame concept. One pass of unshielded ten-core LiYY cable forms three windings through series connections inside the grip. The external foil has a gap and a single return at J4.7. CT1 aligns the resonator once. RV1 tunes the oscillator independently. Pressing the sense button powers the E-whip amplifier and closes the injection winding return, combining the two RF contributions before detection. Winding polarity, electrostatic shielding and operator position all matter to the rear null. [Wiring, shield detail and alignment](docs/ANTENNA_REVA.md)

The VFO runs at four times the detector frequency. The Johnson divider advances the switch through 00 → 01 → 11 → 10. U4 connects opposite RF polarities to four 270 nF storage capacitors in sequence. Differences between opposing samples produce I and Q. OPA2320 differential stages, a TS912 phasing network and a TS922 summer/driver select the lower sideband and feed two 32 Ω earpieces in series. The capacitors integrate the samples, so pickup impedance and RF attenuation affect baseband bandwidth. [QSD analysis](docs/MILESTONE_2.md) · [Audio calculations](docs/MILESTONE_4.md)

The Rev-A weak-signal model gives a nominal −3 dB audio passband of about 274–1471 Hz. The power budget estimates 17.2 mA in receive and 19.0 mA with sense pressed. Both depend on component and load assumptions. [Audio response model](docs/validation/m4/calculations.json) · [Current budget](docs/validation/m5/calculations.json)

## Building the prototype

1. Open the KiCad project in KiCad 10 with its standard libraries. The project includes its custom symbols, footprints and STEP envelopes. The [German overview drawing](hardware/presentation/rev-a/ARDF80-NG_RevA_Funktionsuebersicht_A3.pdf) is a reading aid.
2. Build the **service-labelled Rev A with the threaded XKB PJ-324M0 jack**. This is the single documented electrical population. The 143 SMT candidates and 12 manual on-board parts make up 155 fitted placements. J3 is on-board DNP, J5/J6/J8 are off-board terminal maps and SW2 is wired separately. [Board overview](hardware/fabrication/rev-a/assembly/ARDF80-NG_RevA_front-assembly.pdf) · [Placement files](hardware/fabrication/rev-a/position/) · [Procurement BOM](hardware/BOM_PROCUREMENT_REVA.csv)
3. Assemble and check power first. The TP4056 charger, NTC network, DW01A/FS8205A protection and TPS7A2030 3.0 V regulator share the board. Keep the receiver off while charging and disconnect USB for RF tests. Follow the staged procedure before fitting a cell. [Bring-up](docs/BRINGUP_REVA.md) · [Acceptance worksheet](docs/ACCEPTANCE_REVA.md)
4. Fit the frame, wire the whip and align CT1, VFO endpoints and front/back balance. The BC847B varactor VFO, 74LVC1G14 and 74LVC74A set the clock in hardware. Rev A has no MCU, Si5351, programming header, firmware image or software configuration step.

From a full clone on Linux, run the publication checks with Python 3.12 and KiCad 10. The optional oscillator simulation needs ngspice and a locally acquired transistor model. [Tool versions, commands and scope](docs/VERIFICATION.md)

```sh
python3 scripts/check-publication.py
mkdir -p build/check
kicad-cli sch erc --severity-all --exit-code-violations -o build/check/erc.rpt hardware/kicad/ardf80-ng.kicad_sch
kicad-cli pcb drc --schematic-parity --severity-all --exit-code-violations -o build/check/drc.rpt hardware/kicad/ardf80-ng.kicad_pcb
```

## Next on the bench

First measure rail and charge behaviour, tuning, magnetic nulls, front/back discrimination and weak-signal performance against an FJRX84 under the same conditions. The measured baseline will guide buffer experiments, wider coverage, cost and size reductions, and field trials. [Roadmap and QSD candidate](docs/ROADMAP.md)

## Credits and license

DD1SB publishes the original ARDF80-NG hardware, project-authored firmware, engineering tools and documentation under the repository's MIT license. DF1FO's antenna and receiver work and Dan Tayloe's detector analysis inform this design. External references and library data retain their authors' rights and notices. [MIT license](LICENSE) · [References, acquisition instructions and third-party notices](reference/README.md)
