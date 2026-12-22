# Blinkit Quick-Commerce Delivery SLA Diagnostic (WE-DA-EN-II-2608)

## A1
Data cleaning and reconciliation (`clean.py`) on 4 weeks of synthetic Blinkit orders (2-29 November 2026, Mumbai and Bengaluru, 16 dark stores, 8 clusters).

```text
=== A1 RECONCILIATION REPORT ===
Raw rows        : 20,702
Duplicates removed: 240
Test rows removed : 30
Clean rows      : 20,432

=== ORDER STATUS ===
Delivered orders : 19,772
Cancelled orders : 660
Unmatched stores : 0

Reconciliation : PASSED
Output saved   : orders_clean.csv
```

## A2
SLA threshold check (`delivery_minutes <= 10.0` vs `< 10.0`):
- `<= 10.0`: `84.26%` (`16,659 / 19,772`)
- `< 10.0`: `83.38%` (`16,486 / 19,772`)
- Exact `10.0` boundary orders: `173` (included as on-time per SLA policy).

## A3
Baseline compliance (SQLite `qc.db` matches pandas):
- Overall: `84.26%` (`16,659 / 19,772`), missing the `90.00%` target by `-5.74` pp.
- Bengaluru: `84.92%` (`8,343 / 9,825`); Mumbai: `83.60%` (`8,316 / 9,947`).
- By week (`STRFTIME('%W', order_ts)` weeks 44-47 -> Weeks 1-4): `86.51%`, `85.52%`, `83.73%`, `81.26%`.

## A4
Scope and limits: Synthetic data (`seed = 2608`); no rider supply, traffic, weather, or picker staffing columns; all money is in INR (no `$` signs); every unobserved cause is labeled `Hypothesis`.

## B1
Day-part SLA compliance (`sql/b1_dayparts.sql`):
- `Evening (19-21)`: `70.26%` (`2,197` late / `7,387` orders)
- `Morning (07-10)`: `92.19%` (`274` late / `3,509` orders)
- `Midday (11-14)`: `92.62%` (`240` late / `3,253` orders)
- `Afternoon (15-18)`: `92.83%` (`268` late / `3,739` orders)
- `Night (22-23)`: `92.89%` (`134` late / `1,884` orders)

## B2
Cluster rankings within each city (`sql/b2_clusters.sql`):
- Bengaluru: `Whitefield` (`74.46%`, rank 1), `Koramangala` (`88.31%`, rank 2), `Indiranagar` (`88.50%`, rank 3), `HSR Layout` (`88.53%`, rank 4).
- Mumbai: `Lower Parel` (`83.43%`, rank 1), `Andheri West` (`83.62%`, rank 2), `Powai` (`83.66%`, rank 3), `Bandra` (`83.72%`, rank 4).

## B3
Category compliance and splits:
- Weakest overall: `Fruits & Vegetables` (`80.07%`, `772` late / `3,874`) and `Ice Cream & Frozen` (`83.07%`, `404` late / `2,387`).
- City split: `Fruits & Vegetables` is `74.34%` in Mumbai vs `85.99%` in Bengaluru; `Ice Cream & Frozen` is `81.89%` in Bengaluru vs `84.23%` in Mumbai.
- Evening vs Other: `Fruits & Vegetables` is `61.35%` in Evening vs `88.77%` other hours; `Ice Cream & Frozen` is `72.34%` in Evening vs `93.67%` other hours.

## B4
Excess late orders (`late - orders * 0.157445`):
- Day-part: `Evening (19-21)` `+1,033.95`.
- Cluster: `Whitefield` `+242.85`, `Lower Parel` `+21.03`, `Andheri West` `+15.74`.
- City x Category: `Mumbai - Fruits & Vegetables` `+195.15`, `Bengaluru - Ice Cream & Frozen` `+27.84`.

## B5
95% confidence intervals on mean `delivery_minutes`:
- Evening vs other day-parts: gap `2.077` min, 95% CI `[2.001, 2.153]` (excludes zero).
- Whitefield vs other clusters: gap `1.342` min, 95% CI `[1.233, 1.450]` (excludes zero).
- Mumbai Fruits & Vegetables vs other Mumbai categories: gap `1.326` min, 95% CI `[1.201, 1.451]` (excludes zero).
- Ice Cream & Frozen vs Grocery & Staples (all hours): gap `0.230` min, 95% CI `[0.098, 0.361]` (excludes zero).
- Ice Cream & Frozen vs Grocery & Staples (outside Evening): gap `-0.110` min, 95% CI `[-0.245, 0.024]` (includes zero — Simpson's paradox driven by Evening mix).

## C1
See `dashboard_spec.md` (5 worksheets defined).

## C2
See `dashboard_spec.md` (global `City` filter, `Top_N_Clusters` parameter `3`-`8` default `5`, 3 exact annotations).

## C3
See `dashboard_spec.md` (`1200 x 768` layout order and daily 06:00 IST batch refresh rationale).

## D1
Task: Audit the Blinkit SLA diagnostic analysis and draft concise executive and operational deliverables.
Context: Four weeks of synthetic Blinkit orders (2-29 November 2026) in Mumbai and Bengaluru across 16 dark stores and 8 clusters; SLA target is `delivery_minutes <= 10` (90%).
Constraints: Use only verified numbers from `orders_clean.csv` and `qc.db`; report all monetary figures in INR (never `$`); label every unobserved causal claim `Hypothesis`; keep `README.md` sections in `A1`-`E5` order with no extra links or media files.
Format: Short structured markdown tables and bulleted outputs matching each prompt section cap.

## D2
Audited errors and fixes:
1. Using `< 10` instead of `<= 10` drops `173` boundary orders (`83.38%` vs `84.26%`).
2. Treating `STRFTIME('%H', order_ts)` as text instead of `CAST(... AS INTEGER)` breaks numeric hour comparisons.
3. Uncleaned `orders_raw.csv` keeps `240` duplicates and `30` `test_01` rows (`20,702` vs `20,432`).
4. Reporting Mumbai delivered orders as `9,947` vs `19,772` total delivered is verified (`9,947` is exact).
5. Reporting overall mean `delivery_minutes` as `7.68` min is verified.
6. Claiming cleaned minimum `delivery_minutes` is `1.0` min is false; test rows had `1.0`, while cleaned minimum is `2.6` min.
7. Reporting `Ice Cream & Frozen` as slower than `Grocery & Staples` outside Evening reverses (`gap = -0.110` min, 95% CI `[-0.245, 0.024]`).
8. Reporting currency in USD (`$`) violates the INR-only rule.

## D3
Reproducible pipeline (`pipeline.py`):

```text
=== D3 RECONCILIATION ===
Raw rows        : 20,702
Duplicates removed: 240
Test rows removed : 30
Clean rows      : 20,432
Cancelled orders : 660
Delivered orders : 19,772
Reconciliation : PASSED

=== D3 DELIVERY SUMMARY ===
Overall compliance: 84.26%

=== CITY-WISE COMPLIANCE ===
Bengaluru: 84.92% (9,825 delivered)
Mumbai: 83.60% (9,947 delivered)

=== WORST PERFORMING CLUSTER ===
City      : Bengaluru
Cluster   : Whitefield
Compliance: 74.46%
Orders    : 2,478
```

## E1
### Headline
Blinkit delivery SLA compliance stands at `84.26%` (`19,772` delivered orders), `5.74` pp below the `90.00%` target, and fell from `86.51%` (Week 1) to `81.26%` (Week 4).

### Key Findings
- Evening rush (`19-21`) accounts for `70.26%` compliance and `+1,033.95` excess late orders.
- `Whitefield` (Bengaluru) is at `74.46%` (`+242.85` excess late orders).
- Mumbai `Fruits & Vegetables` is at `74.34%` (`+195.15` excess late orders; `61.35%` in Evening).

### Actions
- Rebalance Evening picker/rider shifts in `19-21` — Owner: City Ops Lead — Due: 2026-12-29 (Hypothesis: peak-hour staffing deficit).
- Audit `Whitefield` dispatch radius and zone batching — Owner: Bengaluru Cluster Manager — Due: 2026-12-31 (Hypothesis: longer travel distances).
- Review Mumbai `Fruits & Vegetables` prep/staging flow — Owner: Mumbai Inventory Lead — Due: 2027-01-05 (Hypothesis: cold-chain/pick bottleneck).

### Risks & Unknowns
- Rider telemetry, weather, and order-value INR sensitivity are unmeasured (cause unknown).

### Evidence
| Metric | Value | Source |
| :--- | :--- | :--- |
| Overall compliance | 84.26% | `orders_clean.csv` |
| Evening compliance | 70.26% | `sql/b1_dayparts.sql` |
| Whitefield compliance | 74.46% | `sql/b2_clusters.sql` |
| Mumbai F&V compliance | 74.34% | `analysis.py` |

## E2
Hi team — over the past four weeks (`19,772` delivered orders), our on-time rate (at or under 10 minutes) was `84.26%`, short of our `90%` goal, and slipped from `86.51%` in Week 1 to `81.26%` in Week 4. Most of the misses happen during the `19:00-21:00` evening rush (`70.26%` on-time). In Bengaluru, `Whitefield` is our biggest gap (`74.46%`), and in Mumbai, `Fruits & Vegetables` lags (`74.34%`, dropping to `61.35%` in the evening). Outside the evening rush, `Ice Cream & Frozen` is actually on par with `Grocery & Staples` (`95% CI [-0.245, 0.024]`). Next week we'll focus on evening coverage and those two trouble spots.

## E3
Weekly Evening share rose from `35.09%` (Week 1) to `40.60%` (Week 4) while Evening compliance fell from `75.81%` to `64.91%`; non-Evening compliance stayed steady at `92.29%`-`93.04%`. Rising Evening share plus worsening Evening compliance both drive the overall drop.

## E4
See `docs/AI_LOG.md`.

## E5
SQL files in `sql/` all open with a question comment (`a3_overall.sql`, `a3_by_city.sql`, `a3_by_week.sql`, `b1_dayparts.sql`, `b2_clusters.sql`, `e3_x3_trend.sql`).
