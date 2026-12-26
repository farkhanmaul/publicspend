import fs from 'node:fs';
import path from 'node:path';

const distDir = path.resolve('dist');
const required = [
  'index.html',
  '404.html',
  '_headers',
  'robots.txt',
  'sitemap-index.xml',
  'favicon.svg',
  'data/publicspend_synthetic_2026.csv',
  'data/publicspend_summary.json',
];

let errors = 0;
for (const rel of required) {
  if (!fs.existsSync(path.join(distDir, rel))) {
    console.error('MISSING:', rel);
    errors++;
  }
}

const html = fs.readFileSync(path.join(distDir, 'index.html'), 'utf8');
if (!html.includes('PublicSpend') || !html.includes('application/ld+json')) {
  console.error('index.html missing core content or JSON-LD');
  errors++;
}

// Verify zero leaked secrets in dist/
function walk(dir) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}
for (const f of walk(distDir)) {
  const txt = fs.readFileSync(f, 'utf8');
  if (/pypi-AgEI|hf_[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{20,}|sk-or-v1-/.test(txt)) {
    console.error('SECRET LEAK DETECTED in', f);
    errors++;
  }
}

if (errors > 0) process.exit(1);
console.log('PublicSpend web verification passed!');
