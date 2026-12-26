import * as echarts from 'echarts/core';
import { BarChart, LineChart, ScatterChart } from 'echarts/charts';
import { GridComponent, LegendComponent, MarkLineComponent, TooltipComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import {
  analyzeClientCsv,
  buildMarkdownMemo,
  formatIdr,
  parseProcurementCsv,
  type AuditReport,
} from '../lib/client-audit';

echarts.use([BarChart, LineChart, ScatterChart, GridComponent, LegendComponent, MarkLineComponent, TooltipComponent, CanvasRenderer]);

function esc(s: unknown): string {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function getThemeColors() {
  const dark = document.documentElement.dataset.theme === 'dark';
  return {
    text: dark ? '#cbd5e1' : '#334155',
    muted: dark ? '#94a3b8' : '#64748b',
    grid: dark ? '#1f2937' : '#e2e8f0',
    blue: dark ? '#60a5fa' : '#2563eb',
    green: dark ? '#34d399' : '#059669',
    amber: dark ? '#fbbf24' : '#d97706',
    red: dark ? '#f87171' : '#dc2626',
  };
}

let currentReport: AuditReport | null = null;
const charts: echarts.ECharts[] = [];

function initChart(id: string): echarts.ECharts | null {
  const el = document.getElementById(id);
  if (!el) return null;
  const existing = echarts.getInstanceByDom(el);
  if (existing) existing.dispose();
  const c = echarts.init(el, undefined, { renderer: 'canvas' });
  charts.push(c);
  return c;
}

function renderAll(report: AuditReport, sourceLabel: string) {
  currentReport = report;
  const k = report.kpis;
  const rs = report.rule_summary;

  const setText = (id: string, val: string) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  };

  setText('source-pill', sourceLabel);
  setText('kpi-budget', formatIdr(k.total_budget_idr));
  setText('kpi-realization', formatIdr(k.total_realization_idr));
  setText('kpi-absorption', `${k.absorption_pct}% absorption · Q4 ${k.q4_spending_share_pct}%`);
  setText('kpi-packages', `${k.package_count.toLocaleString()} pkgs`);
  setText('kpi-vendors', `${k.agency_count} agencies · ${k.vendor_count} vendors`);
  setText('kpi-flagged', `${k.flagged_package_count} flagged`);
  setText('kpi-completeness', `${k.data_completeness_pct}% complete`);

  setText('rs-dup', String(rs.duplicate_pairs));
  setText('rs-out', String(rs.statistical_outliers));
  setText('rs-split', String(rs.split_purchase_clusters));
  setText('rs-conc', String(rs.high_concentration_agencies));
  setText('rs-over', String(rs.budget_overruns));
  setText('rs-inc', String(rs.incomplete_records));

  renderCharts(report);
  renderAgenciesTable(report);
  renderFlaggedTable(report);
}

function renderCharts(report: AuditReport) {
  charts.length = 0;
  const c = getThemeColors();

  // 1. Agency Budget vs Realization (Top 8)
  const c1 = initChart('chart-agency');
  if (c1) {
    const top = report.agencies.slice(0, 8);
    const shortName = (n: string) => (n.length > 26 ? `${n.slice(0, 24)}…` : n);
    c1.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: ['Budget (Rp M)', 'Realization (Rp M)'], textStyle: { color: c.text }, top: 0 },
      grid: { left: 10, right: 16, top: 34, bottom: 10, containLabel: true },
      xAxis: { type: 'value', axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
      yAxis: {
        type: 'category',
        data: top.map((a) => shortName(a.agency)).reverse(),
        axisLabel: { color: c.text, fontSize: 11 },
      },
      series: [
        {
          name: 'Budget (Rp M)',
          type: 'bar',
          data: top.map((a) => Number((a.budget_idr / 1e9).toFixed(2))).reverse(),
          itemStyle: { color: c.grid, borderRadius: [0, 4, 4, 0] },
        },
        {
          name: 'Realization (Rp M)',
          type: 'bar',
          data: top.map((a) => Number((a.realization_idr / 1e9).toFixed(2))).reverse(),
          itemStyle: { color: c.blue, borderRadius: [0, 4, 4, 0] },
        },
      ],
    });
  }

  // 2. Quarterly Spending Trend (Q4 Spike Detection)
  const c2 = initChart('chart-quarter');
  if (c2) {
    c2.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: ['Realization (Rp M)', 'Packages'], textStyle: { color: c.text }, top: 0 },
      grid: { left: 12, right: 16, top: 38, bottom: 12, containLabel: true },
      xAxis: { type: 'category', data: report.quarterly.map((q) => q.quarter), axisLabel: { color: c.text } },
      yAxis: [
        { type: 'value', name: 'Rp M', nameTextStyle: { color: c.muted }, axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
        { type: 'value', name: 'Pkgs', nameTextStyle: { color: c.muted }, axisLabel: { color: c.muted }, splitLine: { show: false } },
      ],
      series: [
        {
          name: 'Realization (Rp M)',
          type: 'bar',
          barMaxWidth: 42,
          data: report.quarterly.map((q) => ({
            value: Number((q.realization_idr / 1e9).toFixed(2)),
            itemStyle: { color: q.quarter === 'Q4' && q.share_pct >= 35 ? c.amber : c.blue, borderRadius: [4, 4, 0, 0] },
          })),
        },
        {
          name: 'Packages',
          type: 'line',
          yAxisIndex: 1,
          smooth: true,
          data: report.quarterly.map((q) => q.packages),
          itemStyle: { color: c.green },
          lineStyle: { width: 2.5 },
        },
      ],
    });
  }

  // 3. Top Vendors by Total Realization
  const c3 = initChart('chart-vendors');
  if (c3) {
    const topV = report.top_vendors.slice(0, 8);
    c3.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 10, right: 18, top: 16, bottom: 10, containLabel: true },
      xAxis: { type: 'value', axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
      yAxis: {
        type: 'category',
        data: topV.map((v) => (v.vendor_name.length > 26 ? `${v.vendor_name.slice(0, 24)}…` : v.vendor_name)).reverse(),
        axisLabel: { color: c.text, fontSize: 11 },
      },
      series: [
        {
          name: 'Realization (Rp M)',
          type: 'bar',
          data: topV
            .map((v, idx) => ({
              value: Number((v.realization_idr / 1e9).toFixed(2)),
              itemStyle: { color: idx === 0 && v.share_pct >= 8 ? c.red : c.green, borderRadius: [0, 4, 4, 0] },
            }))
            .reverse(),
        },
      ],
    });
  }

  // 4. Anomaly Scatter: Budget vs Realization (Rp Jt) + Rp 200 Jt Threshold
  const c4 = initChart('chart-scatter');
  if (c4) {
    const normal = report.scatter_points.filter((p) => !p.flagged).map((p) => [p.budget_m, p.realization_m, p.id, p.primary_rule]);
    const flagged = report.scatter_points.filter((p) => p.flagged).map((p) => [p.budget_m, p.realization_m, p.id, p.primary_rule]);
    c4.setOption({
      tooltip: {
        trigger: 'item',
        formatter: (params: { value: [number, number, string, string] }) => {
          const [b, r, id, rule] = params.value;
          return `<strong>${esc(id)}</strong> (${esc(rule)})<br/>Budget: Rp ${b} Jt<br/>Realization: Rp ${r} Jt`;
        },
      },
      legend: { data: ['Normal Sample', 'Flagged Risk'], textStyle: { color: c.text }, top: 0 },
      grid: { left: 12, right: 18, top: 34, bottom: 26, containLabel: true },
      xAxis: { type: 'value', name: 'Budget (Rp Jt)', nameLocation: 'middle', nameGap: 20, axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
      yAxis: { type: 'value', name: 'Realization (Rp Jt)', axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
      series: [
        {
          name: 'Normal Sample',
          type: 'scatter',
          symbolSize: 7,
          data: normal,
          itemStyle: { color: c.blue, opacity: 0.45 },
        },
        {
          name: 'Flagged Risk',
          type: 'scatter',
          symbolSize: 10,
          data: flagged,
          itemStyle: { color: c.red, opacity: 0.9 },
          markLine: {
            silent: true,
            symbol: 'none',
            lineStyle: { color: c.amber, type: 'dashed' },
            label: { formatter: 'Rp 200 Jt Direct Limit', color: c.amber, position: 'insideEndTop' },
            data: [{ yAxis: 200 }],
          },
        },
      ],
    });
  }
}

function renderAgenciesTable(report: AuditReport) {
  const tbody = document.getElementById('agency-tbody');
  if (!tbody) return;
  tbody.innerHTML = report.agencies
    .map((a) => {
      const cls = a.concentration_level === 'High' ? 'badge-high' : a.concentration_level === 'Moderate' ? 'badge-med' : 'badge-low';
      return `
        <tr>
          <td><strong>${esc(a.agency)}</strong><div class="mono" style="color:var(--muted)">${esc(a.province || '—')}</div></td>
          <td class="mono">${esc(formatIdr(a.budget_idr))}</td>
          <td class="mono">${esc(formatIdr(a.realization_idr))} (${a.absorption_pct}%)</td>
          <td class="mono">${a.package_count} / ${a.vendor_count}</td>
          <td class="mono">${a.hhi}</td>
          <td><span class="badge ${cls}">${esc(a.concentration_level)}</span> ${esc(a.top_vendor)} (${a.top_vendor_share_pct}%)</td>
        </tr>`;
    })
    .join('');
}

function renderFlaggedTable(report: AuditReport) {
  const tbody = document.getElementById('flagged-tbody');
  const countEl = document.getElementById('flagged-count-note');
  if (!tbody) return;

  const q = (document.getElementById('flagged-search') as HTMLInputElement | null)?.value.trim().toLowerCase() || '';
  const ruleFilter = (document.getElementById('flagged-rule') as HTMLSelectElement | null)?.value || '';

  const filtered = report.flagged_packages.filter((p) => {
    if (ruleFilter && !p.rules.includes(ruleFilter)) return false;
    if (!q) return true;
    return `${p.package_id} ${p.agency} ${p.vendor_name} ${p.package_name} ${p.rules.join(' ')} ${p.reasons.join(' ')}`
      .toLowerCase()
      .includes(q);
  });

  if (countEl) countEl.textContent = `Showing ${filtered.length} of ${report.flagged_packages.length} flagged packages`;

  if (!filtered.length) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:24px">No flagged packages match your filter.</td></tr>';
    return;
  }

  tbody.innerHTML = filtered
    .map((p) => {
      const scoreCls = p.risk_score >= 45 ? 'badge-high' : p.risk_score >= 25 ? 'badge-med' : 'badge-low';
      return `
        <tr>
          <td>
            <div class="mono"><strong>${esc(p.package_id)}</strong></div>
            <div class="mono" style="color:var(--muted)">${esc(p.quarter)} · ${esc(p.contract_date)}</div>
          </td>
          <td>
            <strong>${esc(p.package_name || 'Untitled')}</strong>
            <div style="color:var(--muted);font-size:0.78rem">${esc(p.agency)} · ${esc(p.vendor_name)}</div>
          </td>
          <td class="mono">${esc(formatIdr(p.realization_idr))}<div style="color:var(--muted)">${esc(p.procurement_method)}</div></td>
          <td><span class="badge ${scoreCls}">Score ${p.risk_score}</span></td>
          <td>
            <div>${p.rules.map((r) => `<span class="badge badge-high">${esc(r)}</span>`).join('')}</div>
            <ul class="reason-list">${p.reasons.map((rsn) => `<li>${esc(rsn)}</li>`).join('')}</ul>
          </td>
        </tr>`;
    })
    .join('');
}

// Bootstrap
const initialEl = document.getElementById('initial-report');
if (initialEl?.textContent) {
  try {
    const initReport = JSON.parse(initialEl.textContent) as AuditReport;
    renderAll(initReport, 'Default Synthetic Dataset (FY2026 · 590 pkgs)');
  } catch {
    // ignore parse failure
  }
}

document.getElementById('flagged-search')?.addEventListener('input', () => {
  if (currentReport) renderFlaggedTable(currentReport);
});
document.getElementById('flagged-rule')?.addEventListener('change', () => {
  if (currentReport) renderFlaggedTable(currentReport);
});

// Client-side CSV Upload (100% browser local)
const csvInput = document.getElementById('csv-upload') as HTMLInputElement | null;
csvInput?.addEventListener('change', async () => {
  const file = csvInput.files?.[0];
  if (!file) return;
  const text = await file.text();
  const rows = parseProcurementCsv(text);
  if (!rows.length) {
    alert('No valid rows detected. Please ensure the CSV follows the PublicSpend schema (package_id, agency, vendor_name, budget_idr, realization_idr, etc.).');
    return;
  }
  const report = analyzeClientCsv(rows, file.name);
  renderAll(report, `Local CSV: ${file.name} (${rows.length} rows · private in browser)`);
});

// Export Preliminary Audit Memo (.md)
document.getElementById('export-memo-btn')?.addEventListener('click', () => {
  if (!currentReport) return;
  const md = buildMarkdownMemo(currentReport);
  const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'publicspend-preliminary-audit-memo.md';
  a.click();
  URL.revokeObjectURL(url);
});

// Print Working Paper
document.getElementById('print-btn')?.addEventListener('click', () => window.print());

// Theme Toggle
const themeBtn = document.getElementById('theme-btn');
const savedTheme = (() => {
  try {
    return localStorage.getItem('ps-theme');
  } catch {
    return null;
  }
})();
if (savedTheme === 'dark' || savedTheme === 'light') {
  document.documentElement.dataset.theme = savedTheme;
}
const syncThemeBtn = () => {
  if (themeBtn) themeBtn.textContent = document.documentElement.dataset.theme === 'dark' ? '☀️ Light' : '🌙 Dark';
};
syncThemeBtn();
themeBtn?.addEventListener('click', () => {
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = next;
  try {
    localStorage.setItem('ps-theme', next);
  } catch {}
  syncThemeBtn();
  if (currentReport) renderCharts(currentReport);
});

window.addEventListener('resize', () => {
  for (const c of charts) c.resize();
});
