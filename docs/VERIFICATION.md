# Reproducing the Rev-A checks

Run commands from the root of a full Git clone. Calculations and package integrity checks use the Python standard library. The repository has no application dependency lockfile, firmware build, distributor API requirement or test-fixture data from an assembled receiver.

| Tool | Tested configuration | Use |
| --- | --- | --- |
| KiCad | 10.0.6 for fabrication and pinned CI image, 10.0.8 for an independent design-rule check and PCB rendering | Install matching stock symbols, footprints and package models; open `hardware/kicad/ardf80-ng.kicad_pro`. The library tables use KiCad variables and project-relative paths. |
| CPython | 3.12.3 | Engineering calculations, package and BOM checks. Older release/placement tools also use the system Python's KiCad `pcbnew` module. |
| ngspice | 42 | Optional transistor-model VFO transient runs. Public CI runs the analytic models. |
| OpenSCAD | 2021.01, CGAL | Mechanical parts, intersections and service checks. Install Pillow and DejaVu Sans for annotated previews. Historical release drawing scripts also use ImageMagick 6 and Poppler. |
| Ruff | 0.11.13 | CI checks Python syntax, undefined names and invalid control flow. |

## Publication checks

```sh
python3 scripts/check-publication.py
ruff check --select E9,F63,F7,F82 scripts
mkdir -p build/check
kicad-cli sch erc --severity-all --exit-code-violations -o build/check/erc.rpt hardware/kicad/ardf80-ng.kicad_sch
kicad-cli pcb drc --schematic-parity --severity-all --exit-code-violations -o build/check/drc.rpt hardware/kicad/ardf80-ng.kicad_pcb
```

Initialize KiCad's default global library tables on first launch. On a fresh headless Linux install use the stock `sym-lib-table` and `fp-lib-table` from the KiCad template directory in the user's KiCad 10.0 configuration. The pinned workflow shows the exact commands for its disposable profile. Two cached library symbols have a legacy `KICAD9_SYMBOL_DIR` property for the optional generic Simulation_SPICE.sp file. For that generic simulation property, point the variable at the installed KiCad symbols directory. Rev-A calculations and ERC/DRC use the published project and stock KiCad 10 libraries. [Workflow](../.github/workflows/verify.yml)

The Python check verifies the source and artifact hashes, checks all nine Gerber ZIP members against their individual files, reconciles the procurement BOM and fitted/SMT placements with the engineering BOM, and executes the M2–M5 electrical model assertions. The native PCB SHA-256 is `8e6645b1ab1099203801f46799a6de65da5f54c3f79893d2611969382424cca2`. For the complete assembly data, use the fabrication package including its manual parts and off-board wiring. [Package guide](../hardware/fabrication/rev-a/README.md)

## Exporting board files

These commands write a new schematic PDF, board artwork and drill set into the ignored build directory. Use the packaged assembly maps, stencil and placement CSVs for the manual/SMT split and the documented CPL datum. Generate a board preview with the stock 3D models installed.

```sh
mkdir -p build/export/gerbers build/export/drill
kicad-cli sch export pdf -o build/export/schematic.pdf hardware/kicad/ardf80-ng.kicad_sch
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts \
  --use-drill-file-origin --check-zones -o build/export/gerbers/ hardware/kicad/ardf80-ng.kicad_pcb
kicad-cli pcb export drill --format excellon --drill-origin plot --excellon-units mm \
  --excellon-separate-th -o build/export/drill/ hardware/kicad/ardf80-ng.kicad_pcb
kicad-cli pcb render --rotate 18,0,85 --width 1500 --height 620 --zoom 1.85 \
  --quality high --background opaque -o build/export/board.png hardware/kicad/ardf80-ng.kicad_pcb
```

## Optional reproductions

- **Oscillator transient.** Install the locally acquired BC847B model, then run `python3 scripts/simulate-m3.py --output build/m3/spice`. Compare `summary.json` with the recorded cases. Supply, transistor gain and loss sweeps test modelled startup and clock-buffer excursions. The varactor uses constant small-signal capacitances at each bias. Phase noise, drift and physical startup margin require measurements. [Acquisition instructions](../reference/README.md) · [Recorded results](validation/m3/spice_summary.json)
- **Frame and enclosure.** Run the build-view, entry and fastener checks in the documented order using OpenSCAD on PATH. The geometry probes generate meshes in `build/` and refresh reports under `docs/validation/`. Log timings, temporary probe source hashes and render metadata can differ between machines. Compare geometry, connectivity and pass criteria. A graphical or virtual X display is needed for annotated image rendering. Use a disposable full clone if you want to compare regenerated reports. [Commands and service checks](validation/antenna-enclosure-entry/README.md)
- **Fabrication.** Use the drill-file origin for the seven Gerber layers and **plot** origin for the separate metric PTH/NPTH Excellon files. File headers contain a creation time and KiCad build identifier. The release manifest and Gerber archive manifest preserve the distributed bytes. [Source and artifact hashes](../hardware/fabrication/rev-a/reports/)
- **Historic checks.** Milestone scripts perform stage-specific Git comparisons. The M6 cradle arithmetic uses pre-routing placement envelopes. On the current sources it flags RV2. It reproduces its recorded result on the corrected M6 source snapshot; the service-patch geometry check uses the final board placement. Several historical verifiers also expect the private reference archive. Use the current publication checks for a clean public checkout. [Current mechanical evidence](validation/service-patch/mechanical-fit.json) · [Engineering revision map](engineering-revisions.json)

## Publication verification record

- KiCad 10.0.6 (clean profile with stock global tables) and 10.0.8 both returned zero ERC and DRC violations, zero unrouted items and zero schematic/PCB parity issues.
- A fresh schematic netlist matched the published values, footprints, MPNs and connectivity for 178 component records and 107 nets.
- Replotting the service-labelled PCB with 10.0.6 reproduced the plot and drill commands in all seven Gerbers and both drills. Only creation dates and KiCad build identifiers differed.
- M2–M5 calculations and the optional ngspice 42 nine-case summary reproduced the archived JSON. Simulations and design-rule checks establish no measured sensitivity, null depth or runtime.
- The corrected-M6 calculation reproduced its historical JSON at that revision. A fresh OpenSCAD intersection of the native final RV2 footprint courtyard envelope and current cradle was empty. Printed tolerances, material strength and loaded antenna behaviour still require physical tests.
- OpenSCAD 2021.01 passed the current build-view mesh and support checks, all 40 enclosure clearance and service-motion probes, the four fork exports and the structural section review. These are CAD results. [Entry and service evidence](validation/antenna-enclosure-entry/README.md)
