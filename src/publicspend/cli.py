"""Command-line interface for PublicSpend."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyzer import analyze_records, generate_audit_memo, load_csv
from .generator import generate_synthetic_dataset, write_dataset_csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="publicspend",
        description="PublicSpend — Deterministic Public Budget & Procurement Audit Intelligence CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", help="Generate deterministic synthetic SIRUP/APBD dataset CSV")
    p_gen.add_argument("--seed", type=int, default=2026, help="Random seed (default: 2026)")
    p_gen.add_argument("--rows", type=int, default=560, help="Base record count before planted anomalies")
    p_gen.add_argument("--out", default="data/publicspend_synthetic_2026.csv", help="Output CSV path")

    p_an = sub.add_parser("analyze", help="Run all 6 audit analytics modules on a procurement CSV")
    p_an.add_argument("csv_path", help="Input procurement CSV file")
    p_an.add_argument("--out", default="", help="Optional output JSON report path")
    p_an.add_argument("--memo", default="", help="Optional output Markdown Preliminary Audit Memo path")

    p_demo = sub.add_parser("demo", help="Generate synthetic dataset, run full analysis, and emit JSON + Memo")
    p_demo.add_argument("--dir", default="data", help="Output directory (default: data)")

    args = parser.parse_args(argv)

    if args.command == "generate":
        records = generate_synthetic_dataset(seed=args.seed, base_count=args.rows)
        out = write_dataset_csv(records, args.out)
        print(f"Generated {len(records)} synthetic procurement records -> {out}")
        return 0

    if args.command == "analyze":
        records = load_csv(args.csv_path)
        report = analyze_records(records)
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.memo:
            memo_p = Path(args.memo)
            memo_p.parent.mkdir(parents=True, exist_ok=True)
            memo_p.write_text(generate_audit_memo(report), encoding="utf-8")
        k = report["kpis"]
        print(
            f"Analyzed {k['package_count']} packages | Absorption: {k['absorption_pct']}% | "
            f"Flagged: {k['flagged_package_count']} | Completeness: {k['data_completeness_pct']}%"
        )
        return 0

    if args.command == "demo":
        out_dir = Path(args.dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        records = generate_synthetic_dataset(seed=2026, base_count=560)
        csv_p = write_dataset_csv(records, out_dir / "publicspend_synthetic_2026.csv")
        report = analyze_records(records)
        json_p = out_dir / "publicspend_summary.json"
        memo_p = out_dir / "preliminary_audit_memo.md"
        json_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        memo_p.write_text(generate_audit_memo(report), encoding="utf-8")
        print(f"Demo complete: {csv_p}, {json_p}, {memo_p}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
