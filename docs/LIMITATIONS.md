# Limitations & Scope Boundaries — PublicSpend

1. **Not an Official Audit Tool:** PublicSpend is an *independent analytical prototype* for portfolio, education, and preliminary exploratory analysis. It does not replace official BPK, APIP, or LKPP audit procedures.
2. **Synthetic Default Dataset:** The default dataset (`publicspend_synthetic_2026.csv`) is synthetically generated (`seed=2026`) to demonstrate realistic procurement structures without exposing real agencies or vendors.
3. **Indicators Are Not Proof of Fraud:** A flagged package (outlier, duplicate, split-purchase, or high vendor concentration) is strictly a **preliminary risk indicator**. Legitimate operational reasons exist (e.g., specialized sole-source medical equipment, multi-year contracts, or urgent emergency procurement). Every indicator requires documentary vouching and professional auditor judgment.
4. **Statistical Assumptions:** Category IQR + Z-score outlier detection requires a sufficiently populated peer category (`n >= 10` recommended); very small custom CSV files may yield fewer or noisier statistical flags.
5. **No Beneficial Ownership Graph Yet:** Vendor concentration currently aggregates by exact `vendor_name`. Related-party shell entities with different names sharing directors/addresses are outside v0.1 scope.
