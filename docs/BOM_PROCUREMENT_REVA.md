# Rev-A prototype procurement BOM

[BOM_PROCUREMENT_REVA.csv](../hardware/BOM_PROCUREMENT_REVA.csv) is the purchasing view for one or five prototypes. [BOM_REVA.csv](../hardware/BOM_REVA.csv) remains the unchanged engineering/assembly source. No schematic, PCB, component value, fitted decision, footprint, routing, fabrication, CPL or mechanical file has been changed. Nothing has been ordered.

The electrical source is release `2b8505129a79ad33fd0c54518243f75789cc4927`. Work began at clean commit `dace0f5ec681bb2fa9d802449b21e87b9e6137a4`, which includes the subsequent mechanical orientation correction. That correction is preserved too.

The CSV contains **73 fitted purchasing lines covering 156 components**: **29 GENERIC** and **44 EXACT** lines. It also contains four zero-purchase DNP rows and one zero-purchase PCB-feature ledger row for TP1–TP18. Thus all **178 engineering references** appear exactly once across 78 CSV rows. SW2 is the single fitted OFFBOARD line; it is included in the 73 fitted lines. The 155 fitted on-board parts retain their assembly classifications.

To build a shopping list, filter out `OPTIONAL_DNP` and `PCB_FEATURE`, choose `Recommended_buy_qty_1` or `Recommended_buy_qty_5`, and check the selected supplier cart. Fill `Already_on_hand` yourself; blank means unknown, including J1 USB-C. The buying quantities assume no existing stock. Supplier stock, MOQ, shipping and price must be checked when ordering.

## Aggregation and electrical requirements

References share a purchasing line only when nominal value, footprint/package, tolerance, dielectric, relevant voltage rating, temperature coefficient, technology, fitted/DNP state and assembly class agree. EXACT parts must also have the same qualified MPN. Functional positions alone do not justify combining electrically different parts. All original references and source MPNs remain traceable in the CSV and [reference-coverage.csv](validation/bom-procurement/reference-coverage.csv).

Examples of deliberate separation and grouping:

- Ordinary 10 kΩ 1% resistors are separate from R51/R52, which use 10 kΩ **0.1% thin film, 25 ppm/°C** parts. The 2.2 kΩ and 442 Ω gain resistors retain the same precision requirements.
- R56 and R63 are both 47 Ω but remain separate: 0805/0.125 W versus 1206/0.25 W.
- C16–C19 are one EXACT 270 nF X7R sampling-capacitor line, bought as the same type/lot. Historical permission to change all four capacitances is not a procurement substitution.
- C0G/NP0 capacitors retain 2% tolerance, 50 V rating, stable dielectric and exact source MPN. Identical C27/C32/C33 or C40–C43/C52 can share a line despite different circuit roles.
- CT1/CT2 are identical Vishay trimmers and share a quantity-two line. RV1/RV3 remain separate exact mechanically constrained parts. Both controls remain directly PCB mounted; SW2 remains off-board through J10.
- The four DNP connector labels remain separately traceable and have zero purchasing quantities. TP1–TP18 are fabricated copper pads, not eighteen discrete components to order. Their ledger line has reference count 18 and zero purchase quantities.

`Qty_per_PCB` always equals the number of references on the line. `Qty_1_PCB` and `Qty_5_PCB` are fitted **purchased-component** requirements; both are zero for DNP and bare PCB features. `Recommended_buy_qty_*` includes spares and supplier minima. Quantities are pieces, never reels.

## Exact parts and commodity examples

**EXACT** covers ICs, semiconductor devices, the varactor, low-capacitance DPY ESD device, NTC, RF inductor, frequency/phasing-critical C0G capacitors, precision gain resistors, QSD sampling capacitors, trimmers, pots and mechanically frozen connectors/switches. Use the qualified manufacturer, device and package. Electrical or mechanical substitutions require explicit review; a distributor's automatic substitute list is not approval.

**GENERIC** covers ordinary 1% thick-film resistors, fitted zero-ohm links, ordinary X5R/X7R capacitors and the ordinary audio electrolytic. Their manufacturer/MPN columns give a preferred example. Other manufacturers are acceptable when every listed requirement and physical envelope is satisfied. Notes identify alternative resistor/capacitor families; these are selection aids, not unchecked substitute order codes. Corresponding I/Q/phasing parts should still come from one type/lot.

C5/C7 use a small-quantity **example** Murata `GRM21BR71C475KE51L` in the purchasing view because a cut-tape listing was verified, while the engineering `GRM21BR71C475KA73L` lookup only showed reel ordering. Both nominal specifications are 4.7 µF, 10%, 16 V, X7R, 0805. No design part was substituted. Confirm case height, ESR and capacitance under DC bias before selecting this or any generic alternative. The TPS7A20 documentation distinguishes 1 µF nominal recommendation from a **0.47 µF effective stability minimum**; the procurement note uses a conservative ≥1 µF effective check. See unchanged [POWER.md](POWER.md) and the [TI datasheet](https://www.ti.com/lit/ds/symlink/tps7a20.pdf). The [DigiKey listing](https://www.digikey.com/en/products/detail/murata-electronics/GRM21BR71C475KE51L/6606927) supports the example's nominal specifications and cut-tape order code.

C1/C2/C3/C12/C20/C38/C46/C51/C53 retain the Murata preferred example. Its lookup showed backorder; a Samsung `CL21A106KOCLRNC` commodity alternative and cut-tape SKU are included separately, with the same nominal 10 µF/10%/16 V/X5R/0805 requirements. DC bias remains a selection check. A supplier listing is not a promise of live stock. [Samsung example listing](https://www.digikey.com/en/products/detail/samsung-electro-mechanics/CL21A106KOCLRNC/3888057).

## Packaging and ordering identity

`Source_MPN` preserves the engineering identity. `Device_MPN` preserves device/package identity, omitting packaging codes only where their meaning was established; otherwise the full qualified manufacturer code is retained. `Preferred_orderable_MPN` is the exact manufacturer code associated with the recommended listing. `Preferred_supplier_SKU`, `Supplier_packaging`, `MOQ` and `Order_multiple` describe how a distributor sells it. These fields must not be interchanged.

Manufacturer reel suffixes are not purchasing quantities. Cut tape is a distributor service for the same manufactured component. Request pieces of the listed cut-tape SKU, or individual tube/tray/bulk parts. No full reel, Digi-Reel or MouseReel is recommended. Do not blindly strip suffixes: they can encode tolerance, termination, package, gain grade, temperature coefficient or lead finish as well as packaging.

For U4, the source code is `SN74CBTLV3253D`. The purchasing line uses **`SN74CBTLV3253DR` cut tape**, the already permitted packaging variant of the same TI SOIC-16 D-package device. The tube D distributor listing flagged EOL; TI lists DR as active. This does not permit DBQ/DGV/PW or other package/device substitutions. [TI ordering data](https://www.ti.com/lit/ds/symlink/sn74cbtlv3253.pdf), [Mouser DR cut-tape listing](https://www.mouser.com/en/ProductDetail/Texas-Instruments/SN74CBTLV3253DR?qs=LfG3tU9ud8AMpfZ5E%2FpKrA%3D%3D).

For D4, use `TPD1E01B04DPYR` with **DigiKey `296-48721-1-ND` cut tape**, keeping the custom DPY footprint. The manufacturer's reel size is irrelevant to a two-piece prototype order. [DigiKey DPY listing](https://www.digikey.com/en/products/detail/texas-instruments/TPD1E01B04DPYR/6590827).

## Spare policy

- Small ceramic capacitors and resistors: add at least approximately **10%**, rounding up to the first convenient quantity in **10, 20, 25, 50, 100**, then hundreds if needed. For tiny requirements the ten-piece pack dominates; buy quantities are larger percentages but remain small inexpensive orders. Examples: 9 × 10 µF → 10 pieces for one PCB, 45 → 50 for five; 17 × 100 nF → 20, 85 → 100. This avoids buying 200 merely because 20% rounding would marginally exceed 100.
- ICs, semiconductor devices, RF inductor and NTC: **one spare per part line per run**, not one spare per PCB. U7/U8 require 2/10 parts and recommend 3/11. C44 and bulky C47 also use one spare per run rather than a ten-piece minimum.
- Mechanically constrained controls, trimmers, connectors and switches: fitted quantities only, to avoid expensive excess stock. CT1/CT2 therefore recommend 2/10; RV1 and RV3 each recommend 1/5.
- Published supplier minimums and order multiples override these planning quantities. Verified LCSC examples: red LED minimum/multiple 50, green LED 30, FUXINSEMI FS8205A 20, PUOLOP DW01A 20, UMW TP4056 5. These are piece orders, **not their 3,000/4,000-piece factory reels**. Older cached pages show different minima for some parts; confirm the cart. [FS8205A](https://www.lcsc.com/product-detail/MOSFET_FUXINSEMI-FS8205A_C908265.html), [DW01A](https://www.lcsc.com/product-detail/Battery-Protection-ICs_PUOLOP-DW01A_C351410.html), [TP4056](https://www.lcsc.com/product-detail/Battery-Management_UMW-Youtai-Semiconductor-Co-Ltd-TP4056_C725790.html?s_z=h_TP4056).
- DNP and PCB features: zero purchases. Unknown MOQ is blank; recommended quantities remain planning quantities pending a small-quantity quote. There is no fallback to buying a reel.

## Supplier and pricing limits

Research date: **2026-10-09**. Preferred listings use Mouser (38 fitted lines), DigiKey (29) and LCSC (5), plus one unresolved line. Alternatives are recorded where practical; the design is supplier independent. Reichelt or existing stock can supply generic parts meeting the specifications. Exact parts retain manufacturer/footprint restrictions regardless of supplier.

Product URLs and SKUs are catalogue evidence. Search results and distributor pages can be cached, country-specific, contradictory or unavailable; they are not quotations or guarantees of stock. `MOQ_status=PUBLISHED` means a piece tier/minimum was visible. **35 lines** use `ASSUMED_CONFIRM_CART`: MOQ/multiple 1 is a disclosed planning assumption, not verified cart behaviour. Changing suppliers may change MOQ, packaging and required buy quantity.

Unit/extended prices, currency and price-check date are intentionally blank. Current prices at the recommended quantities could not be established reliably across suppliers/locales from the available catalogue data. No stale price, full-reel total, estimated tax/shipping or invented total is included. `Date_checked` records sourcing research, not price verification.

Remaining sourcing qualifications:

| References | Issue / action |
| --- | --- |
| **R37/R40** | Exact `RT0805BRD07442RL`, 442 Ω, 0.1%, thin film, 25 ppm/°C. Only a factory-reel primary-distributor listing was verified. Preferred supplier/SKU and MOQ are blank; request cut-tape quantities **10/20** for one/five PCBs. **Do not order the reel or substitute silently.** [DigiKey evidence](https://www.digikey.com/en/products/detail/yageo/RT0805BRD07442RL/1075901). |
| **C44** | Exact `C0805C182G5GACTU` cut-tape SKU `399-C0805C182G5GACTUCT-ND` was verified in DigiKey's cross-reference table; its standalone page was not retrievable. `Preferred_product_URL` searches for the exact ACTU SKU; `Supplier_evidence_URL` is supporting evidence on an **ALT** part page, not the part to buy. Confirm the ACTU SKU/cart; neither ALT termination nor K=10% tolerance is approved. [Cross-reference evidence](https://www.digikey.com/en/products/detail/kemet/C0805C182G5GALTU/2212085). |
| **RT1** | A distributor parametric table showed 3430 K, but Vishay specifies **3570 K for `*MT`** and 3430 K for `*LT`. Preserve exact `NTCS0805E3103JMT`, including M suffix. Do not generalize to an arbitrary 10 kΩ NTC. [Vishay table](https://www.vishay.com/docs/29044/ntcs0805e3t.pdf). |
| **RV1** | Per-piece listing/SKU identified; tray versus bulk handling and cart minimum still need confirmation. Shaft/body choice remains exact. |
| **Q2/Q4/Q5, U11 and 10 µF example** | Some catalogue snapshots showed backorder. Verify live availability; this task does not authorize different active devices. |

All mechanically frozen items retain their exact qualified manufacturer/MPN and footprint. Parts sold in tube/tray packaging can still be ordered individually when the distributor breaks the factory pack. A generic footprint or a visually similar connector is not sufficient compatibility evidence.

`Procurement_class` preserves `SMT_AUTO`, `PCB_MANUAL`, `OFFBOARD` and `OPTIONAL_DNP`; `PCB_FEATURE` identifies the non-purchased test-pad ledger. No referenced electrical part is removed because it is likely on hand. Additional cell assembly, mating housings/crimp contacts, headphones, wire, knobs, printed frame, foil and fasteners remain in the existing [mechanical BOM](../hardware/BOM_MECHANICAL_M6.csv) and construction documentation. This electrical purchasing view is not a complete kit bill. J2 notes identify PHR-2/SPH-002T-P0.5S mating pieces; verify cell lead polarity and use the existing onboard protection architecture.

## Historical builder and current verification

For the public service-labelled Rev A run `python3 scripts/check-publication.py` from the root. This checks both published BOM copies, the per-reference and aggregated coverage, fabrication hashes and fitted placement lists. The commands below document the original procurement milestone.

Run from the repository root:

```sh
python3 scripts/build-procurement-bom.py --write
python3 scripts/build-procurement-bom.py
```

The first command writes only derived procurement CSV/reports; the second checks them without rewriting. Curated sourcing facts and explicit unresolved states live in [reva-sourcing.json](../hardware/procurement/reva-sourcing.json); no online lookup or price invention occurs during reproduction.

[validation.json](validation/bom-procurement/validation.json) records **PASS** for complete unique reference coverage, fitted/DNP intent, quantities, precision/RF requirements, mechanical identity, small-order policy and unchanged frozen inputs. The script independently reads the native schematic hierarchy and PCB, compares engineering values/MPNs/footprints/DNP to the frozen XML, and checks every file tracked at the starting commit against its Git blob. [frozen-inputs.json](validation/bom-procurement/frozen-inputs.json) records SHA-256 hashes, and [reference.sha256](validation/bom-procurement/reference.sha256) records the unchanged reference files explicitly.

Validation of the purchasing artifact is complete. **R37/R40 sourcing and the disclosed cart/stock/package confirmations remain open.** These are purchasing limitations, not design substitutions or claims that a complete live order can already be placed.

The controlled Rev-A [PJ-324M0 substitution](J7_PJ324M0_REVA.md) supersedes only the J7 purchasing line and engineering identity. It uses XKB PJ-324M0 / LCSC C2884986 in individual pieces (MOQ1/multiple1); quantities and all other lines remain unchanged. Current regeneration/validation is `scripts/release-j7-substitution.py` plus `scripts/verify-release-j7-substitution.py`. The original builder’s byte-for-byte freeze check applies to the historical pre-substitution release.
