# ARDF80-NG Rev A — hardware acceptance plan

**TO BE VERIFIED ON REV-A HARDWARE. No item is marked passed by this document.** Complete [bring-up](BRINGUP_REVA.md) first. Record serial/commit/BOM substitutions, cell, frame/windings/shield, enclosure state, instruments, ambient temperature, knob settings, fixture geometry, results and repeatability. Retain failing results. Release of PCB files means buildable prototype evidence, not measured receiver performance.

The primary comparison is practical **PRX80/PRX80S-class** Foxoring/ARDF use. Expected improvements over Spätzle from narrower noise weighting/image rejection are hypotheses to measure. FJRX85 can be a high-performance reference; it is not the required feature target. Compare in the same field/fixture, with equivalent beat note/headphone level and receiver orientation. Record differences in antenna geometry, bandwidth, calibration and ambient interference; avoid attributing all SNR differences to one circuit.

| Test | Method and acceptance/record |
| --- | --- |
| Tuning coverage | Confirm master can cover14.000–14.480 MHz; final lower-sideband1 kHz-beat alignment14.004–14.484 MHz. Receive carriers at3.500,3.560,3.620 MHz with usable tone at both band edges. CW increases frequency; only CT2/RV2 needed. Fail inadequate endpoint reach/startup. |
| VFO stability | Log frequency from cold start through warm-up, normal outdoor temperature/holding changes and cell voltage range, with buffer probing. Record drift inHz/min and tuning demand during a representative hunt. Goal: no continuous retuning; no invented guaranteed drift bound. |
| Loop resonance/range | Measure or infer L/Q with a documented weak coupling fixture; align CT1 near3.56 MHz, verify full RF band and attenuation-dependent bandwidth/detuning. Repeat with shield/frame/enclosure installed. Record any CT1 end-stop or coupling sensitivity. |
| Weak-signal sensitivity | Use repeatable radiated field or calibrated loosely coupled fixture,1 kHz beat, maximum sensitivity, USB disconnected. Reduce input to stated audio SNR threshold (for example10 dB using a fixed measurement bandwidth) and record field/input/coupling calibration. Compare PRX80/PRX80S and Spätzle under the same conditions; do not infer total noise figure from baseband calculations. |
| Image rejection | Fixed LO, equal RF stimulus at LO−f and LO+f; compare audio RMS at700/1000/1400 Hz and intermediate points without changing level control. Stay linear, subtract baseline noise appropriately. Target≥10 dB over700–1400 Hz; very deep ideal1 kHz cancellation is not required. Repeat at representative RV3 settings. |
| Audio response | Sweep wanted beat frequency with constant calibrated RF input, weak setting, normalize audio maximum. Nominal model−3 dB274–1471 Hz,−6 dB178–2005 Hz; compare measured skirts/usefulness and700–1400 Hz response. Record changed response with attenuation. These exact calculated corners are not production limits. |
| Attenuation usability | Sweep knob in measured angle increments both directions, fixed field, document monotonic behavior/gang tracking/noise floor. CW=louder; no separate volume. Target approximately70–80 dB useful control if real feedthrough permits. Compare model77.7 dB1%-residual endpoint and RF/AF contributions; distinguish actual range from analyzer floor. |
| Overload | Increase RF field/input at several RV3 positions; monitor QSD raw/first amplifiers/summer/headphone for clipping and recovery. Confirm upstream RF attenuation protects sensitive stages before final AF gain. Repeat V/R pressed: its E-stage precedes attenuation and can compress separately. Record finite strong-signal ceiling. |
| Headphone |64 Ω dummy load and ordinary2×32 Ω stereo headphones, tip/ring series path. Check DC/leakage, distortion, HF oscillation, cable sensitivity, startup/button pops and useful level. Start at maximum attenuation; sleeve must remain insulated from foil. |
| V/R | Stable distant transmitter, normal grip/orientation, align rear minimum with RV4; reverse winding leads if needed. Record polar responses pressed/released, rear-null depth, phase sensitivity, operator/environment changes, several frequencies and input levels. Require repeatable useful ambiguity resolution; no unmeasured front/back ratio is promised. |
| Current | USB disconnected; log normal idle/listening and pressed current at several knob/signal/cell settings. Compare17.23/18.96 mA estimates and36.41 mA conservative allowance; explain deviations. Measure actual JFET/device bias and released leakage. |
| Battery/protection | Floating cell emulation first; confirm UV/OV/overcurrent/recovery and47 kΩ VM behavior. Then qualified insulated two-wire18650, correct polarity, no second protection board, no foil/can short. Characterize loss of3 V regulation before cell cutoff. No destructive real-cell short test. |
| Charging/thermal | Receiver off,5 V source≥0.5 A, controlled cell/ambient conditions. Verify current/termination/inhibition, U1 thermal foldback, cell temperature, RT1 response/lag and thresholds in installed grip. Typical0.364 A; approximately0.95 W high-loss calculation is not a measured temperature. Live pack charging is blocked until protection/NTC operation is qualified. |
| Installed detuning/noise | Repeat tuning, CT1, V/R, sensitivity and noise before/after frame/foil/battery/plug/enclosure installation, held as used. Record repeatability and required realignment; keep loop shield single-return/gap intact. |
| Ergonomics/service | Physical mockup and assembled unit: one-hand grip/rapid rotation, same-hand tuning/level, offset momentary button, youth/small hands, plug/cable clearance, running retention, battery hatch/PCB service and trimmer access. Record improvements needed; do not call CAD a final hand test. |
| Self-radiation | Hard10 m audible-interference test below. Requires physical result; DRC or simulation cannot substitute. |

## Hard10 m self-radiation test

Acceptance criterion: **No audible interference at10 m in a comparable80 m receiver.** This applies to the assembled prototype; it is not a declaration of competition compliance before testing.

1. Select a quiet open site with no nearby intentional80 m transmitter. Use battery-only operation for both DUT and a known-good comparable receiver; disconnect USB/bench/probe leads. Mark a repeatable10.0 m separation and antenna heights/orientations. Record the reference receiver, gain/attenuation, beat-note/audio settings and ambient noise.
2. With DUT off, sweep the comparable receiver over3.500–3.620 MHz at its sensitive listening setting. Log/record baseline tones and interference. Establish that ambient conditions allow a new tone to be distinguished.
3. Turn DUT on at10 m, alternate off/on several times without moving either receiver. Sweep DUT tuning across its full range at representative minimum/mid/maximum attenuation; repeat V/R released/pressed and several relative rotations, including strongest observed coupling orientation. At each setting sweep/listen on the comparison receiver across the band, especially around DUT LO-related responses.
4. Any reproducible new audible tone/birdie/interference synchronized with DUT operation is a **FAIL** at that setup. Record frequency, both tuning positions, distance, orientation, control state and audio evidence. Repeat the baseline/interference sequence to exclude an unrelated transmitter. Do not improve the pass by reducing comparison receiver sensitivity.
5. Repeat with the complete loop/shield/foil/battery/enclosure/headphone cable assembly and normal grip. Document sites/conditions and the minimum noisy configuration. A quiet10 m result does not establish every contest/environment case; it satisfies this defined first-article test only.

## First-hardware risk register

All remain **TO BE VERIFIED ON REV-A HARDWARE**:

- Actual loop inductance/Q, final CT1 range, winding coupling/loading, foil gap/parasitics and installed detuning.
- Real I/Q balance/image suppression/audio response/noise and comparative sensitivity; attenuation taper/tracking/strong-signal limits.
- VFO startup/warm-up/environment/supply drift; clock pickup, QSD self-radiation and eastern control-feed coupling.
- E-whip phase/effective height, JFET spread, V/R rear-null depth/reversal/loading and switching pops.
- Headphone drive/stability/transients and actual receiver current/runtime.
- Protection47 kΩ VM behavior, TP4056 thermal foldback, battery insulation/restraint and NTC thermal contact/lag/thresholds.
- Purchased-part/panel/plug fit, FDM tolerances, grip width/depth/reach, mass/balance and running/service ergonomics.

Hardware results decide whether the prototype meets its stated class-of-use targets. Record questions without adding features or starting a second revision in this release milestone.
