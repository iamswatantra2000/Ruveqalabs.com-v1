# Brief · Supplier quality (21 Dec 2026, D-014, asked for by Swatantra)

**Job:** a quality engineer sees which supplier's material is costing us most, can show how each number was made, and marks a supplier as the cause of an NCR only when the 8D says so.

**Done:** Swatantra approves the screens in light and dark. Then Naina and Ravi build them, and Kavya marks a supplier and reads its PPM without help.

**Plan and API:** `docs/plans/supplier-quality.md`. The backend is built: `GET /suppliers?days=`, `GET /suppliers/{code}`, `GET /suppliers/download.csv`, `GET /ncrs/{id}/suppliers`, `PUT /ncrs/{id}/supplier`.

**Screens**
1. **Suppliers:** one row per supplier, worst PPM first. A period switch (30 days, 90 days, 1 year, All) and Download. Nothing else competes with it.
2. **One supplier:** one sentence ("6 bad parts in 36,550 built with SUP-N02's material: 164 PPM"), how that number is made, and its NCRs.
3. **On the NCR: Cause, supplier.** A small card in the 8D's cause step: "Did a supplier cause this?". It lists the suppliers whose lots are in the NCR's parts. If the 8D confirmed a lot as the cause, that supplier is marked "the confirmed cause". One button picks it; after picking, the card shows who marked it, with Change.
4. **The other states:** no supplier in the plant data, loading, couldn't load, and a supplier with no material in the period.

**Rules**
- **The app never blames.** The words say "marked by", never "caused by our analysis". No supplier is red until a person marked an NCR.
- PPM always comes with its parts ("6 of 36,550"). A tiny volume must not look alarming.
- No violet: nothing here is AI.
- Supplier codes as the file gives them (SUP-N02). No contact details, no logos.
- One primary action per screen. Plant laptops and tablets, 48 px targets.
- Light first, white cards, one dotted wash, Signal semantic tokens only, dark by the switch.

**Real values (demo plant BRK-220, weeks 47–50)**
| Supplier | Lots | Parts built | NCRs | Parts reported | PPM |
|---|---|---|---|---|---|
| SUP-N02 (clinch nuts) | 12 | 36,550 | 1 open: NCR from CC-2026-135, DIM-03 | 6 | 164 |
| SUP-S01 (steel coil) | 7 | 36,550 | 0 | 0 | 0 |

The six returned parts of CC-2026-135 hold nut lot CL-3129 (SUP-N02) **and** coil lots ML-8831 and ML-8837 (SUP-S01). Both suppliers are in all six parts, so the suggestion alone can't tell them apart. The 8D's confirmed cause (lot CL-3129) is what separates them, and the card has to show that.
