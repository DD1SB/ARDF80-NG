# Rev-A narrow/deep LiYY frame: structural and FDM review

**Implemented baseline:** one open cradle for **LiYY 10 × 0.14 mm², unshielded**, in a **10 radial × 17 Z mm** faceted hoop, closed by a separately printed bonded structural lid. The original narrow/deep appearance is retained. The former ten-groove CuL model at `71517a72a4cea4d1f3978da6430422990267a1db` is a historical fallback; the 19.1 × 3.2 plate was a rejected intermediate design. Neither broad section is the active antenna model.

![OLD / NEW normal cross-sections](validation/antenna-structural/section-comparison.png)

## Section properties and limits

**CONFIRMED BY CAD / CALCULATION:** the table uses the normal radial section away from mounting bosses, upper entry mouths, notch and four keeper ribs. Coordinates are radial **r**, height **z**, and local tangent as beam direction. `I_r = ∫(z−zc)²dA` governs out-of-plane bending; `I_z = ∫(r−rc)²dA` governs bending in the loop plane. Signed polygon integration removes voids and applies each section's centroid/parallel-axis terms. No cable, foil or adhesive stiffness is credited.

| Section | Radial × Z envelope, mm | Plastic area, mm² | I_r, mm⁴ | I_z, mm⁴ | Out-of-plane ratio to 71517 | In-plane ratio to 71517 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original gross solid reference, **not actual plastic** | 10 × 18 | 180.00 | 4860.00 | 1500.00 | 6.39× | 0.452× |
| Original native C-section at 15°, excluding ribs/ears | 10 × 18 | 60.11 | 2773.93 | 295.46 | 3.65× | 0.089× |
| Rejected grooved flat plate | 19.1 × 3.2 | 57.52 | 45.58 | 1782.10 | 0.060× | 0.537× |
| Historical 71517 CuL carrier + bonded lid | 19.1 × 8.4 | 91.64 | 760.78 | 3319.38 | 1.00× | 1.00× |
| **Selected LiYY carrier + bonded lid** | **10 × 17** | **93.96** | **3173.73** | **1050.75** | **4.17×** | **0.317×** |

The new section has **69.63×** the rejected plate's out-of-plane I and **0.590×** its in-plane I. Against the **actual original C-section** it has **1.144× out-of-plane** and **3.556× in-plane I**. Against a hypothetical completely solid 10 × 18 rectangle it has 0.653× and 0.701× respectively. Keeping the original silhouette does not imply the original frame was solid.

The original section was reconstructed from `3e1b513d62bcdc0319e47f95513b81631adca82c`: R104–110/Z−9..9 core, R104–108/Z−7..7 inner relief, two R110–114/1.5-high outer flanges, and ten clipped Ø0.8 twelve-sided side-groove cutters. This is the actual normal section; decorative ribs and attachment regions are excluded from both comparisons. Historical plate/fallback properties come from 71517's committed audit. [Reproducible section data](validation/antenna-structural/section-properties.json).

**DESIGN ASSUMPTION:** equal effective longitudinal PETG modulus and effective bonded composite action. Local rigidity scales as E × I; these ratios do not predict exact whole-ring deflection, torsion, impact strength or fatigue. Print anisotropy, creep, adhesive shear/peel and attachment compliance remain unmeasured. No PETG modulus or density is invented.

An independent radial cut through the exported binary STLs at 15.4° gives area 93.9565 mm², I_r 3173.61 mm⁴ and I_z 1050.64 mm⁴. It matches the ideal radial profiles within 0.02%; the small difference comes from the one-degree circular facets. The audit records both values rather than treating the ideal revolution as an exact mesh measurement.

With the carrier and lid freely sliding but sharing curvature, their individual I_r values sum to **1432.15 mm⁴**, only 45.1% of the bonded value. Two dry locating lips do not establish the reported 4.17× result. Bond **both** 2 mm overlaps to transfer circumferential load. Adhesive selection, preparation/cure, bond durability and PETG creep are **TO BE FINALIZED BEFORE PRODUCTION BUILD / TO BE VERIFIED ON REV-A HARDWARE**.

Actual closed-mesh volumes are **48.684 cm³ carrier +17.633 cm³ lid =66.316 cm³**, including the local service bay, bosses and keepers. The 71517 pair was 61.238 cm³: **8.29% more plastic volume** for a much narrower/deeper hoop. This is not measured mass. [Mesh volumes](validation/antenna-structural/mesh-section-audit.json).

## Why the old shape failed and the new shape prints

The original C-section's upper flange projects above empty air, and its side-facing circular winding channels have unsupported upper halves. Continuous roofs around the hoop cannot be made support-free by declaring the STL watertight. Rounded lower expansions also need slopes compatible with layer support.

The selected carrier starts on a flat annular bed-contact face. Two 0.8 × 0.8 lower 45° facets reach its vertical inner/outer walls. A 1.6-minimum floor rises into the **6.8-wide,3.4-deep 45° V cradle**. The void grows upward; there is no printed roof. Cable insertion is entirely from above after printing. The carrier continues to Z18 in assembly coordinates; it is 15 high above the unchanged Z3 fork datum.

The separate 2 mm lid has 0.8 top-edge chamfers, leaving 1.2 edges. **Print it inverted, smooth foil face down.** Its expanding bevels are 45°; its 1.2 × 2 locating lips, 1.2-wide keepers grow upward from supported plate. The lid never prints spanning the carrier cavity. Flip it for installation after the cable and series-link checks. The full model contains no circular bore, keyhole roof or circumferential bridge for the jacket.

Nominal outside width 10, OD228 and cable centrelineØ219.6 constrain the **outer wall to 0.8 mm**. The inner wall is 2.4, floor 1.6 and lid 2.0; two bonded 1.2 lips complete the section. Thus 0.8 is a justified two-extrusion outer wall, not a fragile snap feature. Slicer paths must confirm that wall continuity. Increasing the outer wall at the same channel width would force a radial/OD change.

The height is **17 instead of the approximate 18 mm target**. Keeping the unchanged Z3 attachment plane and body/whip geometry leaves **0.70 mm nominal E-whip clearance** over the lid plus 0.05 preview foil. An 18-high section at the same datum would overlap the unchanged whip envelope. Foil thickness is not selected, and actual flex/warp/whip clearance is a physical check.

## Joint, cable fit and local load paths

The 0.2 radial lip space is an adhesive clearance, not a guaranteed printer fit. Each overlap is 1.2 thick × 2 deep. All fastening/bonding features avoid sub-0.8 snap details. Carrier base down and lid foil face down each have true XY bounds **228 × 228**, with 26 per side on the 280 bed. Heights above their STL bed datum are **15.0 carrier /7.35 lid**, the latter including inverted keeper ribs. Both require **zero support by geometric design**.

**DESIGN ASSUMPTION:** jacket nominal 6.1, maximum fit 6.5. This is not a manufacturer's tolerance. In the V, cable centre height is `Z4.6 + OD/√2`; the largest assumed cable crown is Z12.446. Keeper underside Z12.65 leaves 0.204, and nominal cable crown Z11.963 leaves 0.687. Lips at Z16–18 are above the jacket. The actual supplier/article is pending; LAPP's 10×0.14 article 0028210 is 5.2 nominal. [Procurement and practical construction](ANTENNA_REVA.md).

The four fork axes **R104.5/65°/115°/245°/295°**,3.6 holes and Z3 mating plane are unchanged. Inward bosses to Z5.4 have open countersinks and tool access, joining the deep inner wall with 45° gussets. Standard A2 M3×12 DIN7991 headsØ6.0 sit flush at Z5.4, installed/captured before cable/lid, with ordinary M3 DIN934 full nuts (AF5.5/thickness2.4). LocalØ9.4 underside fork spotfaces clear nuts and a≤9 OD5.5 AF nutdriver/socket; arms, axes and mating faces stay fixed. Fork/body joints use M3×10 DIN912 and the same full nuts captured in1.0-deep inner-wall pockets with45° roofs and1.5 wall remaining. Exact preload/printed fit remain prototype checks. Whole-solid hardware, assembly and service checks are empty.

The110° external splice box is removed. Two open upper mouths route intact LiYY through R30 bends into the main enclosure; jackets are stripped there and all seven links use the internal14×11 PCB reserve. An insulating partition separates the splice bay from J9/E feed; a separately printed saddle/strap provides strain relief. See [direct-entry/service review](validation/antenna-enclosure-entry/README.md). Major circular pathØ219.6 is unchanged; a straight internal closure gives an area proxy2.67% below a full circle, to verify during normalRF alignment. Local entry/bolt cutouts interrupt the normal section: **3173.73 does not apply at every location**. Inspect local flex/bond load transfer at both mouths on the first print.

## Shield and RF boundary

Bond and test the insulating lid before copper installation. The accessible foil substrate runs top/outside/underside over flat/faceted plastic; the inner face remains open. Its developed normal path is approximately 34.46 mm, not a production foil cut width. Preserve one **6 mm gap at 90° across every foil face**, sole J4.7 return, left upper-entry shield return, and no hardware/TP4 bond. **NEVER BRIDGE SHIELD GAP.** Provide qualified dielectric backing over the small shield-lead notch; exact foil, adhesive/backing and termination remain TBD.

All 10 cable cores occupy the same nominal 219.6 jacket path, using 6/1/3 groups and seven B→A series links. Core lay, PVC/inter-core capacitance, foil spacing and service links can change RF behaviour. W1 L/Q, coupling/loading, CT1 coverage, sensitivity and RV4/V/R rear minimum remain **normal first-hardware verification**, with the existing receiver values unchanged.

## Evidence and remaining checks

- [CAD audit](validation/antenna-fdm/validation.json): closed single-shell binary STLs, actual bounding boxes, every above-bed facet≤45° from vertical, no real roofs/bridges, separate print/debug geometry and empty carrier/lid/cable/lead/fork/body intersections. It also checks unchanged hardware/reference files and native J4 pin anchors.
- [Support-facet record](validation/antenna-structural/support-footprint.json): references current whole-mesh checks; the earlier 71517 wall-footprint proof is superseded.
- [Actual exported-STL layer sections](validation/antenna-fdm/README.md): first, lower, cradle, half, upper/service and lid sections. These are CAD sections, **not slicer screenshots/G-code**.
- [Build images](validation/antenna-build-view/README.md): complete hoop, transparent single cable, logical groups, normal cross-section, lead exit, shield and both print orientations.

**SLICER VALIDATION PENDING:** no compatible slicer is installed. Slice both complete STLs in the actual QIDI Q2/0.4/PETG profile with supports disabled; inspect two-extrusion outer walls,45° layer growth, cradle openness, continuous perimeters, lid lips, tie slots and lead exits. Confirm no support or long bridging paths and capture real layer screenshots when available. CAD facet checks do not establish extrusion widths, first-layer adhesion or PETG process quality.

**TO BE VERIFIED ON REV-A HARDWARE:** supplied-cable/printed fit, warping, countersunk heads, lid seating/keeper clearance, foil/whip gap during flex, bond load transfer/slip/peel/creep, repeatable whole-ring bending/recovery and handling loads, then normal CT1/RV4 RF alignment. Record the applied load, grip/attachment and measured deflection rather than inferring them from I. No measured structural qualification or RF performance is claimed.

```sh
python3 scripts/antenna_fdm.py
python3 scripts/verify-antenna-build-view.py --jobs 2
python3 scripts/verify-antenna-entry.py --jobs 2
python3 scripts/review-antenna-structure.py --verify-exports
python3 scripts/draw-antenna-fdm.py
python3 scripts/render-antenna-build-view.py --jobs 2
```

Physical exports reside under ignored `build/antenna-reva-print/`: `frame.stl`, `insulating-cover.stl`, four `frame-quadrant-*.stl`, four `cover-quadrant-*.stl`, and `splice.stl`; internal `splice-cassette.stl`/`entry-saddle.stl` and updated enclosure/cover exports. No STEP tooling is available for a new hoop STEP. The native SCAD/STLs are the mechanical outputs; electrical/PCB/fabrication and immutable reference files remain unchanged.
