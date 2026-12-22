# AI Use Log (Part E4)

AI assistants were used solely for scaffolding Python/SQL structure, verifying edge cases, and drafting prose; every output was executed and checked locally against `make_data.py` checkpoints (`20,702` raw, `20,432` clean, `19,772` delivered; INR only).

| Tool | Task | Prompt Summary | What It Got Wrong | What You Changed |
| :--- | :--- | :--- | :--- | :--- |
| AI Assistant | Data & SQL/pandas setup | Fix `make_data.py` wrapping; write `clean.py`, `pipeline.py`, `analysis.py` | Initial `np.select` call lacked string `default` dtype | Added `default="Other"` and verified exact counts |
| AI Assistant | Audit & memos | Draft D1/D2/E1/E2 structure | Needs strict word caps & INR phrasing | Verified all 8 D2 errors with code and enforced caps |

## Validation Note
- **Sources:** `make_data.py`, `dark_stores.csv`, `orders_raw.csv`, `orders_clean.csv`, `qc.db`.
- **AI Usage:** Code scaffolding, formatting checks, and initial draft text.
- **Manual Checks:** Exact row-count reconciliation, SQLite vs pandas agreement, 95% CI math, zero `$` signs.
- **Changes Made:** Fixed script formatting, enforced `CAST(... AS INTEGER)` on `STRFTIME('%H')`, added `Hypothesis` tags.
- **Analysis Limits:** Synthetic data; no rider, weather, or staffing columns; causal claims are hypotheses.
