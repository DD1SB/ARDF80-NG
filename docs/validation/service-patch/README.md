# Rev-A service/battery patch validation

Baseline: `bdd2a7eab5948d796d7e3a108d026ca0f8690a13`. See [review](../../REVA_SERVICE_PATCH.md).

- `electrical-scope.json`: exact non-text native PCB AST, unique object IDs, immutable hardware/BOMs, ERC/DRC/parity, label clearances and domains.
- `label-mapping.json`: all connector/test/control text and the fresh schematic/native pin maps used to verify it.
- `all-net-connectivity.json`: independent native physical traversal of every fitted PCB net.
- `mechanical-fit.json`: 2.00 mm nominal cell/J7 end gap; 0.80 mm bounded worst-case gap; maximum wrapped/tabbed pack, FDM registration and compliant foam; unchanged board/control/loop/roll anchors.
- `*-hard-parts.log`, `RV2_cradle.log`, `*alignment.log`, `*driver.log`, `battery_lift_hatch.log`, `*forks*.log`, `plug_access.log`, `jack_foil_keepout.log`: empty collision intersections. `end_foam_hard_parts.log` uses 0.01 mm skin erosion to exclude designed contact surfaces.
- `*-part.log`: manifold lid/hatch/cradle STL exports (working meshes stay under ignored `build/service-patch/`). `assembly-preview.log`: complete concept CSG compilation.
- `step-fit.json` / `step-reimport.log`: unchanged release STEP re-opened through OCC, all 72 solid BREP bodies retained.
- `front-service.*`, `back-service.*`, `back-functions.*`: actual native stroke artwork, B sides mirrored for reading from their own face; reviewed for readability and pad clearance.
- `release-refresh.json`, `release-validation.json`, `gerber-archive-manifest.json`: only affected artwork/assembly/reports regenerated; copper/masks/outline/drills/BOMs/CPL/paste/STEP untouched; nine-file archive content/CRC verified.
- `source.sha256` retains complete prior release source-hash coverage; `reference.sha256` is unchanged.

All CAD/tolerance conclusions are design checks, not measurements. Measure pack/printed pocket, qualify foam force, NTC contact and installed fit before use. Rev A remains PROTOTYPE / HARDWARE VALIDATION PENDING.
