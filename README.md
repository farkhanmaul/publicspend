# PublicSpend — Public Budget & Procurement Audit Intelligence

[![CI Quality Gate](https://github.com/farkhanmaul/publicspend/actions/workflows/ci.yml/badge.svg)](https://github.com/farkhanmaul/publicspend/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/publicspend.svg)](https://pypi.org/project/publicspend/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live_Dashboard-publicspend.farkhanmaul.id-0f172a)](https://publicspend.farkhanmaul.id)

> **Independent Analytical Prototype:** Built with a deterministic synthetic procurement dataset modeled on Indonesian SIRUP/APBD schemas. This project is **not** an official BPK or government audit instrument.

**Live Dashboard:** https://publicspend.farkhanmaul.id  
**Python Package (PyPI):** `pip install publicspend`  
**Open Datasets:** [Hugging Face](https://huggingface.co/datasets/farkhanmaul/publicspend-synthetic-procurement) · [Kaggle](https://www.kaggle.com/datasets/farkhanmaul/publicspend-synthetic-procurement)

---

## Why PublicSpend Exists

Public-sector financial oversight (including performance and compliance audits under **SPKN — Peraturan BPK No. 1 Tahun 2026**) starts with **Preliminary Analytical Procedures (PAP)**: turning raw budget & procurement tables into prioritized, evidence-backed risk areas before substantive testing.

PublicSpend pairs:
1. **A zero-dependency, deterministic Python analytics engine (`publicspend`)** implementing 6 traceable audit procedures.
2. **An ultra-fast Astro 7 + Apache ECharts web dashboard** deployed on Cloudflare Pages (`Rp 0/month` edge hosting) with **100% client-side CSV upload** so auditors can analyze local datasets without data ever leaving their browser.

---

## 6 Deterministic Audit Modules

| # | Module | Formula / Rule | Audit Relevance |
| :-: | :--- | :--- | :--- |
| 1 | **Budget Variance & Absorption** | Realization / Ceiling %, Q1–Q4 distribution | Year-end Q4 absorption spikes & under-spending |
| 2 | **Duplicate & Near-Duplicate Detection** | Exact match OR same agency+vendor, ≤ 1% variance, ≤ 7 days | Double-billing & payment control gaps |
| 3 | **Category Statistical Outliers** | `value > Q3 + 1.5·IQR` **AND** `Z-score >= 2.5` within category | Price reasonableness & economy testing |
| 4 | **Vendor Concentration (HHI)** | `HHI = Σ(share_i²)`; flags `HHI >= 2500` or single vendor `>= 40%` | Competition & conflict-of-interest risk |
| 5 | **Split-Purchase Threshold Indicator** | `>= 3` `Pengadaan Langsung` packages (`Rp 160M–199.99M`) same agency/vendor/quarter | Threshold circumvention (< Rp 200M LKPP limit) |
| 6 | **Budget Overruns & Data Quality** | Realization > Ceiling + mandatory field completeness % | Budget compliance & master-data IT general controls |

---

## Quickstart (CLI & Python)

```bash
pip install publicspend

# Generate synthetic FY2026 dataset + full JSON report + Preliminary Audit Memo
publicspend demo --dir ./out

# Analyze your own procurement CSV
publicspend analyze path/to/procurement.csv --out report.json --memo audit_memo.md
```

---

## Engineering & Governance Documentation

Every design trade-off, assumption, and limitation is explicitly documented:

- [`docs/PRD.md`](docs/PRD.md) — Business problem, personas, and success metrics
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — System design, data pipeline, and edge topology
- [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) — Field definitions, types, and validation rules
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — Architectural Decision Records (ADRs) & trade-offs
- [`docs/TESTING.md`](docs/TESTING.md) — Automated `pytest` coverage & anomaly recall verification
- [`docs/AI_DISCLOSURE.md`](docs/AI_DISCLOSURE.md) — Transparent disclosure of AI-assisted engineering & human verification
- [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md) — Scope boundaries, false-positive caveats, and human audit judgment

---

Built by **[M. Farkhan Maulana](https://farkhanmaul.id)** · [Work With Me](https://farkhanmaul.id/work/)
