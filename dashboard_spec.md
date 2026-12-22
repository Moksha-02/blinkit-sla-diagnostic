# Blinkit SLA Diagnostic — Tableau Dashboard Specification (Text Only)

## C1. Five Worksheets
| Worksheet | Question Answered | Chart Type | Columns Shelf | Rows Shelf | Marks (Colour) | Filters | Values Shown |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1. SLA KPI Big Number | Are we meeting the 90% SLA target? | KPI Text Card | None | None | Target status (Red < 90%, Green >= 90%) | City (global) | 84.26% overall (83.60% Mumbai, 84.92% Bengaluru) vs 90.00% target |
| 2. Compliance by Week | How did compliance trend across Weeks 1-4? | Line Chart | Week (1-4) | SLA Compliance % | City / Reference line (90%) | City (global) | 86.51%, 85.52%, 83.73%, 81.26% |
| 3. Compliance by Day-Part | Which time window drives late deliveries? | Horizontal Bar | SLA Compliance % | Day-Part | Evening highlight vs other | City (global) | Evening 70.26%; Morning-Night 92.19%-92.89% |
| 4. Cluster Compliance | Which dark-store clusters miss target most? | Bar Chart | Excess Late Orders / Compliance % | Cluster (Top-N) | Red (< 90%) / Green (>= 90%) | City (global), Top-N param | Whitefield 74.46% (+242.85 excess late); Mumbai ~83.43%-83.72% |
| 5. Category Compliance | Which product categories lag? | Bar Chart | SLA Compliance % | Category | Below-target highlight | City (global) | Fruits & Vegetables 80.07% (Mumbai 74.34%); others 83.07%-86.06% |

## C2. Interactivity
- **Global Filter:** `City` (Mumbai, Bengaluru, All) applied to all 5 worksheets.
- **Parameter:** `Top_N_Clusters` (integer, current value `5`, range `3` to `8`) sorting and limiting the Cluster worksheet by `excess_late_orders`.
- **Annotations (exact text & values):**
  1. **Mark annotation:** `"Whitefield: 74.46% compliance (+242.85 excess late orders)"` anchored to Whitefield (Bengaluru).
  2. **Point annotation:** `"Week 4 trough: 81.26% (-5.25 pp vs Week 1)"` anchored to Week 4 on the weekly trend line.
  3. **Area annotation:** `"Evening rush (19-21): 70.26% compliance (+1,033.95 excess late orders)"` shading hours 19-21.

## C3. Layout & Refresh (1200 x 768 Canvas)
1. **Top KPI Banner (y: 0-110):** Anchors executive status against 90% immediately.
2. **Weekly Trend Chart (y: 110-350, left):** Shows the Week 1 to Week 4 deterioration right below the headline KPI.
3. **Day-Part Bar Chart (y: 110-350, right):** Surfaces the primary 19-21 rush-hour driver alongside the trend.
4. **Cluster Top-N Chart (y: 350-768, left):** Pinpoints geographic outliers (Whitefield) for regional action.
5. **Category Bar Chart (y: 350-768, right):** Isolates item-level friction (Mumbai Fruits & Vegetables).
- **Recommended Refresh:** Daily batch at 06:00 IST (post-close reconciliation). Real-time streaming is unnecessary for a 4-week diagnostic and adds warehouse query, compute, and ingestion cost.
