# AI Disclosure — PublicSpend

In line with transparent engineering governance, AI coding assistants were used during the development of PublicSpend as an **engineering accelerator**, while all problem framing, audit rule design, architecture trade-offs, and verification remained under human ownership.

## How AI Was Used
- Accelerating boilerplate scaffolding for the Astro 7 dashboard layout, Apache ECharts configurations, and Python CLI structure.
- Drafting initial documentation structures and unit test fixtures.

## Human Ownership & Verification
- **Domain & Audit Rule Design:** Selection of the 6 audit procedures (absorption variance, duplicate/near-duplicate window, category IQR + Z-score, HHI vendor concentration, Rp 200M direct procurement split-purchase threshold, and data completeness) aligned with Indonesian procurement rules and SPKN audit planning concepts.
- **Architecture & Security Trade-offs:** Decision to keep analytics 100% deterministic (zero LLM hallucination in financial calculations), client-side CSV privacy, zero-dependency Python packaging, and strict CSP edge deployment.
- **Verification:** All analytical rules are validated by automated `pytest` assertions against known planted anomalies and inspected live in production.
