# Direct LiYY entry: assembly and service review

Both intact ends of one LiYY 10 × 0.14 mm² cable enter the upper main enclosure near the E-antenna mount. The inherited 110° winding exit is inactive. The former external splice box served only the superseded termination arrangement and has been removed. Jacket stripping and all seven B→A links belong inside the main enclosure.

[Native entry parts](../../../mechanical/antenna-entry.scad), [dimensions](../../../mechanical/antenna-fdm.json), [construction guide](../../ANTENNA_REVA.md), [complete CAD audit](validation.json) and [body print comparison](print-support-comparison.json) are the current evidence. CAD status is authoritative only when these generated reports show `CAD_PASS: true`.

| Required check | Geometry and evidence |
| --- | --- |
| Both jackets clear frame mounts | Ø6.5 maximum design-envelope jackets checked against actual carrier/lid, four unchanged forks, main case and native components; attachment axes remain R104.5 at65/115/245/295°, mating plane Z3 |
| Enclosure assembly/removal | Upper opening reaches the component-side service face; remove forks and cover, unplug J4/crossing harnesses, then move body +X30 while cable/cartridge stay fixed; cover withdrawal −X25 and body movement checked at1 mm stations |
| Bend radius | Paired R30 centreline fillets with smooth height rise; calculated minimum 3D inside-jacket radius26.65 atØ6.5; above the conservative4D=26 fixed-installation reference |
| Two stripped ends and splice PCB | Two Ø6.5 ×4.5 mm stub envelopes at Y65.5..70; PCB reserve14 Z ×11 Y ×1.6 X, solder/wire projection≤1.2; shared fan-out reserve14.5 ×7.2 ×6.9 above J4 withdrawal space |
| E-feed service and separation | Printed partition Z14.5..15.7 below J9's Z16.7 envelope, giving1.0 nominal separation; J9 connector/feed service corridor checked separately |
| Strain relief | Twin curved V saddle with a nonconductive strap through two1.2 ×2.7 slots; both jackets held before the stripping stations; strap space and clamp hardware checked |
| No new FDM supports | Closed carrier/lid/cartridge/saddle/quarter STLs facet-audited in their supplied print orientations; body/lid overhang planes and areas compared to the pre-entry baseline |
| No external splice box | No active service-box parameters/modules or external cable-core joints; physical frame/lid meshes and assembly preview refreshed |

The cable enters at Y84, nominal centres (X+3.466,Z10.7)/(X−8.243,Z10.7). Both stripping stations lie inside at Y70, X+1.5/−5.5. There is approximately14.24/14.40 mm of intact internal jacket before stripping. The 719.83 mm jacket path is a CAD estimate between these stations, not a production cut length: stripped-core and assembly allowance remain to be added.

All eleven antenna mechanical joints use **ordinary A2 stainless M3 screws and DIN934 full hex nuts**; no insulating or special thin fasteners are required. The cover/cassette uses M3×6 and the saddle M3×8 DIN7991; frame/forks use M3×12 DIN7991; forks/body use M3×10 DIN912. Catalogue dimensions: [DIN7991 countersunk screws](https://www.woodstockindustrial.com/specs/din-7991), [DIN934 full nuts](https://www.woodstockindustrial.com/specs/din-934), [DIN912 cap screws](https://www.woodstockindustrial.com/specs/din-912). Specify DIN7991 headsØ6.0, rather than assuming every countersunk standard has the same head size.

The two cover axes move only locally to Y/Z78.5/−0.5 and63/19.4. Ø3.4 bores andØ6.4 ×1.7 countersinks fit the normal screws in the existing2.5 mm cover. Small flat-backplate lands and0.6 mm-deep nut seats support full nuts with1.0 mm plate remaining and full M3×6 thread engagement, clear of native PCB cover posts, splice PCB and E-feed reserves. A local backplate notch clears the existing PCB cover post with0.3 radial allowance, and the saddle arm has a small step around the PCB locating rail. The head clearance trims only the rail’s outer face, retaining at least0.8 mm and preserving its locating datum. The saddle axis is76.2/5.8; its local arm grows0.6 toward+X and1.0 toward−Y to support the larger countersunk head. A45° open tool channel passes the right strap front web while retaining its1.0 mm thickness and at least1.8 mm height above the channel. Both curved cable profiles and strap slots are unchanged.

| Hardware / check | Selected dimensions / native result |
| --- | --- |
| Entry screws | Two A2 M3×6 cover/cassette bolts and one M3×8 saddle bolt, all DIN7991; pitch0.5, headØ6.0 ×1.7, 2.0 AF hex drive; reversed saddle head flush at X−9.6 |
| Full nuts | Eleven A2 M3 DIN934; **nominal thickness2.4**, AF5.5; conservative regular hex6.35 across corners; cover/fork thickness collision envelope2.5 |
| Saddle nut fit | AF5.8 through-cover window, bearing at X−14; ordinary2.4 nut fully recessed; native saddle fit also checked at3.0 thickness |
| Frame and fork joints | Four M3×12 DIN7991/frame screws and four M3×10 DIN912/body screws; existingØ3.6 holes, axes and mating faces unchanged; cap headØ5.5 ×3.0/2.5 AF drive. LocalØ9.4 underside fork spotfaces clear a5.5 AF nutdriver/socket≤9 OD; body nuts captured1.0 into inner walls, retaining1.5 wall, fitted before PCB; external key service |
| J4 service clearance | **Minimum complete saddle/hardware1.0**; head1.1; saddle nut5.5. Native test expands J4 reserve1.0 in all axes with0.001 allowance |
| Saddle key clearance | **At least0.4 nominal** for ordinary2mm AF L-key, conservativeØ2.4 shaft, short leg18/long leg60;60° filled turn from−Y toward−Z; expandedØ3.198 sweep includes strap reserve |
| Nut tool clearance | Ordinary5.5 AF spanner, conservative14-diameter/4-thick head and60-long handle toward−Y; X−18.5..−14.5; expanded0.399 in all axes proves≥0.4 |
| Tool service phase | Four forks and cover removed, body withdrawn+X30, J4 unplugged/output harness parked; tighten before restoring body and cover |
| Saddle printing | 1.1 bearing web behind head; countersink/tool channel have45° teardrop roofs; local front relief stays open. No new support planes |
| Shield gap | Full metal hardware tested against the complete6mm gap band at90°; no screw/nut bridges either edge; sole J4.7 return unchanged |
| Cable / E region / PCB | Both cable profiles and strain slots, bend radius, partition, PCB/J4, frame/mount/control interfaces unchanged; full assembly/service suite rerun |

The cable termination, PCB reserve, partition and saddle remain inside the main enclosure. Current dimensions and source links are stored under `saddle_clearance_correction` in [the complete report](validation.json); [preservation evidence](saddle-preservation.json) compares this M3 change with the completed entry workspace immediately before it. Retain the body-wall full nuts with a small removable adhesive dab at an outer edge, keeping threads/bearing faces clear; their hex pockets counterhold them when the external screws release the forks. Capture the frame heads before the bonded ring lid is installed; frame nuts service from below. Purchased-part and printed fit, retention and strap grip still require prototype fitting.

For service, support the receiver and remove all four fork parts. Release the cartridge's two front-accessible M3 screws and the existing cover/PCB fasteners, keeping cable/saddle/cartridge stationary. Withdraw the component-side lid25 along−X, unplug J4 and any crossing harnesses, then move the enclosure/PCB group30 along+X. J9/whip may remain with the moving body; disconnect J9 before separate PCB removal. Reverse for assembly. Normal battery-hatch service leaves the forks and cartridge in place. The audit also checks alignment tools, external connector service, cartridge screw tools, J4 withdrawal, stripped-end/fan-out reserves and shield-return routing. Initial seating faces are excluded by±0.001 mm only where parts deliberately contact; the frame screw cones use a1 µm radial contact allowance only in the plastic-seat probe; material collisions elsewhere fail.

The [assembly bounds](assembly-bounds.json) cover the insulated cell, whip and circular hoop during service. They also justify cropping the moving native solids at Y60.5: the main entry plastic, inward jackets and shield-return wire are above that plane. The upper bolt land starts atY60: its0.5 mm strip below the native crop is checked separately against the shell cavity, PCB/control/component bounds, giving at least0.4 mm X separation throughout +X motion. Captive body nuts also keep disjoint Z intervals, with at least5.2 mm separation from all fixed parts. Upper component envelopes and controls remain in the motion check; filling the PCB's mounting holes makes its substrate envelope conservative. Lower parts cannot reach the entry during the fixed-orientation X motion. The retained saddle screw/nut are also included in both cover and body withdrawal. The full report records model-input and native probe/log hashes for freshness checks. The audit includes the90° countersunk head profile and rim, saddle hardware against the physical strap loop, saddle/cover hardware separation, the1.0 J4 margin, saddle-key/spanner access with0.4 margins, all metal mount hardware against plastic and components, and the full shield-gap band, alongside the previous assembly checks.

Frame OD228 and the major cable circleØ219.6 remain. The local inward entry closes inside the enclosure: a straight A/B closure gives an area proxy2.67% below a full circle, not a new specified winding diameter or measured inductance. The shield retains its6 mm gap at90°, sole J4.7 return and isolation from enclosure foil/TP4. Logical W1/W_RX/W_VR counts6/1/3 and matching W1/W_VR A→B polarity remain. Receiver PCB, component locations, body roll and controls remain unchanged; the frame audit compares every hardware/reference file byte-for-byte with the baseline.

![Upper entry](../antenna-build-view/G-lead-exit.png)

![Internal splice reserve and E-feed partition](../antenna-build-view/L-internal-splice.png)

![Cover and body service](../antenna-build-view/M-service-removal.png)

The radius comparison uses the [LAPP LiYY family fixed-installation4D reference](https://products.lappgroup.com/online-catalogue/data-communication-systems/low-frequency-data-transmission-cables/din-colour-code/unitronic-liyy.html?type=1664268841). Exact supplier/article remains pending; Ø6.1 nominal andØ6.5 maximum are design envelopes, not manufacturer tolerances. Service avoids repeatedly flexing the entry bends; the manufacturer's occasional-flexing10D reference does not qualify those bends as a flexing harness.

**Physical and slicer validation remain pending.** Measure the supplied cable, qualify a printed fit coupon, independently pull-test both jackets without PVC crushing, dry-fit actual fasteners/J4/J9 and confirm core dressing within the reserve. Actual splice-board layout, core colours, solder insulation and strip/cut lengths are not supplied in this mechanical task. Slice in the real QIDI Q2/0.4/PETG profile with supports disabled and inspect walls, slots and local mouths. CAD collision/facet checks do not measure print shrink, extrusion paths, grip force, service ergonomics or RF performance. Perform normal first-Rev-A CT1/RV4/RF verification.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/verify-antenna-entry.py --jobs 2
python3 scripts/verify-antenna-fastener-outputs.py
python3 scripts/review-antenna-structure.py --verify-exports
python3 scripts/draw-antenna-fdm.py
python3 scripts/render-antenna-build-view.py --jobs 2 --display :96
```

For diagnostics, `verify-antenna-entry.py --probe NAME` runs selected checks without replacing the full report. `--support-only` repeats the body comparison against existing fresh main-body exports. [Local fork output/support evidence](fastener-outputs.json) confirms no added native fork support footprint: spotfaces expose the existing pad plane above the inherited steep fork undersides. This comparison retains inherited fork print handling; it does not qualify those legacy arms as support-free. The thirteen carrier/lid/cassette/saddle/quarter/lap meshes retain their zero-support facet qualification, and shell/cover support changes are checked separately. Four regenerated `fork-*-native.stl` files retain assembly coordinates.

Working SCAD/logs live under `build/antenna-enclosure-entry/`; print STLs under `build/antenna-reva-print/`: `frame`, `insulating-cover`, `splice-cassette`, `entry-saddle`, `main-enclosure`, `main-service-cover`, optional quarters and the curved structural lap `splice`. That optional lap is a plastic frame joint, not an external electrical splice box. No electrical PCB or fabrication artifact is changed.
