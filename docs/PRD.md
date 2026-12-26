# Product Requirements Document (PRD) — PublicSpend

## 1. Problem Statement
Public budget and procurement datasets (such as SIRUP/LKPP procurement plans and regional APBD realization tables) often contain hundreds to tens of thousands of rows across agencies, vendors, and fiscal quarters. Before an auditor, analyst, or governance officer can request supporting documents (KAK, HPS, contracts, BAST, SP2D), they need a structured, repeatable way to perform **Preliminary Analytical Procedures (PAP)** to answer:
- Where is spending concentrated by quarter (year-end Q4 surge) and by vendor?
- Which transactions exhibit duplicate or near-duplicate billing signals?
- Which procurement packages deviate significantly from peer category distributions?
- Are there clusters of `Pengadaan Langsung` packages sitting repeatedly just below the Rp 200M direct procurement threshold?
- How complete and trustworthy is the underlying dataset?

## 2. Target Users
1. **Public-Sector Auditors & Analysts:** Need repeatable, formula-transparent risk indicators aligned with financial, performance, and compliance audit planning (SPKN — Peraturan BPK No. 1 Tahun 2026).
2. **Procurement & Internal Control Teams (APIP / Internal Audit):** Need rapid self-assessment of local CSV exports without uploading sensitive data to third-party servers.
3. **Engineering & Data Hiring Managers:** Evaluating end-to-end problem framing, deterministic analytical rigor, clean architecture, and product ownership.

## 3. Core Functional Requirements
- **FR-1:** Deterministic Python CLI (`publicspend`) supporting dataset generation, CSV ingestion, JSON summary export, and Markdown audit memo output.
- **FR-2:** Six transparent, rule-based analytical modules (no opaque black-box scoring).
- **FR-3:** Interactive web dashboard (`publicspend.farkhanmaul.id`) with executive KPIs, Apache ECharts visual analytics, filterable "Packages Requiring Review" drilldown, and exportable audit memo.
- **FR-4:** **100% Client-Side CSV Upload** enabling private, zero-server-upload analysis of custom procurement datasets.

## 4. Non-Functional Requirements
- **Zero-dependency Python core** (`>=3.10` stdlib only) for fast, CVE-free installation via PyPI.
- **Edge-first static web hosting** (Cloudflare Pages, Rp 0/month, strict CSP, dark/light theme, mobile-responsive).
- **Deterministic reproducibility:** Same input CSV always produces identical flags, risk scores, and working papers.
