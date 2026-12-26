export interface ProcurementRow {
  package_id: string;
  fiscal_year: number;
  quarter: string;
  agency: string;
  category: string;
  procurement_method: string;
  package_name: string;
  vendor_id: string;
  vendor_name: string;
  budget_idr: number;
  realization_idr: number;
  contract_date: string;
  province: string;
}

export interface AuditReport {
  meta: { disclaimer: string; record_count: number };
  kpis: {
    total_budget_idr: number;
    total_realization_idr: number;
    absorption_pct: number;
    package_count: number;
    agency_count: number;
    vendor_count: number;
    flagged_package_count: number;
    data_completeness_pct: number;
    q4_spending_share_pct: number;
  };
  rule_summary: {
    duplicate_pairs: number;
    statistical_outliers: number;
    split_purchase_clusters: number;
    budget_overruns: number;
    incomplete_records: number;
    high_concentration_agencies: number;
  };
  agencies: Array<{
    agency: string;
    province: string;
    budget_idr: number;
    realization_idr: number;
    absorption_pct: number;
    package_count: number;
    vendor_count: number;
    hhi: number;
    top_vendor: string;
    top_vendor_share_pct: number;
    concentration_level: string;
  }>;
  quarterly: Array<{ quarter: string; budget_idr: number; realization_idr: number; packages: number; share_pct: number }>;
  top_vendors: Array<{ vendor_name: string; realization_idr: number; share_pct: number; packages: number; agency_count: number }>;
  flagged_packages: Array<{
    package_id: string;
    quarter: string;
    agency: string;
    category: string;
    procurement_method: string;
    package_name: string;
    vendor_name: string;
    budget_idr: number;
    realization_idr: number;
    contract_date: string;
    risk_score: number;
    rules: string[];
    reasons: string[];
  }>;
  scatter_points: Array<{
    id: string;
    name: string;
    agency: string;
    category: string;
    method: string;
    budget_m: number;
    realization_m: number;
    flagged: boolean;
    primary_rule: string;
  }>;
}

export function formatIdr(amount: number): string {
  if (amount >= 1_000_000_000_000) return `Rp ${(amount / 1_000_000_000_000).toFixed(2)} T`;
  if (amount >= 1_000_000_000) return `Rp ${(amount / 1_000_000_000).toFixed(2)} M`;
  if (amount >= 1_000_000) return `Rp ${(amount / 1_000_000).toFixed(1)} Jt`;
  return `Rp ${Math.round(amount).toLocaleString('id-ID')}`;
}

function parseCsvLine(line: string): string[] {
  const out: string[] = [];
  let cur = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (inQuotes) {
      if (ch === '"' && line[i + 1] === '"') {
        cur += '"';
        i++;
      } else if (ch === '"') {
        inQuotes = false;
      } else {
        cur += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ',') {
      out.push(cur.trim());
      cur = '';
    } else {
      cur += ch;
    }
  }
  out.push(cur.trim());
  return out;
}

export function parseProcurementCsv(text: string): ProcurementRow[] {
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (lines.length < 2) return [];
  const headers = parseCsvLine(lines[0]).map((h) => h.toLowerCase());
  const idx = (name: string) => headers.indexOf(name);
  const num = (v: string) => {
    const n = Number(String(v || '').replace(/,/g, '').trim());
    return Number.isFinite(n) ? n : 0;
  };

  const rows: ProcurementRow[] = [];
  for (let i = 1; i < lines.length; i++) {
    const cols = parseCsvLine(lines[i]);
    const get = (name: string) => {
      const p = idx(name);
      return p >= 0 && p < cols.length ? cols[p] : '';
    };
    rows.push({
      package_id: get('package_id') || `ROW-${i}`,
      fiscal_year: Math.round(num(get('fiscal_year'))) || 2026,
      quarter: get('quarter') || 'Unknown',
      agency: get('agency'),
      category: get('category') || 'Uncategorized',
      procurement_method: get('procurement_method') || 'Unknown',
      package_name: get('package_name'),
      vendor_id: get('vendor_id'),
      vendor_name: get('vendor_name'),
      budget_idr: num(get('budget_idr')),
      realization_idr: num(get('realization_idr')),
      contract_date: get('contract_date'),
      province: get('province'),
    });
  }
  return rows;
}

function percentile(sorted: number[], p: number): number {
  if (!sorted.length) return 0;
  const k = (sorted.length - 1) * p;
  const f = Math.floor(k);
  const c = Math.ceil(k);
  if (f === c) return sorted[f];
  return sorted[f] * (c - k) + sorted[c] * (k - f);
}

export function analyzeClientCsv(records: ProcurementRow[], sourceName: string): AuditReport {
  let totalBudget = 0;
  let totalReal = 0;
  const vendorSet = new Set<string>();
  const agencyMap = new Map<string, { agency: string; province: string; budget: number; real: number; pkgs: number; vendors: Map<string, number> }>();
  const qMap = new Map<string, { budget: number; real: number; pkgs: number }>();
  const catVals = new Map<string, number[]>();
  const globalVendors = new Map<string, { real: number; pkgs: number; agencies: Set<string> }>();

  for (const r of records) {
    totalBudget += r.budget_idr;
    totalReal += r.realization_idr;
    if (r.vendor_name) vendorSet.add(r.vendor_name);

    const ag = r.agency || 'Unknown Agency';
    if (!agencyMap.has(ag)) agencyMap.set(ag, { agency: ag, province: r.province, budget: 0, real: 0, pkgs: 0, vendors: new Map() });
    const a = agencyMap.get(ag)!;
    a.budget += r.budget_idr;
    a.real += r.realization_idr;
    a.pkgs++;
    if (r.vendor_name) a.vendors.set(r.vendor_name, (a.vendors.get(r.vendor_name) || 0) + r.realization_idr);

    const q = r.quarter || 'Unknown';
    if (!qMap.has(q)) qMap.set(q, { budget: 0, real: 0, pkgs: 0 });
    const qObj = qMap.get(q)!;
    qObj.budget += r.budget_idr;
    qObj.real += r.realization_idr;
    qObj.pkgs++;

    if (r.realization_idr > 0) {
      const cat = r.category || 'Uncategorized';
      if (!catVals.has(cat)) catVals.set(cat, []);
      catVals.get(cat)!.push(r.realization_idr);
    }

    if (r.vendor_name) {
      if (!globalVendors.has(r.vendor_name)) globalVendors.set(r.vendor_name, { real: 0, pkgs: 0, agencies: new Set() });
      const gv = globalVendors.get(r.vendor_name)!;
      gv.real += r.realization_idr;
      gv.pkgs++;
      gv.agencies.add(ag);
    }
  }

  const highConc = new Set<string>();
  const agencies = [...agencyMap.values()].map((a) => {
    const shares = [...a.vendors.entries()]
      .map(([v, amt]) => ({ v, pct: a.real > 0 ? (amt / a.real) * 100 : 0 }))
      .sort((x, y) => y.pct - x.pct);
    const hhi = Number(shares.reduce((acc, s) => acc + s.pct * s.pct, 0).toFixed(1));
    const topShare = Number((shares[0]?.pct || 0).toFixed(1));
    if (hhi >= 2500 || topShare >= 40) highConc.add(a.agency);
    return {
      agency: a.agency,
      province: a.province,
      budget_idr: a.budget,
      realization_idr: a.real,
      absorption_pct: a.budget > 0 ? Number(((a.real / a.budget) * 100).toFixed(2)) : 0,
      package_count: a.pkgs,
      vendor_count: a.vendors.size,
      hhi,
      top_vendor: shares[0]?.v || '—',
      top_vendor_share_pct: topShare,
      concentration_level: hhi >= 2500 || topShare >= 40 ? 'High' : hhi >= 1500 ? 'Moderate' : 'Low',
    };
  }).sort((x, y) => y.realization_idr - x.realization_idr);

  const flags = new Map<string, Array<{ rule: string; sev: 'High' | 'Medium'; reason: string }>>();
  const addFlag = (id: string, rule: string, sev: 'High' | 'Medium', reason: string) => {
    if (!flags.has(id)) flags.set(id, []);
    flags.get(id)!.push({ rule, sev, reason });
  };

  // Duplicates
  let duplicatePairs = 0;
  const byAV = new Map<string, ProcurementRow[]>();
  for (const r of records) {
    if (r.agency && r.vendor_name && r.realization_idr > 0) {
      const k = `${r.agency}|||${r.vendor_name}`;
      if (!byAV.has(k)) byAV.set(k, []);
      byAV.get(k)!.push(r);
    }
  }
  for (const grp of byAV.values()) {
    if (grp.length < 2) continue;
    grp.sort((a, b) => a.contract_date.localeCompare(b.contract_date) || a.package_id.localeCompare(b.package_id));
    for (let i = 0; i < grp.length; i++) {
      for (let j = i + 1; j < grp.length; j++) {
        const a = grp[i];
        const b = grp[j];
        const diffPct = Math.abs(a.realization_idr - b.realization_idr) / Math.max(a.realization_idr, b.realization_idr);
        const da = Date.parse(a.contract_date);
        const db = Date.parse(b.contract_date);
        const days = Number.isFinite(da) && Number.isFinite(db) ? Math.abs(db - da) / 86400000 : 999;
        if (a.realization_idr === b.realization_idr && a.contract_date === b.contract_date && a.package_name === b.package_name) {
          duplicatePairs++;
          addFlag(b.package_id, 'Duplicate', 'High', `Exact duplicate of ${a.package_id}`);
        } else if (diffPct <= 0.01 && days <= 7) {
          duplicatePairs++;
          addFlag(b.package_id, 'Duplicate', 'Medium', `Near-duplicate of ${a.package_id} (${Math.round(days)}d apart)`);
        }
      }
    }
  }

  // Outliers
  let outlierCount = 0;
  const catStats = new Map<string, { upper: number; mean: number; stdev: number }>();
  for (const [cat, vals] of catVals.entries()) {
    const sv = vals.slice().sort((a, b) => a - b);
    const q1 = percentile(sv, 0.25);
    const q3 = percentile(sv, 0.75);
    const mean = sv.reduce((s, v) => s + v, 0) / sv.length;
    const stdev = Math.sqrt(sv.reduce((s, v) => s + (v - mean) ** 2, 0) / sv.length);
    catStats.set(cat, { upper: q3 + 1.5 * (q3 - q1), mean, stdev });
  }
  for (const r of records) {
    const st = catStats.get(r.category || 'Uncategorized');
    if (!st || r.realization_idr <= 0) continue;
    const z = st.stdev > 0 ? (r.realization_idr - st.mean) / st.stdev : 0;
    if (r.realization_idr > st.upper && z >= 2.5) {
      outlierCount++;
      addFlag(r.package_id, 'Outlier', 'High', `Exceeds ${r.category} IQR upper fence (${formatIdr(st.upper)}), Z=${z.toFixed(2)}`);
    }
  }

  // Split purchases
  const splitMap = new Map<string, ProcurementRow[]>();
  for (const r of records) {
    if (r.procurement_method === 'Pengadaan Langsung' && r.realization_idr >= 160_000_000 && r.realization_idr < 200_000_000 && r.vendor_name) {
      const k = `${r.agency}|||${r.vendor_name}|||${r.quarter}|||${r.category}`;
      if (!splitMap.has(k)) splitMap.set(k, []);
      splitMap.get(k)!.push(r);
    }
  }
  let splitClusters = 0;
  for (const items of splitMap.values()) {
    if (items.length >= 3) {
      splitClusters++;
      const combined = items.reduce((s, x) => s + x.realization_idr, 0);
      for (const x of items) {
        addFlag(x.package_id, 'Split-Purchase', 'High', `${items.length} direct packages below Rp 200 Jt in ${x.quarter} (combined ${formatIdr(combined)})`);
      }
    }
  }

  // Overruns & completeness
  const mand: Array<keyof ProcurementRow> = ['package_id', 'agency', 'category', 'procurement_method', 'vendor_name', 'contract_date'];
  let filled = 0;
  let overruns = 0;
  let incomplete = 0;
  for (const r of records) {
    const miss: string[] = [];
    for (const f of mand) {
      if (String(r[f] || '').trim()) filled++;
      else miss.push(f);
    }
    if (miss.length) {
      incomplete++;
      addFlag(r.package_id, 'Data Quality', 'Medium', `Missing field(s): ${miss.join(', ')}`);
    }
    if (r.budget_idr > 0 && r.realization_idr > r.budget_idr) {
      overruns++;
      addFlag(r.package_id, 'Budget Overrun', 'High', `Realization exceeds budget ceiling (${formatIdr(r.realization_idr)} vs ${formatIdr(r.budget_idr)})`);
    }
  }

  const byId = new Map(records.map((r) => [r.package_id, r]));
  const flagged_packages = [...flags.entries()].map(([id, fl]) => {
    const r = byId.get(id)!;
    let score = fl.reduce((s, x) => s + (x.sev === 'High' ? 35 : 20), 0);
    if (highConc.has(r.agency)) score += 10;
    return {
      package_id: r.package_id,
      quarter: r.quarter,
      agency: r.agency,
      category: r.category,
      procurement_method: r.procurement_method,
      package_name: r.package_name,
      vendor_name: r.vendor_name || '(Missing)',
      budget_idr: r.budget_idr,
      realization_idr: r.realization_idr,
      contract_date: r.contract_date || '(Missing)',
      risk_score: Math.min(score, 100),
      rules: [...new Set(fl.map((x) => x.rule))].sort(),
      reasons: fl.map((x) => x.reason),
    };
  }).sort((a, b) => b.risk_score - a.risk_score || b.realization_idr - a.realization_idr);

  const quarterly = ['Q1', 'Q2', 'Q3', 'Q4']
    .filter((q) => qMap.has(q))
    .map((q) => {
      const o = qMap.get(q)!;
      return {
        quarter: q,
        budget_idr: o.budget,
        realization_idr: o.real,
        packages: o.pkgs,
        share_pct: totalReal > 0 ? Number(((o.real / totalReal) * 100).toFixed(1)) : 0,
      };
    });

  const top_vendors = [...globalVendors.entries()]
    .map(([v, o]) => ({
      vendor_name: v,
      realization_idr: o.real,
      share_pct: totalReal > 0 ? Number(((o.real / totalReal) * 100).toFixed(2)) : 0,
      packages: o.pkgs,
      agency_count: o.agencies.size,
    }))
    .sort((a, b) => b.realization_idr - a.realization_idr)
    .slice(0, 15);

  const scatter_points = records
    .filter((r, i) => flags.has(r.package_id) || i % 3 === 0)
    .map((r) => {
      const rules = flags.get(r.package_id)?.map((x) => x.rule) || [];
      return {
        id: r.package_id,
        name: r.package_name,
        agency: r.agency,
        category: r.category,
        method: r.procurement_method,
        budget_m: Number((r.budget_idr / 1_000_000).toFixed(2)),
        realization_m: Number((r.realization_idr / 1_000_000).toFixed(2)),
        flagged: rules.length > 0,
        primary_rule: rules[0] || 'Normal',
      };
    });

  return {
    meta: {
      disclaimer: `Local browser analysis of "${sourceName}" (100% client-side — zero rows uploaded to any server).`,
      record_count: records.length,
    },
    kpis: {
      total_budget_idr: totalBudget,
      total_realization_idr: totalReal,
      absorption_pct: totalBudget > 0 ? Number(((totalReal / totalBudget) * 100).toFixed(2)) : 0,
      package_count: records.length,
      agency_count: agencyMap.size,
      vendor_count: vendorSet.size,
      flagged_package_count: flagged_packages.length,
      data_completeness_pct: records.length > 0 ? Number(((filled / (records.length * mand.length)) * 100).toFixed(2)) : 100,
      q4_spending_share_pct: quarterly.find((q) => q.quarter === 'Q4')?.share_pct || 0,
    },
    rule_summary: {
      duplicate_pairs: duplicatePairs,
      statistical_outliers: outlierCount,
      split_purchase_clusters: splitClusters,
      budget_overruns: overruns,
      incomplete_records: incomplete,
      high_concentration_agencies: highConc.size,
    },
    agencies,
    quarterly,
    top_vendors,
    flagged_packages,
    scatter_points,
  };
}

export function buildMarkdownMemo(report: AuditReport): string {
  const k = report.kpis;
  const rs = report.rule_summary;
  const lines = [
    '# Preliminary Analytical Procedures (PAP) — PublicSpend Audit Memo',
    '',
    `> ${report.meta.disclaimer}`,
    '',
    '## Executive Summary',
    `- **Total Budget Ceiling:** ${formatIdr(k.total_budget_idr)}`,
    `- **Total Realization:** ${formatIdr(k.total_realization_idr)} (${k.absorption_pct}% absorption)`,
    `- **Scope:** ${k.package_count} packages · ${k.agency_count} agencies · ${k.vendor_count} active vendors`,
    `- **Flagged for Review:** ${k.flagged_package_count} packages`,
    `- **Data Completeness:** ${k.data_completeness_pct}% | **Q4 Share:** ${k.q4_spending_share_pct}%`,
    '',
    '## Automated Risk Indicators',
    `- Duplicate / Near-Duplicate Pairs: ${rs.duplicate_pairs}`,
    `- Statistical Outliers (IQR + Z >= 2.5): ${rs.statistical_outliers}`,
    `- Split-Purchase Clusters (< Rp 200 Jt): ${rs.split_purchase_clusters}`,
    `- High Vendor Concentration Agencies (HHI >= 2500 / >= 40%): ${rs.high_concentration_agencies}`,
    `- Budget Overruns: ${rs.budget_overruns}`,
    `- Incomplete Records: ${rs.incomplete_records}`,
    '',
    '## Top Priority Packages for Substantive Testing',
    ...report.flagged_packages.slice(0, 15).map(
      (p) => `- **${p.package_id}** (${p.agency} · ${p.vendor_name} · ${formatIdr(p.realization_idr)}) [${p.rules.join(', ')}] — ${p.reasons.join('; ')}`
    ),
  ];
  return lines.join('\n') + '\n';
}
