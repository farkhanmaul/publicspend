"""Data schema and parsing utilities for PublicSpend."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any

REQUIRED_COLUMNS = (
    "package_id",
    "fiscal_year",
    "quarter",
    "agency",
    "category",
    "procurement_method",
    "package_name",
    "vendor_id",
    "vendor_name",
    "budget_idr",
    "realization_idr",
    "contract_date",
    "province",
)


@dataclass(slots=True)
class ProcurementRecord:
    package_id: str
    fiscal_year: int
    quarter: str
    agency: str
    category: str
    procurement_method: str
    package_name: str
    vendor_id: str
    vendor_name: str
    budget_idr: float
    realization_idr: float
    contract_date: str
    province: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def parsed_date(self) -> date | None:
        if not self.contract_date:
            return None
        try:
            return date.fromisoformat(self.contract_date.strip()[:10])
        except ValueError:
            return None


def safe_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        cleaned = str(value).replace(",", "").strip()
        return float(cleaned)
    except ValueError:
        return default


def safe_int(value: Any, default: int = 0) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(str(value).replace(",", "").strip()))
    except ValueError:
        return default


def record_from_row(row: dict[str, Any]) -> ProcurementRecord:
    return ProcurementRecord(
        package_id=str(row.get("package_id") or "").strip(),
        fiscal_year=safe_int(row.get("fiscal_year"), 2026),
        quarter=str(row.get("quarter") or "").strip(),
        agency=str(row.get("agency") or "").strip(),
        category=str(row.get("category") or "").strip(),
        procurement_method=str(row.get("procurement_method") or "").strip(),
        package_name=str(row.get("package_name") or "").strip(),
        vendor_id=str(row.get("vendor_id") or "").strip(),
        vendor_name=str(row.get("vendor_name") or "").strip(),
        budget_idr=safe_float(row.get("budget_idr"), 0.0),
        realization_idr=safe_float(row.get("realization_idr"), 0.0),
        contract_date=str(row.get("contract_date") or "").strip(),
        province=str(row.get("province") or "").strip(),
    )
