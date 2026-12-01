# Engineering guide

The hierarchical design in `hardware/kicad/`, the Rev-A per-reference BOM and the service-labelled fabrication package define the electrical build. The current antenna guide and native mechanical sources define the cable, frame and grip. Engineering baselines in earlier reports record what was known at each milestone.

| Topic | Where to start | What to use it for |
| --- | --- | --- |
| Requirements and architecture | [Project overview](../README.md), [design rationale](DESIGN.md), [interface map](../hardware/INTERFACES.md) | Compare the development target with actual Rev-A signal flow, supply domains and connector pin assignments. |
| Frame and magnetic input | [Antenna build guide](ANTENNA_REVA.md), [winding data](ANTENNA_REVA_BUILD_DATA.csv), [M2](MILESTONE_2.md) | Build and align W1, W_RX, shield and CT1. The M2 coupling and loading values are model assumptions. |
| Front/back sense | [M5](MILESTONE_5.md), [bring-up](BRINGUP_REVA.md) | J9 whip, high-impedance E buffer, W_VR injection, isolation and RV4 balance. |
| QSD and clock | [M2](MILESTONE_2.md), [M3](MILESTONE_3.md), [clock schematic](../hardware/kicad/03_vfo_clock.kicad_sch) | Switch states, varactor VFO, Schmitt buffer, divide-by-four and startup model. All settings are analog. |
| Baseband and audio | [M4](MILESTONE_4.md), [J7 update](J7_PJ324M0_REVA.md) | Differential gain, sideband selection, filter, ganged level control and headphone wiring. |
| Power | [Power design](POWER.md), [M1](MILESTONE_1.md), [current schematic](../hardware/kicad/01_power.kicad_sch) | Trace raw cell negative, protected ground, charge supervision, regulator and rail links. |
| Assembly and procurement | [Fabrication and assembly](../hardware/fabrication/rev-a/README.md), [purchasing guide](BOM_PROCUREMENT_REVA.md), [mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv) | Choose exact or generic components, establish board datum and orientation, distinguish SMT, manual and off-board items. Use current antenna guide for frame materials. |
| Enclosure and antenna mechanics | [Mechanical sources](../mechanical/README.md), [direct cable entry](validation/antenna-enclosure-entry/README.md), [service patch](REVA_SERVICE_PATCH.md) | Print orientation, internal splice, strain relief, battery access and jack clearance. |
| Verification and limits | [Reproduction](VERIFICATION.md), [bench sequence](BRINGUP_REVA.md), [acceptance](ACCEPTANCE_REVA.md), [roadmap](ROADMAP.md) | Separate design-rule checks, simulation, prototyping and field measurements. |
| Visual references | [German A1 schematic](../hardware/presentation/rev-a/ARDF80-NG_RevA_Gesamtschaltplan_A1.pdf), [rear service map](../hardware/fabrication/rev-a/assembly/ARDF80-NG_RevA_service-labelling.pdf) | Read the circuit or locate connections at the workbench. Use the hierarchical project for edits. |

[![Rev-A QSD and differential baseband schematic, sheet five](../hardware/presentation/rev-a/qsd.png)](../hardware/fabrication/rev-a/assembly/ARDF80-NG_RevA_schematic.pdf)

## Design history

M1–M5 describe successive circuits. Their early stub sheets, component options, calculated limits and ERC results belong to those stages. The original PRX80/PRX80S brief and FJRX85 reference in the design notes explain the early engineering choices. The current development benchmark is the FJRX84.

The broad M6 floorplan was superseded by the narrow in-loop grip. M7A records partial routing, M7B completed routing, and M7C froze the first fabrication package. Later changes replaced the Same Sky jack with the threaded XKB part and revised the service silkscreen and battery clearance. The frame moved from individually wound wire to one LiYY 10 × 0.14 mm² cable with both ends entering the upper enclosure. The 10 × 0.25 mm² study, side splice box and individual-wire carrier are historical alternatives. [M6](MILESTONE_6.md) · [M7A](MILESTONE_7A.md) · [M7B](MILESTONE_7B.md) · [M7C](MILESTONE_7C.md) · [Multicore evaluation](ANTENNA_REVA_MULTICORE_EVALUATION.md)

Milestone BOMs, validation directories and the M7C design-state snapshot retain their original scope. The native hardware and mechanical source history is available in 21 sanitized commits. Development IDs cited by older reports map to public Git IDs in the revision index. Exported netlists and rendering records use repository-relative paths in this edition. Historic whole-tree and private-reference hashes refer to the development archive. Stage-specific checks that require those inputs run there. [Revision index](engineering-revisions.json) · [Reference policy](../reference/README.md)
