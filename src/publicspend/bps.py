"""Optional live client for BPS (Badan Pusat Statistik) Web API v1."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any

BPS_BASE = "https://webapi.bps.go.id/v1/api"


def fetch_bps_domains(api_key: str | None = None, timeout: int = 12) -> dict[str, Any]:
    """Fetch official BPS regional/national domain count for macro benchmark enrichment."""
    key = api_key or os.environ.get("BPS_API_KEY", "").strip()
    if not key:
        return {"available": False, "reason": "BPS_API_KEY not configured"}

    url = f"{BPS_BASE}/domain/type/all/key/{key}/"
    req = urllib.request.Request(url, headers={"User-Agent": "publicspend-audit/0.1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if data.get("status") != "OK" or not isinstance(data.get("data"), list):
        return {"available": False, "reason": "Unexpected BPS API response"}

    meta = data["data"][0] if data["data"] else {}
    domains = data["data"][1] if len(data["data"]) > 1 else []
    return {
        "available": True,
        "total_domains": meta.get("total", len(domains)),
        "sample_domains": [d.get("domain_name") for d in domains[:5]],
    }
