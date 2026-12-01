# ARDF80-NG Rev A — staged first-article bring-up

**PROTOTYPE / HARDWARE VALIDATION PENDING.** This procedure matches the [Rev-A package](../hardware/fabrication/rev-a/README.md) and frozen M1–M6 circuit. Values below are prior calculations/design assumptions, not measurements. Record board serial, assembly substitutions, instruments, supply limits, ambient temperature, results and faults. Stop a stage on unexpected heat, excess current, missing regulation or DC at headphones; resolve it before continuing.

Use magnification, DMM, floating current-limited cell emulator, regulated current-limited5 V USB source, oscilloscope/logic analyzer, frequency counter with low-capacitance buffered probing, RF signal source and64 Ω dummy headphone load. Ordinary CT1/V/R club alignment later needs a distant transmitter, not a network analyzer. Do not probe the LC tank directly with an ordinary high-capacitance scope probe.

## Assembly and references

SMT candidates, manual board parts and off-board parts are distinguished in [BOM_REVA.csv](../hardware/BOM_REVA.csv) and the front/back assembly drawings. U1 requires EP wetting and controlled preheater/reflow work; its tented through vias are not filled via-in-pad. D4 is tiny DPY. Confirm exact six-pin FS8205A and non-U TLV9001 variants. Do not fit J3/J5/J6/J8 or an old board-mounted SW2. Trim THT tails≤0.5 mm. Keep RT1's insulating cell thermal pad/cradle geometry; do not attach a live bare cell for initial testing.

| Point | Intended probe node |
| --- | --- |
| TP1 | USB5 V, **not ground** |
| TP2 | Cell-positive/protected-positive alias |
| TP3 | Regulated3V0_RX |
| TP4 | Protected enclosure-shield contact |
| TP12 | Protected receiver ground; scope reference |
| TP13 | Buffered14 MHz master clock |
| TP5/TP6 | S0/S1 at QSD interface |
| TP8–TP11 | Raw I+/I−/Q+/Q− samples; see schematic labels |
| TP14/TP15 | Filtered tuning feed /buffered1.5 V reference |
| TP16 | Filtered/summed audio test node |
| TP17/TP18 | Switched V/R supply /JFET source DC |

J2.1=cell positive,J2.2=raw negative. USB/scope/shield references use **protected ground**, never an additional raw-negative clip. Earth-linked USB, bench supplies or scopes can create an external bypass around Q1. Check instrument isolation first. Semiconductor conduction through MOSFET/body diodes is not proof of a copper short; PCB raw/protected separation was independently audited before release.

## Board-only stages

1. **Visual inspection:** compare every fitted part with the BOM/assembly PDFs. Check Q1/U2 pin1, D3 common cathode, D4 two lands, IC orientation, C47 polarity, USB stakes, solder bridges, U1 EP, thermal-via tenting and trimmed tails. Inspect high-impedance nodes under magnification; clean compatible flux and dry completely. Check no cell/foil/fastener contact is possible.
2. **Raw/protected isolation:** with sources/cell disconnected, inspect J2.2→Q1.1/U2.6/C4.2 and Q1.3→protected ground. Verify no solder, fixture or mounting path bridges the two domains. Inspect Q1 common drain2/5 and gates4/6 against the schematic. Compare diode-mode readings in both directions rather than demanding infinite resistance.
3. **Resistance sanity:** measure USB5V,cell positive,3V0_RX/3V0_A/3V0_CLK to protected ground, allowing capacitors to settle. Compare with circuit paths; no universal resistance threshold is invented. Verify SW1 interrupts BATT_SW and J4.8/J7 sleeve pin2 have no unintended ground connection. With a TRS plug inserted, verify PJ-324M0 pin1/bushing to protected ground, pin5 to HP_AC, and pins2/3/4 floating. Without a plug the unused switch contacts close internally; no PCB wires use them. Inspect the 3 mm foil exclusion around the entire jack/nut so TP4 is the sole deliberate enclosure-shield bond.
4. **Current-limited USB:** receiver off, no live cell. Start5 V with a low exploratory limit; inspect polarity, TP1 and U1 input. Increase source capability only after no short/heat is evident. Use a source capable of≥0.5 A for later normal charging. Never apply5 V to J2 or receiver rails. No USB data/PD function is expected.
5. **TP4056:** with a suitable sinking cell emulator, confirm BAT charging behavior, LEDs, R3=3.3 kΩ and TEMP ratio. Nominal charge current is0.364 A, with approximately0.40 A high tolerance allowance before thermal foldback. An absent cell can produce pulsed/ambiguous status, so it is not a charging acceptance test. At25°C the frozen NTC divider predicts TEMP/USB≈0.640. Verify hot/cold inhibition and open/short behavior without heating a live cell.
6. **Protection:** use floating controlled cell emulation and controlled load/voltage excursions to observe disconnect/recovery and charger detection. Confirm exact DW01A/FET behavior and the retained47 kΩ VM resistor against its datasheet. Do not short a real18650 to test protection. Record thresholds/timing; a failed protection result blocks use of a live prototype pack.
7. **Protected rail:** emulate a normal1S cell around3.7 V at J2, receiver off initially. Check TP2, Q1 protected return and SW1 output when enabled. USB disconnected. Verify no alternate receiver supply path through connectors or shield.
8. **LDO:** receiver on with current limiting. TP3 should regulate approximately3.0 V within the selected part's tolerance while VIN has dropout margin. Verify both R10 analog and R11 clock branches and capacitor soldering. Inspect U3/C5–C8 backside and new ground stitches. At low cell voltage expect loss of regulation before protection cutoff; record usable supply range.
9. **Idle current:** measure complete battery current with USB disconnected, V/R released and no signal. M5 estimates17.23 mA normal listening and18.96 mA pressed;36.41 mA is a conservative design allowance, not a guaranteed limit or measured result. Large unexplained deviation/heat needs investigation before RF alignment.
10. **VFO startup:** probe buffered TP13, not W1/tank. Verify oscillation across cold start, knob travel and normal cell supply. TP14 is DC tuning; record it without loading the diode RF node. Inspect Q2 bias and filtered VFO feed only if startup fails.
11. **VFO endpoints:** first demonstrate historical master14.000–14.480 MHz coverage with existing CT2(high end) and RV2(span/low end). For the fixed lower RF sideband at a useful1 kHz beat, final operating alignment is **14.004 MHz CCW /14.484 MHz CW**; LO then3.501–3.621 MHz hears carriers3.500–3.620 MHz. Adjust CT2 then RV2, repeat the two once if needed. No new control. Nominal tuning bias≈1.54–2.99 V is a conditional M3 estimate; actual part values are recorded. Log warm-up drift.
12. **Johnson divider:** observe common master clock and divider outputs using short protected-ground probe loops. Both flip-flops clock from the same master, asynchronous controls stay high. Verify four successive S1,S0 states **00,01,11,10**, then repeat; startup may begin at any state in that cycle.
13. **QSD selects:** TP5=S0,TP6=S1 must be rail-level logic, approximately master/4,50% duty,90° relationship. Zero-beat coverage3.500–3.620 MHz follows14.000–14.480 MHz; final1 kHz-offset alignment shifts LO endpoints as above. Decoded slots are25% duty; opposing QSD banks give each sampling capacitor50% total driven duty.
14. **QSD activity:** check U4 supply/bypass and select entry. With no RF, watch sampling nodes for settling/clock artifacts. Do not assume a capacitively loaded probe proves undisturbed sampling. No dead/repeated slot or wrong phase mapping is acceptable.
15. **Raw I/Q:** DC common mode is nominally1.5 V. Check all four TP8–TP11, differential offsets and I/Q balance with a small known RF tone. M2's source impedance≈413 Ω/node and pole≈1.43 kHz were estimates; M4 weak-setting model≈1.45 kHz includes attenuation loading. They are measurements to make, not fixed test limits.
16. **Baseband:** verify TP15 reference near half supply and both OPA2320 differential paths, nominal gain10.955. Check U9 phase pair/summer at TP16, DC offsets and absence of clipping. Correct bypass identities are C48=U11,C49=U9,C50=U10. Keep signal small before turning up RV3.
17. **Audio/headphones:** first use64 Ω dummy load between PJ-324M0 J7 pin5 (tip) and pin1 (ring); sleeve pin2 stays NC. Check C47 DC blocking, startup/V/R pops, oscillation and output under load. Ordinary stereo2×32 Ω capsules are series-connected by this wiring. R56=47 Ω isolation,C47=100 µF;0.8 V peak driver is a design headroom allowance, not a guaranteed distortion-free output. Begin headphone listening at maximum attenuation (CCW).

## Antenna, enclosure and field stages

18. **Loop connection:** fit the unchanged indexed six-turnW1/one-turnW_RX/three-turnW_VR frame. J4 pins1/2=W1,3/4=W_RX,5*/6=W_VR,7=single gapped shield return,8=NC. Verify shield's deliberate gap and no second physical return through foil/forks. Do not ground the floating RX winding/pot terminals.
19. **CT1 resonance:** receiver held in its intended configuration, RV3 fullyCW, adjust CT1 for maximum small-signal response near3.56 MHz. Nominal56 pF+5.5–65 pF trimmer and assumed22.5 µH are starting values. Confirm coverage3.500–3.620 MHz and bandwidth; do not declare actual L/Q from CAD. Recheck at attenuated settings.
20. **Receive:** inject a weak known carrier radiatively or through a documented loose coupling fixture; set LO above carrier by≈1 kHz. Verify wanted-sideband audio throughout the band. Record coupling geometry/input calibration and SNR instead of claiming a receiver noise figure.
21. **Attenuation:** RV3 is the only receive-level control; CW increases level, CCW weakens. Sweep full travel with weak/moderate/strong fields and observe audio plus first-stage/summer headroom. Prior model targets70–80 dB useful control,77.7 dB at1% residual, with changing QSD pole; actual gang tracking/parasitics/range must be measured.
22. **V/R:** connect J9 short E-whip and restrained four-wire J10 harness, paired1/2 and3/4. Released should retain magnetic figure-eight and minimal additional current; pressed powers stage and closes winding return. TP17 pressed should be near the3 V rail after47 Ω loss; modeled Q3 source0.365–2.187 V and stage0.62–5.63 mA are conditional tolerance estimates. With a sufficiently distant stable transmitter, hold normally, point intended rear toward it, press and adjust RV4 for minimum. If sense reverses, swap W_VR5/6 leads; no front-panel polarity control. Record pops, phase limitations and pressed/released tuning shift.
23. **Installed frame/enclosure:** fit longitudinal insulated18650 only after protection/charging/NTC checks; maintain thermal pad and cell restraint. Connect removable foil only at TP4, keep sleeve/raw metal clear, and close grip without moving controls. Verify knobs, button, hatch/forks, alignment access and antenna wiring. Repeat CT1/VFO/V/R alignment, current/noise and charging thermal tests in the enclosure. Observe actual cell thermal lag and U1 foldback before unattended/routine charging.
24. **Self-radiation:** perform the mandatory repeatable10 m comparison in [ACCEPTANCE_REVA.md](ACCEPTANCE_REVA.md). A clean board DRC does not prove absence of audible RF interference.

Log every unresolved finding in the acceptance record. Rev A remains a hardware-validation prototype even when fabrication files and computer checks pass.
