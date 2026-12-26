# Data Dictionary — PublicSpend

All CSV inputs (both the bundled synthetic FY2026 dataset and custom user uploads) follow the schema below:

| Column | Type | Required | Description & Validation Rule |
| :--- | :--- | :---: | :--- |
| `package_id` | string | Yes | Unique procurement package identifier (e.g., `SIRUP-2026-0001`). |
| `fiscal_year` | integer | Yes | Fiscal year (e.g., `2026`). |
| `quarter` | string | Yes | Fiscal quarter (`Q1`, `Q2`, `Q3`, `Q4`). |
| `agency` | string | Yes | Spending government agency / SKPD name. |
| `category` | string | Yes | Standardized procurement category used as peer group for IQR/Z-score outlier testing. |
| `procurement_method` | string | Yes | Procurement method (`Tender`, `E-Purchasing`, `Pengadaan Langsung`, `Penunjukan Langsung`). |
| `package_name` | string | Yes | Short description of the procurement package. |
| `vendor_id` | string | Recommended | Normalized vendor identifier. |
| `vendor_name` | string | Yes | Awarded vendor legal name. |
| `budget_idr` | float | Yes | Approved budget ceiling (*Pagu*) in Indonesian Rupiah (IDR). |
| `realization_idr` | float | Yes | Disbursed / contracted realization (*Realisasi*) in IDR. |
| `contract_date` | ISO date | Yes | Contract signing or disbursement date (`YYYY-MM-DD`). |
| `province` | string | Recommended | Province/region associated with the spending unit. |

## Derived Audit Metrics
- **Absorption Rate (%):** `(realization_idr / budget_idr) * 100`
- **Agency HHI:** `Σ (vendor_share_pct ^ 2)` on a `0–10,000` scale (`>= 2,500` indicates high concentration).
- **Category Z-Score:** `(realization_idr - category_mean) / category_population_stdev`
- **Risk Score (`0–100`):** Deterministic weighted sum (`+35` per High severity flag, `+20` per Medium severity flag, `+10` if agency has High vendor concentration, capped at `100`).
