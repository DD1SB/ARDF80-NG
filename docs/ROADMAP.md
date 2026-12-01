# Prototype roadmap

| Sequence | Engineering work | Evidence needed to proceed |
| --- | --- | --- |
| 1. Bring up one Rev-A receiver | Inspect placement and winding polarity. Check current-limited power, USB charging, protection, NTC response, oscillator startup, quadrature and audio. Measure idle, sense-pressed and loaded current, pack fit and charge temperature. | A populated acceptance worksheet with instruments, cell, load, conditions and board ID. |
| 2. Establish reception and bearing performance | Measure tuned loop L/Q, loaded bandwidth, drift, monotonic tuning and usable endpoints. Record magnetic null and front/back ratio versus frequency and operator position. Test overload, attenuation law and recovery in a strong field. | Repeatable bench plots at documented settings, including the 3.579 MHz reference. Establish what changes the 3.700 MHz objective requires. |
| 3. Compare weak signals | Use a calibrated repeatable field, fixed audio bandwidth and a defined output S/N criterion. Test an FJRX84 in the same fixture. Compare the passive Rev-A input with a separately prototyped balanced high-impedance magnetic buffer. | Field strength threshold, loading, null depth and current for each configuration. There is one released PCB population. |
| 4. Field trials | Test tuning by ear, repeatability of bearings, handling, runtime and near-transmitter behaviour against the bench baseline. | Route, beacon settings, conditions, reference receiver and operator observations. |
| 5. Consider a later revision | Evaluate the alternate QSD below, cost and component availability. Explore a smaller PCB and compact rechargeable pack after measuring noise, current and usable runtime on the 1S 18650 prototype. | Review changes against the sensitivity and direction-finding measurements. The long-term power objective is a compact portable pack. |

## Alternate QSD switch evaluation

Rev A fits TI **SN74CBTLV3253D** on a 3.0 V rail. TI **SN74CBT3253CPWR** is a future evaluation candidate. FST3253 is a historical reference. The current board, BOM and purchase line remain specific to the CBTLV device.

- Establish supply compatibility, pinout, package, enable polarity and truth table first. Measure the actual common-mode voltage and signal swing at both RF switch ports.
- Characterize on-resistance across that swing, source impedance and four-capacitor settling within each sampling slot. Record parasitic capacitance and charge injection.
- Measure select timing, transitions, overlap or non-overlap, and clock feedthrough at the detector and audio output.
- Compare conversion gain/loss, noise, weak-signal reception, supply current and component cost under matched operating conditions. Document any necessary carrier-board or bias changes before considering a revision.

[Current switch datasheet](https://www.ti.com/lit/ds/symlink/sn74cbtlv3253.pdf) · [Candidate device and ordering data](https://www.ti.com/product/SN74CBT3253C)
