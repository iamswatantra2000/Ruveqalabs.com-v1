# Brief · Defect Pareto (22 Dec 2026, D-023, asked for by Swatantra)

**Job:** a quality engineer sees which few defects make most of the rejected parts, and which one is getting worse this week, then opens the parts behind it.

**Done:** Swatantra approves the screens in light and dark. Then Naina and Ravi build them, and Kavya finds the rising defect and its first rejected part without help.

**Plan:** `docs/plans/defect-pareto.md`. Rules built (`analytics/pareto.py`); API to come: `GET /pareto?weeks&line&station&part_no`, `GET /pareto/{defect_code}`, `GET /pareto/download.csv`.

**Screens**
1. **Defect Pareto:** one row per defect, worst first, with a bar, the share, the running share and a "Rising" chip. A sentence on top ("3 defects make 90% of rejected parts") and one line naming what is rising.
2. **One defect:** the count and the sentence first; then the weekly rate; then where it came from (stations, part numbers); then the rejected parts, each opening Traceability Q&A.
3. **First week of data:** the Pareto without any "rising" mark, saying why.
4. **The other states:** no inspection results, loading, couldn't load.

**Rules**
- Calm and breathable: one list, a few cards, no action buttons (it only reads).
- Signal semantic tokens only; one `QI/Dotted wash`; light first, dark by the Semantic collection's mode.
- No split by shift, operator or inspector anywhere (Elena).
- Same file, top bar, period switch and states as Process capability.
