"""Deterministic synthetic dataset generator modeled on Indonesian SIRUP/APBD procurement schemas.

IMPORTANT: All entities, vendor names, and Rupiah amounts generated here are 100% synthetic
for educational, demonstration, and audit-analytics testing purposes.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from .schema import REQUIRED_COLUMNS, ProcurementRecord

AGENCIES = [
    ("Dinas Pekerjaan Umum & Penataan Ruang", "DKI Jakarta"),
    ("Dinas Kesehatan Provinsi", "Jawa Barat"),
    ("Dinas Pendidikan & Kebudayaan", "Jawa Tengah"),
    ("Dinas Komunikasi, Informatika & Statistik", "DKI Jakarta"),
    ("Dinas Perhubungan", "Jawa Timur"),
    ("Dinas Pertanian & Ketahanan Pangan", "Sulawesi Selatan"),
    ("Dinas Lingkungan Hidup", "Bali"),
    ("Dinas Sosial", "Sumatera Utara"),
    ("Badan Pengelolaan Keuangan & Aset Daerah", "DI Yogyakarta"),
    ("Dinas Perumahan Rakyat & Kawasan Permukiman", "Banten"),
    ("Dinas Koperasi, UKM & Perdagangan", "Kalimantan Timur"),
    ("Sekretariat Daerah — Bagian Umum", "DKI Jakarta"),
]

CATEGORIES: dict[str, tuple[int, int, list[str]]] = {
    "IT & Digital Infrastructure": (45_000_000, 380_000_000, [
        "Pengadaan Server & Storage Data Center",
        "Lisensi Software Keamanan Jaringan",
        "Pengembangan Sistem Informasi Layanan Publik",
        "Pengadaan Perangkat Kerja & Workstation",
        "Pemeliharaan Infrastruktur Cloud & Backup",
    ]),
    "Road & Civil Construction": (180_000_000, 1_450_000_000, [
        "Rehabilitasi Jalan Lingkungan & Drainase",
        "Pemeliharaan Berkala Jembatan Penghubung",
        "Pembangunan Sarana Sanitasi & Air Bersih",
        "Renovasi Gedung Pelayanan Terpadu",
    ]),
    "Medical Supplies & Equipment": (80_000_000, 720_000_000, [
        "Pengadaan Alat Kesehatan Puskesmas",
        "Pengadaan Bahan Habis Pakai Laboratorium",
        "Kalibrasi & Pemeliharaan Alat Medis",
        "Pengadaan Obat Esensial Daerah",
    ]),
    "Office Operations & Consumables": (25_000_000, 165_000_000, [
        "Pengadaan ATK & Perlengkapan Administrasi",
        "Jasa Kebersihan & Pengamanan Gedung",
        "Pemeliharaan Kendaraan Operasional Dinas",
        "Pengadaan Perabotan Ruang Rapat",
    ]),
    "Consulting & Training Services": (60_000_000, 320_000_000, [
        "Jasa Konsultansi Perencanaan Teknis",
        "Bimbingan Teknis Manajemen Risiko & Audit",
        "Kajian Evaluasi Kinerja Layanan Publik",
        "Audit Keamanan Sistem Informasi",
    ]),
}

VENDOR_PREFIXES = ["PT", "CV", "UD", "Koperasi"]
VENDOR_CORES = [
    "Nusantara", "Mandiri", "Sejahtera", "Cakrawala", "Pratama", "Sentosa",
    "Sinergi", "Teknologi", "Karya", "Bintang", "Maju", "Persada", "Lestari",
    "Utama", "Pilar", "Gema", "Artha", "Cipta", "Bhakti", "Mitra",
]
VENDOR_SUFFIXES = [
    "Abadi", "Solusi", "Indo", "Digital", "Konstruksi", "Medika",
    "Jaya", "Perkasa", "Konsultan", "Logistik", "Teknika", "Makmur",
]

QUARTER_RANGES = {
    "Q1": (date(2026, 1, 10), date(2026, 3, 28)),
    "Q2": (date(2026, 4, 5), date(2026, 6, 26)),
    "Q3": (date(2026, 7, 5), date(2026, 9, 28)),
    "Q4": (date(2026, 10, 4), date(2026, 12, 18)),
}


def _random_date(rng: random.Random, start: date, end: date) -> str:
    delta = (end - start).days
    return (start + timedelta(days=rng.randint(0, max(delta, 1)))).isoformat()


def _build_vendors(rng: random.Random, count: int = 75) -> list[tuple[str, str]]:
    vendors: list[tuple[str, str]] = []
    used: set[str] = set()
    idx = 1
    while len(vendors) < count:
        name = f"{rng.choice(VENDOR_PREFIXES)} {rng.choice(VENDOR_CORES)} {rng.choice(VENDOR_SUFFIXES)}"
        if name in used:
            continue
        used.add(name)
        vendors.append((f"VND-{idx:03d}", name))
        idx += 1
    return vendors


def generate_synthetic_dataset(seed: int = 2026, base_count: int = 560) -> list[ProcurementRecord]:
    """Generate a reproducible FY2026 synthetic procurement dataset with known planted audit scenarios."""
    rng = random.Random(seed)
    vendors = _build_vendors(rng, 75)
    records: list[ProcurementRecord] = []

    # Quarter weights mirror real public-sector year-end absorption concentration (Q4 surge)
    quarter_choices = ["Q1"] * 15 + ["Q2"] * 22 + ["Q3"] * 26 + ["Q4"] * 37
    cat_names = list(CATEGORIES.keys())

    # Agency #3 (Diskominfo) gets realistic concentration toward 2 primary IT vendors
    concentrated_agency, concentrated_prov = AGENCIES[3]
    dominant_vendor_id, dominant_vendor_name = "VND-001", "PT Nusantara Digital Solusi"

    for i in range(1, base_count + 1):
        agency, province = rng.choice(AGENCIES)
        quarter = rng.choice(quarter_choices)
        category = rng.choice(cat_names)
        lo, hi, templates = CATEGORIES[category]
        pkg_name = f"{rng.choice(templates)} — Tahap {rng.randint(1, 3)}"

        budget = round(rng.uniform(lo, hi) / 100_000) * 100_000
        # Normal realization is 82% - 99.5% of budget ceiling
        absorption = rng.uniform(0.82, 0.995)
        realization = round((budget * absorption) / 100_000) * 100_000

        if budget <= 200_000_000:
            method = rng.choices(["Pengadaan Langsung", "E-Purchasing"], weights=[55, 45])[0]
        elif budget <= 500_000_000:
            method = rng.choices(["E-Purchasing", "Tender", "Penunjukan Langsung"], weights=[50, 42, 8])[0]
        else:
            method = rng.choices(["Tender", "E-Purchasing"], weights=[75, 25])[0]

        if agency == concentrated_agency and rng.random() < 0.62:
            vid, vname = dominant_vendor_id, dominant_vendor_name
        else:
            vid, vname = rng.choice(vendors)

        q_start, q_end = QUARTER_RANGES[quarter]
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{i:04d}",
                fiscal_year=2026,
                quarter=quarter,
                agency=agency,
                category=category,
                procurement_method=method,
                package_name=pkg_name,
                vendor_id=vid,
                vendor_name=vname,
                budget_idr=float(budget),
                realization_idr=float(realization),
                contract_date=_random_date(rng, q_start, q_end),
                province=province,
            )
        )

    next_id = base_count + 1

    # --- Planted Audit Scenario 1: Exact & Near-Duplicate Transactions (6 rows) ---
    for src_idx in (12, 48, 105):
        src = records[src_idx % len(records)]
        # Exact duplicate on a new package ID
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{next_id:04d}",
                fiscal_year=src.fiscal_year,
                quarter=src.quarter,
                agency=src.agency,
                category=src.category,
                procurement_method=src.procurement_method,
                package_name=src.package_name,
                vendor_id=src.vendor_id,
                vendor_name=src.vendor_name,
                budget_idr=src.budget_idr,
                realization_idr=src.realization_idr,
                contract_date=src.contract_date,
                province=src.province,
            )
        )
        next_id += 1

    for src_idx in (140, 210, 315):
        src = records[src_idx % len(records)]
        src_d = src.parsed_date or date(2026, 6, 15)
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{next_id:04d}",
                fiscal_year=src.fiscal_year,
                quarter=src.quarter,
                agency=src.agency,
                category=src.category,
                procurement_method=src.procurement_method,
                package_name=f"{src.package_name} (Revisi)",
                vendor_id=src.vendor_id,
                vendor_name=src.vendor_name,
                budget_idr=src.budget_idr,
                realization_idr=round(src.realization_idr * 1.004 / 100_000) * 100_000,
                contract_date=(src_d + timedelta(days=3)).isoformat(),
                province=src.province,
            )
        )
        next_id += 1

    # --- Planted Audit Scenario 2: Threshold Split-Purchase Clusters (< Rp 200M) ---
    split_specs = [
        (AGENCIES[0][0], AGENCIES[0][1], "Office Operations & Consumables", "VND-014", "CV Pilar Sejahtera", "Q4", date(2026, 11, 4), 4),
        (AGENCIES[2][0], AGENCIES[2][1], "IT & Digital Infrastructure", "VND-022", "CV Cipta Teknika", "Q3", date(2026, 8, 12), 4),
        (AGENCIES[11][0], AGENCIES[11][1], "Office Operations & Consumables", "VND-031", "PT Gema Makmur", "Q4", date(2026, 10, 18), 3),
    ]
    for ag, prov, cat, vid, vname, qtr, start_dt, count in split_specs:
        for k in range(count):
            amt = float(192_000_000 + k * 1_800_000)
            records.append(
                ProcurementRecord(
                    package_id=f"SIRUP-2026-{next_id:04d}",
                    fiscal_year=2026,
                    quarter=qtr,
                    agency=ag,
                    category=cat,
                    procurement_method="Pengadaan Langsung",
                    package_name=f"Pengadaan Paket Penunjang Bagian {k + 1}",
                    vendor_id=vid,
                    vendor_name=vname,
                    budget_idr=198_500_000.0,
                    realization_idr=amt,
                    contract_date=(start_dt + timedelta(days=k * 5)).isoformat(),
                    province=prov,
                )
            )
            next_id += 1

    # --- Planted Audit Scenario 3: Statistical Price / Value Outliers (6 rows) ---
    outlier_specs = [
        (AGENCIES[3][0], AGENCIES[3][1], "IT & Digital Infrastructure", "Pengadaan Sistem Integrasi Terpadu Multi-Tahun", 2_650_000_000.0, 2_590_000_000.0, "Q4"),
        (AGENCIES[1][0], AGENCIES[1][1], "Medical Supplies & Equipment", "Pengadaan Peralatan Diagnostik Rumah Sakit Rujukan", 3_100_000_000.0, 3_040_000_000.0, "Q3"),
        (AGENCIES[4][0], AGENCIES[4][1], "Office Operations & Consumables", "Pengadaan Perlengkapan Administrasi Terpadu", 920_000_000.0, 895_000_000.0, "Q4"),
        (AGENCIES[0][0], AGENCIES[0][1], "Road & Civil Construction", "Peningkatan Ruas Jalan Strategis Koridor Utama", 6_800_000_000.0, 6_620_000_000.0, "Q4"),
        (AGENCIES[8][0], AGENCIES[8][1], "Consulting & Training Services", "Jasa Konsultansi Transformasi Sistem Keuangan", 1_750_000_000.0, 1_720_000_000.0, "Q2"),
        (AGENCIES[10][0], AGENCIES[10][1], "Office Operations & Consumables", "Pengadaan Paket Logistik & Inventaris Kantor", 840_000_000.0, 830_000_000.0, "Q4"),
    ]
    for ag, prov, cat, name, bud, real, qtr in outlier_specs:
        vid, vname = rng.choice(vendors)
        q_start, q_end = QUARTER_RANGES[qtr]
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{next_id:04d}",
                fiscal_year=2026,
                quarter=qtr,
                agency=ag,
                category=cat,
                procurement_method="Penunjukan Langsung" if real < 2_000_000_000 else "Tender",
                package_name=name,
                vendor_id=vid,
                vendor_name=vname,
                budget_idr=bud,
                realization_idr=real,
                contract_date=_random_date(rng, q_start, q_end),
                province=prov,
            )
        )
        next_id += 1

    # --- Planted Audit Scenario 4: Budget Overruns & Data Quality Defects (7 rows) ---
    # 3 overruns (realization > budget)
    for k in range(3):
        ag, prov = AGENCIES[(k + 5) % len(AGENCIES)]
        vid, vname = rng.choice(vendors)
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{next_id:04d}",
                fiscal_year=2026,
                quarter="Q4",
                agency=ag,
                category="Road & Civil Construction",
                procurement_method="Tender",
                package_name=f"Addendum Pekerjaan Fisik Lapangan #{k + 1}",
                vendor_id=vid,
                vendor_name=vname,
                budget_idr=420_000_000.0,
                realization_idr=482_000_000.0 + k * 15_000_000.0,
                contract_date=f"2026-12-0{k + 2}",
                province=prov,
            )
        )
        next_id += 1

    # 4 incomplete records (missing vendor_name or contract_date)
    for k in range(4):
        ag, prov = AGENCIES[(k + 2) % len(AGENCIES)]
        records.append(
            ProcurementRecord(
                package_id=f"SIRUP-2026-{next_id:04d}",
                fiscal_year=2026,
                quarter="Q3",
                agency=ag,
                category="Office Operations & Consumables",
                procurement_method="Pengadaan Langsung",
                package_name=f"Paket Administrasi Belum Lengkap #{k + 1}",
                vendor_id="" if k % 2 == 0 else f"VND-09{k}",
                vendor_name="" if k % 2 == 0 else "CV Data Parsial",
                budget_idr=95_000_000.0,
                realization_idr=88_000_000.0,
                contract_date="" if k % 2 == 1 else "2026-08-19",
                province=prov,
            )
        )
        next_id += 1

    return records


def write_dataset_csv(records: list[ProcurementRecord], output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(REQUIRED_COLUMNS))
        writer.writeheader()
        for rec in records:
            writer.writerow(rec.to_dict())
    return path
