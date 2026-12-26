"""Automated pytest suite verifying all 6 deterministic PublicSpend audit rules."""

from __future__ import annotations

import json
from pathlib import Path

from publicspend.analyzer import analyze_records, generate_audit_memo, load_csv
from publicspend.cli import main as cli_main
from publicspend.generator import generate_synthetic_dataset, write_dataset_csv
from publicspend.schema import ProcurementRecord


def test_synthetic_generator_is_deterministic_and_rich():
    r1 = generate_synthetic_dataset(seed=2026, base_count=560)
    r2 = generate_synthetic_dataset(seed=2026, base_count=560)
    assert len(r1) == len(r2) == 590
    assert r1[0].to_dict() == r2[0].to_dict()


def test_all_six_audit_modules_detect_planted_anomalies():
    records = generate_synthetic_dataset(seed=2026, base_count=560)
    report = analyze_records(records)

    kpis = report["kpis"]
    rs = report["rule_summary"]

    assert kpis["package_count"] == 590
    assert kpis["total_budget_idr"] > 0
    assert 75.0 <= kpis["absorption_pct"] <= 105.0
    assert kpis["data_completeness_pct"] < 100.0

    # Verify every single planted risk scenario is caught deterministically
    assert rs["duplicate_pairs"] >= 6
    assert rs["statistical_outliers"] >= 5
    assert rs["split_purchase_clusters"] >= 3
    assert rs["budget_overruns"] >= 3
    assert rs["incomplete_records"] >= 4
    assert rs["high_concentration_agencies"] >= 1
    assert kpis["flagged_package_count"] >= 20


def test_exact_duplicate_and_split_purchase_unit_rules():
    sample = [
        ProcurementRecord("P-1", 2026, "Q4", "Agency A", "Office", "Pengadaan Langsung", "ATK Paket 1", "V1", "CV Alpha", 199_000_000, 195_000_000, "2026-11-01", "DKI"),
        ProcurementRecord("P-2", 2026, "Q4", "Agency A", "Office", "Pengadaan Langsung", "ATK Paket 1", "V1", "CV Alpha", 199_000_000, 195_000_000, "2026-11-01", "DKI"),
        ProcurementRecord("P-3", 2026, "Q4", "Agency A", "Office", "Pengadaan Langsung", "ATK Paket 3", "V1", "CV Alpha", 199_000_000, 196_000_000, "2026-11-12", "DKI"),
        ProcurementRecord("P-4", 2026, "Q4", "Agency A", "Office", "Tender", "Overrun Pkg", "V2", "PT Beta", 100_000_000, 125_000_000, "", "DKI"),
    ]
    report = analyze_records(sample)
    rules_by_id = {x["package_id"]: set(x["rules"]) for x in report["flagged_packages"]}

    assert "Duplicate" in rules_by_id["P-2"]
    assert "Split-Purchase" in rules_by_id["P-1"]
    assert "Budget Overrun" in rules_by_id["P-4"]
    assert "Data Quality" in rules_by_id["P-4"]


def test_csv_roundtrip_and_cli_demo(tmp_path: Path):
    rc = cli_main(["demo", "--dir", str(tmp_path)])
    assert rc == 0

    csv_file = tmp_path / "publicspend_synthetic_2026.csv"
    json_file = tmp_path / "publicspend_summary.json"
    memo_file = tmp_path / "preliminary_audit_memo.md"
    assert csv_file.exists() and json_file.exists() and memo_file.exists()

    loaded = load_csv(csv_file)
    assert len(loaded) == 590

    parsed = json.loads(json_file.read_text(encoding="utf-8"))
    memo = generate_audit_memo(parsed)
    assert "Preliminary Analytical Procedures" in memo
    assert "SPKN Alignment" in memo


def test_generate_and_analyze_cli_commands(tmp_path: Path):
    csv_out = tmp_path / "custom.csv"
    json_out = tmp_path / "report.json"
    memo_out = tmp_path / "memo.md"

    assert cli_main(["generate", "--seed", "42", "--rows", "100", "--out", str(csv_out)]) == 0
    assert cli_main(["analyze", str(csv_out), "--out", str(json_out), "--memo", str(memo_out)]) == 0
    assert json_out.exists() and memo_out.exists()


def test_bps_client_graceful_without_key(monkeypatch):
    from publicspend.bps import fetch_bps_domains
    monkeypatch.delenv("BPS_API_KEY", raising=False)
    res = fetch_bps_domains(api_key="")
    assert res["available"] is False
