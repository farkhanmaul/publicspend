# Architectural Decision Records (ADRs) — PublicSpend

## ADR-001: Zero-Dependency Python Core vs. Heavy Pandas/Spark Stack
- **Decision:** Implement the core analytics engine (`src/publicspend/`) using Python 3.10+ standard library only (`csv`, `statistics`, `math`, `dataclasses`, `json`).
- **Rationale:** Datasets up to ~100,000 procurement rows process in under 1 second in pure Python stdlib while delivering `0` transitive CVEs, instant `pip install publicspend`, and trivial reproducibility across CI, Docker, and local laptops.
- **Trade-off:** For multi-million-row national multi-year archives, DuckDB or PostgreSQL partitioning would be added as an optional adapter layer.

## ADR-002: Static Cloudflare Pages + Client-Side CSV Upload vs. Always-On PostgreSQL/FastAPI Server
- **Decision:** Deploy the interactive dashboard as a static Astro 7 + Apache ECharts site on Cloudflare Pages (`publicspend.farkhanmaul.id`) with a mirrored client-side CSV audit engine.
- **Rationale:**
  1. **Auditor Data Privacy:** Sensitive draft APBD/procurement CSV files never leave the user's browser.
  2. **Operational Efficiency:** `Rp 0/month` global edge hosting, zero database maintenance burden, and sub-second TTFB without consuming scarce RAM on a shared 2 GB VPS.
- **Trade-off:** No multi-user collaborative state persistence in v0.1 (planned for a future optional Neon/Turso workspace layer if needed).

## ADR-003: Deterministic Statistical Rules Instead of LLM-Generated Audit Findings
- **Decision:** All anomaly detection, risk scoring, and Preliminary Audit Memo generation are 100% deterministic and formula-driven.
- **Rationale:** In financial and public-sector auditing, every red flag must be reproducible and defensible under review. LLMs must never fabricate numbers or audit conclusions; any optional AI layer should only assist with summarizing already-verified deterministic outputs.

## ADR-004: Synthetic SIRUP-Modeled Dataset with Explicit Disclaimer
- **Decision:** Ship a seeded (`seed=2026`) synthetic 590-row dataset modeled on Indonesian SIRUP/APBD procurement fields rather than redistributing third-party open datasets with unclear licensing.
- **Rationale:** Avoids licensing/privacy ambiguity while guaranteeing deterministic unit tests that verify known planted audit scenarios (exact duplicates, near-duplicates, threshold split-purchases, outliers, budget overruns, and incomplete rows).
