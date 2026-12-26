# System Architecture — PublicSpend

```text
+-------------------------------------------------------------------+
|  Python Analytics Engine (PyPI: publicspend, Python 3.10+ stdlib) |
|  generator.py -> schema.py -> analyzer.py (6 deterministic rules) |
|                    |                         |                    |
|        data/*.csv  +---> data/*.json         +---> audit_memo.md  |
+-------------------------------------------------------------------+
                                   |
                                   v  (Build-time static data + local JS engine)
+-------------------------------------------------------------------+
|  Astro 7 + Apache ECharts Dashboard (publicspend.farkhanmaul.id)  |
|  - Pre-rendered KPIs & charts from verified summary JSON          |
|  - 100% Client-Side CSV Parser & Mirror Audit Engine (browser)    |
|  - Print-to-PDF / Markdown Preliminary Audit Memo Exporter        |
|  - Deployed to Cloudflare Pages (Strict CSP, HSTS, Rp 0/mo Edge)  |
+-------------------------------------------------------------------+
```

## Key Architectural Properties
1. **Separation of Concerns:** The analytical engine (`src/publicspend/`) is independently installable, testable via `pytest`, and runnable in CI/Docker without any web framework dependency.
2. **Privacy by Design:** Custom CSV files uploaded on the web dashboard are parsed and analyzed purely inside browser memory — zero rows are transmitted over the network.
3. **Optional Macro Enrichment (`bps.py`):** Supports optional server/CLI enrichment via the official Indonesian BPS Web API (`BPS_API_KEY` read from environment only; never committed to Git or bundled into frontend assets).
