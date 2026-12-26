# Preliminary Analytical Procedures (PAP) — PublicSpend Audit Memo

> **Disclaimer:** Independent Analytical Prototype using synthetic SIRUP/APBD-structured dataset. Not an official BPK or government audit report.

## 1. Executive Summary
- **Total Budget Ceiling (Pagu):** Rp 204.06 M
- **Total Realization (Realisasi):** Rp 186.51 M (91.4% absorption)
- **Scope:** 590 procurement packages across 12 agencies and 80 active vendors
- **Packages Flagged for Further Review:** **30** packages
- **Data Completeness Score:** 99.89%
- **Q4 Year-End Spending Share:** 41.5%

## 2. Automated Risk Indicators Summary
| Analytical Procedure | Findings | Audit Relevance (SPKN Alignment) |
| :--- | :---: | :--- |
| Duplicate & Near-Duplicate Detection | 14 pairs | Payment control & double-billing risk |
| Statistical Value Outliers (IQR + Z >= 2.5) | 6 packages | Price reasonableness & economy testing |
| Split-Purchase Clusters (< Rp 200 Jt) | 3 clusters | Procurement threshold circumvention risk |
| High Vendor Concentration (HHI >= 2500 / >= 40%) | 1 agencies | Competition & conflict-of-interest review |
| Budget Overruns (Realization > Ceiling) | 3 packages | Budgetary compliance & addendum authorization |
| Incomplete Mandatory Records | 4 rows | General IT & master-data input controls |

## 3. Agencies with High Vendor Concentration
- **Dinas Komunikasi, Informatika & Statistik**: HHI `3583.6`, top vendor **PT Nusantara Digital Solusi** (56.2% of Rp 13.99 M)

## 4. Top Priority Packages for Substantive Testing (Top 10)
- **`SIRUP-2026-0570`** (Dinas Pekerjaan Umum & Penataan Ruang · CV Pilar Sejahtera · Rp 197.4 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0569 (5d apart, amount within 0.91%); 4 Pengadaan Langsung packages in Q4 (Office Operations & Consumables) to CV Pilar Sejahtera each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0574`** (Dinas Pendidikan & Kebudayaan · CV Cipta Teknika · Rp 197.4 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0573 (5d apart, amount within 0.91%); 4 Pengadaan Langsung packages in Q3 (IT & Digital Infrastructure) to CV Cipta Teknika each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0569`** (Dinas Pekerjaan Umum & Penataan Ruang · CV Pilar Sejahtera · Rp 195.6 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0568 (5d apart, amount within 0.92%); 4 Pengadaan Langsung packages in Q4 (Office Operations & Consumables) to CV Pilar Sejahtera each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0573`** (Dinas Pendidikan & Kebudayaan · CV Cipta Teknika · Rp 195.6 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0572 (5d apart, amount within 0.92%); 4 Pengadaan Langsung packages in Q3 (IT & Digital Infrastructure) to CV Cipta Teknika each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0577`** (Sekretariat Daerah — Bagian Umum · PT Gema Makmur · Rp 195.6 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0576 (5d apart, amount within 0.92%); 3 Pengadaan Langsung packages in Q4 (Office Operations & Consumables) to PT Gema Makmur each just below Rp 200 Jt (combined Rp 581.4 Jt)
- **`SIRUP-2026-0568`** (Dinas Pekerjaan Umum & Penataan Ruang · CV Pilar Sejahtera · Rp 193.8 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0567 (5d apart, amount within 0.93%); 4 Pengadaan Langsung packages in Q4 (Office Operations & Consumables) to CV Pilar Sejahtera each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0572`** (Dinas Pendidikan & Kebudayaan · CV Cipta Teknika · Rp 193.8 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0571 (5d apart, amount within 0.93%); 4 Pengadaan Langsung packages in Q3 (IT & Digital Infrastructure) to CV Cipta Teknika each just below Rp 200 Jt (combined Rp 778.8 Jt)
- **`SIRUP-2026-0576`** (Sekretariat Daerah — Bagian Umum · PT Gema Makmur · Rp 193.8 Jt) — **[Duplicate, Split-Purchase]** (Risk Score 55): Near-duplicate of SIRUP-2026-0575 (5d apart, amount within 0.93%); 3 Pengadaan Langsung packages in Q4 (Office Operations & Consumables) to PT Gema Makmur each just below Rp 200 Jt (combined Rp 581.4 Jt)
- **`SIRUP-2026-0578`** (Dinas Komunikasi, Informatika & Statistik · CV Mitra Makmur · Rp 2.59 M) — **[Outlier]** (Risk Score 45): Value Rp 2.59 M exceeds IT & Digital Infrastructure IQR upper fence (Rp 500.1 Jt) with Z-score 10.57
- **`SIRUP-2026-0581`** (Dinas Pekerjaan Umum & Penataan Ruang · PT Gema Perkasa · Rp 6.62 M) — **[Outlier]** (Risk Score 35): Value Rp 6.62 M exceeds Road & Civil Construction IQR upper fence (Rp 1.86 M) with Z-score 8.84

## 5. Limitations & Professional Judgment
- Statistical flags are **risk indicators**, not conclusive audit findings of fraud or non-compliance.
- Every flagged package requires documentary vouching (KAK, HPS, kontrak, BAST, SP2D) by a qualified auditor.
