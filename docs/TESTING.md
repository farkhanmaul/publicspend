# Testing & Verification Strategy — PublicSpend

## 1. Automated Python Unit & Analytical Recall Tests (`pytest`)
Run locally or in CI via:
```bash
pytest --cov=publicspend --cov-report=term-missing
```

Verified invariants:
- **Reproducibility:** Generating with `seed=2026` produces bit-for-bit identical 590-row datasets across runs.
- **Planted Anomaly Recall:** Asserts all 6 audit modules deterministically catch the planted scenarios:
  - `>= 6` duplicate/near-duplicate pairs
  - `>= 5` statistical category outliers (`IQR + Z >= 2.5`)
  - `>= 3` threshold split-purchase clusters (`< Rp 200 Jt`)
  - `>= 3` budget overruns (`realization > budget`)
  - `>= 4` incomplete mandatory records
  - `>= 1` high vendor-concentration agency (`HHI >= 2500` or `>= 40%` single vendor)
- **CLI End-to-End:** Tests `publicspend demo`, `publicspend generate`, and `publicspend analyze` against temporary directories.
- **Graceful Optional Integrations:** Verifies `bps.py` degrades cleanly when `BPS_API_KEY` is absent.

## 2. Frontend Build, Security & Performance Gate
- `astro check` (strict TypeScript, 0 errors/warnings)
- `astro build` (clean static output + sitemap)
- `scripts/verify.mjs` checks zero leaked secrets, strict CSP compliance, required pages, and asset budgets.
- `npm audit --audit-level=moderate` enforces zero known vulnerabilities.
