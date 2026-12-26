"""Deterministic financial & procurement audit analytics engine."""

from __future__ import annotations

import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from .schema import REQUIRED_COLUMNS, ProcurementRecord, record_from_row

# Indonesian direct procurement threshold reference (Rp 200M for goods/services/construction)
DIRECT_PROCUREMENT_THRESHOLD_IDR = 200_000_000.0
SPLIT_PURCHASE_LOWER_IDR = 160_000_000.0
SPLIT_MIN_CLUSTER_SIZE = 3
HHI_HIGH_CONCENTRATION = 2500.0
HHI_MODERATE_CONCENTRATION = 1500.0


def load_csv(csv_path: str | Path) -> list[ProcurementRecord]:
    path = Path(csv_path)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [record_from_row(row) for row in reader]


def _percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def _format_idr(amount: float) -> str:
    if amount >= 1_000_000_000:
        return f"Rp {amount / 1_000_000_000:.2f} M"
    if amount >= 1_000_000:
        return f"Rp {amount / 1_000_000:.1f} Jt"
    return f"Rp {amount:,.0f}"


def analyze_records(records: list[ProcurementRecord]) -> dict[str, Any]:
    """Run all 6 deterministic audit modules and return a JSON-serializable intelligence report."""
    total_budget = sum(r.budget_idr for r in records)
    total_realization = sum(r.realization_idr for r in records)
    absorption_pct = round((total_realization / total_budget * 100.0), 2) if total_budget > 0 else 0.0
    unique_vendors = {r.vendor_name for r in records if r.vendor_name}
    unique_agencies = {r.agency for r in records if r.agency}

    # --- 1. Budget Variance & Agency / Quarter / Method Breakdown ---
    agency_stats: dict[str, dict[str, Any]] = {}
    quarter_stats: dict[str, dict[str, float | int]] = {}
    method_stats: dict[str, dict[str, float | int]] = {}
    category_values: dict[str, list[float]] = defaultdict(list)

    for r in records:
        ag = r.agency or "Unknown Agency"
        if ag not in agency_stats:
            agency_stats[ag] = {
                "agency": ag,
                "province": r.province,
                "budget_idr": 0.0,
                "realization_idr": 0.0,
                "package_count": 0,
                "vendor_spend": defaultdict(float),
            }
        agency_stats[ag]["budget_idr"] += r.budget_idr
        agency_stats[ag]["realization_idr"] += r.realization_idr
        agency_stats[ag]["package_count"] += 1
        if r.vendor_name:
            agency_stats[ag]["vendor_spend"][r.vendor_name] += r.realization_idr

        q = r.quarter or "Unknown"
        if q not in quarter_stats:
            quarter_stats[q] = {"budget_idr": 0.0, "realization_idr": 0.0, "packages": 0}
        quarter_stats[q]["budget_idr"] += r.budget_idr
        quarter_stats[q]["realization_idr"] += r.realization_idr
        quarter_stats[q]["packages"] += 1

        m = r.procurement_method or "Unknown"
        if m not in method_stats:
            method_stats[m] = {"budget_idr": 0.0, "realization_idr": 0.0, "packages": 0}
        method_stats[m]["budget_idr"] += r.budget_idr
        method_stats[m]["realization_idr"] += r.realization_idr
        method_stats[m]["packages"] += 1

        if r.realization_idr > 0:
            category_values[r.category or "Uncategorized"].append(r.realization_idr)

    # --- 2. Vendor Concentration (HHI) per Agency ---
    agency_summary: list[dict[str, Any]] = []
    high_conc_agencies: set[str] = set()
    for ag, st in agency_stats.items():
        tot = st["realization_idr"]
        vspend: dict[str, float] = st["vendor_spend"]
        shares = sorted(
            ((v, (amt / tot * 100.0) if tot > 0 else 0.0, amt) for v, amt in vspend.items()),
            key=lambda x: x[1],
            reverse=True,
        )
        hhi = round(sum(s[1] ** 2 for s in shares), 1)
        top_vendor = shares[0][0] if shares else "—"
        top_share = round(shares[0][1], 1) if shares else 0.0
        if hhi >= HHI_HIGH_CONCENTRATION or top_share >= 40.0:
            high_conc_agencies.add(ag)
        agency_summary.append(
            {
                "agency": ag,
                "province": st["province"],
                "budget_idr": round(st["budget_idr"], 2),
                "realization_idr": round(tot, 2),
                "absorption_pct": round((tot / st["budget_idr"] * 100.0), 2) if st["budget_idr"] > 0 else 0.0,
                "package_count": st["package_count"],
                "vendor_count": len(vspend),
                "hhi": hhi,
                "top_vendor": top_vendor,
                "top_vendor_share_pct": top_share,
                "concentration_level": (
                    "High" if hhi >= HHI_HIGH_CONCENTRATION or top_share >= 40.0
                    else "Moderate" if hhi >= HHI_MODERATE_CONCENTRATION
                    else "Low"
                ),
            }
        )
    agency_summary.sort(key=lambda x: x["realization_idr"], reverse=True)

    # Global top vendors
    global_vendor_spend: dict[str, dict[str, Any]] = {}
    for r in records:
        if not r.vendor_name:
            continue
        if r.vendor_name not in global_vendor_spend:
            global_vendor_spend[r.vendor_name] = {
                "vendor_name": r.vendor_name,
                "realization_idr": 0.0,
                "packages": 0,
                "agencies": set(),
            }
        global_vendor_spend[r.vendor_name]["realization_idr"] += r.realization_idr
        global_vendor_spend[r.vendor_name]["packages"] += 1
        global_vendor_spend[r.vendor_name]["agencies"].add(r.agency)

    top_vendors = sorted(
        (
            {
                "vendor_name": v["vendor_name"],
                "realization_idr": round(v["realization_idr"], 2),
                "share_pct": round((v["realization_idr"] / total_realization * 100.0), 2) if total_realization > 0 else 0.0,
                "packages": v["packages"],
                "agency_count": len(v["agencies"]),
            }
            for v in global_vendor_spend.values()
        ),
        key=lambda x: x["realization_idr"],
        reverse=True,
    )[:15]

    # --- 3. Duplicate & Near-Duplicate Detection ---
    flags_by_pkg: dict[str, list[dict[str, str]]] = defaultdict(list)
    by_agency_vendor: dict[tuple[str, str], list[ProcurementRecord]] = defaultdict(list)
    for r in records:
        if r.agency and r.vendor_name and r.realization_idr > 0:
            by_agency_vendor[(r.agency, r.vendor_name)].append(r)

    duplicate_pairs = 0
    for _, group in by_agency_vendor.items():
        if len(group) < 2:
            continue
        group_sorted = sorted(group, key=lambda x: (x.contract_date, x.package_id))
        for i in range(len(group_sorted)):
            for j in range(i + 1, len(group_sorted)):
                a, b = group_sorted[i], group_sorted[j]
                if a.realization_idr <= 0 or b.realization_idr <= 0:
                    continue
                diff_pct = abs(a.realization_idr - b.realization_idr) / max(a.realization_idr, b.realization_idr)
                da, db = a.parsed_date, b.parsed_date
                day_diff = abs((db - da).days) if (da and db) else 999

                if a.realization_idr == b.realization_idr and a.contract_date == b.contract_date and a.package_name == b.package_name:
                    duplicate_pairs += 1
                    reason = f"Exact duplicate of {a.package_id} (identical agency, vendor, date, and amount)"
                    flags_by_pkg[b.package_id].append({"rule": "Duplicate", "severity": "High", "reason": reason})
                elif diff_pct <= 0.01 and day_diff <= 7:
                    duplicate_pairs += 1
                    reason = f"Near-duplicate of {a.package_id} ({day_diff}d apart, amount within {diff_pct * 100:.2f}%)"
                    flags_by_pkg[b.package_id].append({"rule": "Duplicate", "severity": "Medium", "reason": reason})

    # --- 4. Category Statistical Outlier Detection (IQR + Z-Score) ---
    cat_thresholds: dict[str, dict[str, float]] = {}
    for cat, vals in category_values.items():
        sv = sorted(vals)
        q1 = _percentile(sv, 0.25)
        q3 = _percentile(sv, 0.75)
        iqr = q3 - q1
        mean = statistics.fmean(sv)
        stdev = statistics.pstdev(sv) if len(sv) > 1 else 0.0
        cat_thresholds[cat] = {
            "median": round(_percentile(sv, 0.5), 2),
            "iqr_upper": round(q3 + 1.5 * iqr, 2),
            "mean": round(mean, 2),
            "stdev": round(stdev, 2),
        }

    outlier_count = 0
    for r in records:
        cat = r.category or "Uncategorized"
        th = cat_thresholds.get(cat)
        if not th or r.realization_idr <= 0:
            continue
        z = ((r.realization_idr - th["mean"]) / th["stdev"]) if th["stdev"] > 0 else 0.0
        if r.realization_idr > th["iqr_upper"] and z >= 2.5:
            outlier_count += 1
            flags_by_pkg[r.package_id].append(
                {
                    "rule": "Outlier",
                    "severity": "High",
                    "reason": f"Value {_format_idr(r.realization_idr)} exceeds {cat} IQR upper fence ({_format_idr(th['iqr_upper'])}) with Z-score {z:.2f}",
                }
            )

    # --- 5. Threshold Split-Purchase Detection (< Rp 200M Direct Procurement) ---
    split_groups: dict[tuple[str, str, str, str], list[ProcurementRecord]] = defaultdict(list)
    for r in records:
        if (
            r.procurement_method == "Pengadaan Langsung"
            and SPLIT_PURCHASE_LOWER_IDR <= r.realization_idr < DIRECT_PROCUREMENT_THRESHOLD_IDR
            and r.vendor_name
        ):
            split_groups[(r.agency, r.vendor_name, r.quarter, r.category)].append(r)

    split_cluster_count = 0
    for (ag, vname, qtr, cat), items in split_groups.items():
        if len(items) >= SPLIT_MIN_CLUSTER_SIZE:
            split_cluster_count += 1
            combined = sum(x.realization_idr for x in items)
            for x in items:
                flags_by_pkg[x.package_id].append(
                    {
                        "rule": "Split-Purchase",
                        "severity": "High",
                        "reason": (
                            f"{len(items)} Pengadaan Langsung packages in {qtr} ({cat}) to {vname} "
                            f"each just below Rp 200 Jt (combined {_format_idr(combined)})"
                        ),
                    }
                )

    # --- 6. Budget Overruns & Data Quality Scorecard ---
    mandatory_fields = ("package_id", "agency", "category", "procurement_method", "vendor_name", "contract_date")
    total_cells = len(records) * len(mandatory_fields)
    filled_cells = 0
    overrun_count = 0
    incomplete_rows = 0

    for r in records:
        row_missing = []
        for fld in mandatory_fields:
            if getattr(r, fld):
                filled_cells += 1
            else:
                row_missing.append(fld)
        if row_missing:
            incomplete_rows += 1
            flags_by_pkg[r.package_id].append(
                {
                    "rule": "Data Quality",
                    "severity": "Medium",
                    "reason": f"Missing mandatory field(s): {', '.join(row_missing)}",
                }
            )
        if r.budget_idr > 0 and r.realization_idr > r.budget_idr:
            overrun_count += 1
            pct = (r.realization_idr - r.budget_idr) / r.budget_idr * 100.0
            flags_by_pkg[r.package_id].append(
                {
                    "rule": "Budget Overrun",
                    "severity": "High",
                    "reason": f"Realization exceeds ceiling by +{pct:.1f}% ({_format_idr(r.realization_idr)} vs {_format_idr(r.budget_idr)})",
                }
            )

    completeness_pct = round((filled_cells / total_cells * 100.0), 2) if total_cells > 0 else 100.0

    # Compile flagged packages list with deterministic risk scores
    rec_by_id = {r.package_id: r for r in records}
    flagged_packages: list[dict[str, Any]] = []
    for pkg_id, flist in flags_by_pkg.items():
        r = rec_by_id[pkg_id]
        score = sum(35 if f["severity"] == "High" else 20 for f in flist)
        if r.agency in high_conc_agencies:
            score += 10
        flagged_packages.append(
            {
                "package_id": r.package_id,
                "quarter": r.quarter,
                "agency": r.agency,
                "category": r.category,
                "procurement_method": r.procurement_method,
                "package_name": r.package_name,
                "vendor_name": r.vendor_name or "(Missing)",
                "budget_idr": r.budget_idr,
                "realization_idr": r.realization_idr,
                "contract_date": r.contract_date or "(Missing)",
                "risk_score": min(score, 100),
                "rules": sorted({f["rule"] for f in flist}),
                "reasons": [f["reason"] for f in flist],
            }
        )
    flagged_packages.sort(key=lambda x: (-x["risk_score"], -x["realization_idr"]))

    # Quarter ordered Q1..Q4
    quarterly = [
        {
            "quarter": q,
            "budget_idr": round(quarter_stats[q]["budget_idr"], 2),
            "realization_idr": round(quarter_stats[q]["realization_idr"], 2),
            "packages": quarter_stats[q]["packages"],
            "share_pct": round(quarter_stats[q]["realization_idr"] / total_realization * 100.0, 1) if total_realization > 0 else 0.0,
        }
        for q in ("Q1", "Q2", "Q3", "Q4")
        if q in quarter_stats
    ]

    q4_share = next((x["share_pct"] for x in quarterly if x["quarter"] == "Q4"), 0.0)

    methods = [
        {
            "method": k,
            "budget_idr": round(v["budget_idr"], 2),
            "realization_idr": round(v["realization_idr"], 2),
            "packages": v["packages"],
        }
        for k, v in sorted(method_stats.items(), key=lambda kv: kv[1]["realization_idr"], reverse=True)
    ]

    # Sample scatter points for ECharts (all flagged + representative normal sample for lean JSON)
    flagged_ids = set(flags_by_pkg.keys())
    scatter_points = []
    for idx, r in enumerate(records):
        if r.package_id in flagged_ids or idx % 3 == 0:
            rules = sorted({f["rule"] for f in flags_by_pkg.get(r.package_id, [])})
            scatter_points.append(
                {
                    "id": r.package_id,
                    "name": r.package_name,
                    "agency": r.agency,
                    "category": r.category,
                    "method": r.procurement_method,
                    "budget_m": round(r.budget_idr / 1_000_000.0, 2),
                    "realization_m": round(r.realization_idr / 1_000_000.0, 2),
                    "flagged": bool(rules),
                    "primary_rule": rules[0] if rules else "Normal",
                }
            )

    return {
        "meta": {
            "disclaimer": "Independent Analytical Prototype using synthetic SIRUP/APBD-structured dataset. Not an official BPK or government audit report.",
            "record_count": len(records),
            "schema_columns": list(REQUIRED_COLUMNS),
        },
        "kpis": {
            "total_budget_idr": round(total_budget, 2),
            "total_realization_idr": round(total_realization, 2),
            "absorption_pct": absorption_pct,
            "package_count": len(records),
            "agency_count": len(unique_agencies),
            "vendor_count": len(unique_vendors),
            "flagged_package_count": len(flagged_packages),
            "data_completeness_pct": completeness_pct,
            "q4_spending_share_pct": q4_share,
        },
        "rule_summary": {
            "duplicate_pairs": duplicate_pairs,
            "statistical_outliers": outlier_count,
            "split_purchase_clusters": split_cluster_count,
            "budget_overruns": overrun_count,
            "incomplete_records": incomplete_rows,
            "high_concentration_agencies": len(high_conc_agencies),
        },
        "agencies": agency_summary,
        "quarterly": quarterly,
        "methods": methods,
        "top_vendors": top_vendors,
        "category_thresholds": cat_thresholds,
        "flagged_packages": flagged_packages,
        "scatter_points": scatter_points,
    }


def generate_audit_memo(report: dict[str, Any]) -> str:
    """Generate a deterministic Preliminary Analytical Procedures (PAP) working paper in Markdown."""
    k = report["kpis"]
    rs = report["rule_summary"]
    top_agencies = [a for a in report["agencies"] if a["concentration_level"] == "High"]
    lines = [
        "# Preliminary Analytical Procedures (PAP) — PublicSpend Audit Memo",
        "",
        f"> **Disclaimer:** {report['meta']['disclaimer']}",
        "",
        "## 1. Executive Summary",
        f"- **Total Budget Ceiling (Pagu):** {_format_idr(k['total_budget_idr'])}",
        f"- **Total Realization (Realisasi):** {_format_idr(k['total_realization_idr'])} ({k['absorption_pct']}% absorption)",
        f"- **Scope:** {k['package_count']} procurement packages across {k['agency_count']} agencies and {k['vendor_count']} active vendors",
        f"- **Packages Flagged for Further Review:** **{k['flagged_package_count']}** packages",
        f"- **Data Completeness Score:** {k['data_completeness_pct']}%",
        f"- **Q4 Year-End Spending Share:** {k['q4_spending_share_pct']}%",
        "",
        "## 2. Automated Risk Indicators Summary",
        "| Analytical Procedure | Findings | Audit Relevance (SPKN Alignment) |",
        "| :--- | :---: | :--- |",
        f"| Duplicate & Near-Duplicate Detection | {rs['duplicate_pairs']} pairs | Payment control & double-billing risk |",
        f"| Statistical Value Outliers (IQR + Z >= 2.5) | {rs['statistical_outliers']} packages | Price reasonableness & economy testing |",
        f"| Split-Purchase Clusters (< Rp 200 Jt) | {rs['split_purchase_clusters']} clusters | Procurement threshold circumvention risk |",
        f"| High Vendor Concentration (HHI >= 2500 / >= 40%) | {rs['high_concentration_agencies']} agencies | Competition & conflict-of-interest review |",
        f"| Budget Overruns (Realization > Ceiling) | {rs['budget_overruns']} packages | Budgetary compliance & addendum authorization |",
        f"| Incomplete Mandatory Records | {rs['incomplete_records']} rows | General IT & master-data input controls |",
        "",
        "## 3. Agencies with High Vendor Concentration",
    ]
    if top_agencies:
        for a in top_agencies:
            lines.append(
                f"- **{a['agency']}**: HHI `{a['hhi']}`, top vendor **{a['top_vendor']}** ({a['top_vendor_share_pct']}% of {_format_idr(a['realization_idr'])})"
            )
    else:
        lines.append("- None exceeded HHI >= 2500 or 40% single-vendor share.")

    lines.extend(["", "## 4. Top Priority Packages for Substantive Testing (Top 10)"])
    for p in report["flagged_packages"][:10]:
        rules = ", ".join(p["rules"])
        lines.append(
            f"- **`{p['package_id']}`** ({p['agency']} · {p['vendor_name']} · {_format_idr(p['realization_idr'])}) — "
            f"**[{rules}]** (Risk Score {p['risk_score']}): {'; '.join(p['reasons'])}"
        )

    lines.extend(
        [
            "",
            "## 5. Limitations & Professional Judgment",
            "- Statistical flags are **risk indicators**, not conclusive audit findings of fraud or non-compliance.",
            "- Every flagged package requires documentary vouching (KAK, HPS, kontrak, BAST, SP2D) by a qualified auditor.",
        ]
    )
    return "\n".join(lines) + "\n"
