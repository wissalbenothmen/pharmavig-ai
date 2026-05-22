# PharmaVig AI — Design Score Report
**Audit Date:** 2026-05-17
**Screens Reviewed:** 22 screenshots across all major flows
**Auditor:** Senior UI/UX Design Auditor (15 years SaaS experience)

---

## Score Summary

```json
{
  "project": "PharmaVig AI",
  "overall_score": 72,
  "grade": "Moderate",
  "category_scores": {
    "visual_design": {
      "weight": 25,
      "score": 18,
      "max": 25,
      "percentage": 72
    },
    "ux_clarity": {
      "weight": 20,
      "score": 15,
      "max": 20,
      "percentage": 75
    },
    "modern_ui_standards": {
      "weight": 20,
      "score": 14,
      "max": 20,
      "percentage": 70
    },
    "accessibility": {
      "weight": 10,
      "score": 6,
      "max": 10,
      "percentage": 60
    },
    "interaction_design": {
      "weight": 15,
      "score": 11,
      "max": 15,
      "percentage": 73
    },
    "wow_factor": {
      "weight": 10,
      "score": 8,
      "max": 10,
      "percentage": 80
    }
  },
  "verdict": "Moderate — Solid pharma-grade dark UI foundation with good domain intelligence, but hampered by low visual contrast, monotone color palette, sparse whitespace, and missing advanced data visualisation."
}
```

---

## Grade: MODERATE (72/100)

> The UI is professionally intentional and domain-appropriate. It avoids the typical "amateur dark mode" look. However, it sits at the ceiling of Moderate — a few targeted upgrades would push it to Strong. The biggest barrier is a color system that conflates informational states with UI chrome, leaving the eye with nowhere to anchor critical data.

---

## Strengths

### 1. Coherent Dark Theme Execution
The deep navy base (`#0d2035` / `#0f2540` range) combined with teal accent (`#20c997` / `#17a2b8`) is a solid pharma/medtech palette. The login screen is clean, centered, and professional. The card surface layers (`#143250` approx.) provide perceptible depth without garish contrast.

### 2. Domain-Savvy Information Architecture
Navigation covers exactly the right six modules: Dashboard, Cases, Signals, Literature, Analytics, Products. The sidebar is compact and never wastes space. The user context block (name, email, role badge, sign-out) at the bottom-left is an excellent UX decision for compliance-regulated environments.

### 3. Status Badge System is Functional
The pill-shaped badges for case seriousness (serious = red, non-serious = olive-green), status (new = indigo, in review = amber, submitted = teal), and overdue warnings (red with clock icon) give the Cases table a scannable risk hierarchy. This is exactly right for a pharmacovigilance context.

### 4. AI-Powered Feature Surfaces are Visible
The "Auto-Code MedDRA" button on case detail, the confidence score bars with "exact" labels on the Codings tab, and the PRR/ROR signal table with color-coded numeric values all demonstrate real AI capability — not just cosmetic AI branding.

### 5. Success Toast Notifications
Green success toasts appear top-right on every CRUD action (product added, case created, article added). Consistent and well-positioned.

### 6. Cases Table Column Design
Eight columns (Case No., Product, Source, Seriousness, Expectedness, Status, Deadline) fit comfortably without horizontal scrolling. Overdue dates rendered in red with a clock icon creates immediate visual urgency.

### 7. Analytics Page Charts are Relevant
Pie charts for "Cases by Source Type" and "Signal Alerts by Status," a bar chart for "Cases by Status," and a large compliance KPI percentage match what a PV officer needs at a glance.

---

## Weaknesses

### 1. Monochromatic Palette Creates Visual Fatigue
Every surface — sidebar, cards, table rows, modals — lives within a 20-degree blue-teal hue range. There is no warm color used positively (only for warnings). The eye has no resting point and all screens start to look identical after 30 seconds of use. This is the single biggest visual design deficit.

### 2. Excessive Empty Space on Content Pages
Products page (with 4 cards), Signals page (with 4-5 rows), and Case Detail (Overview tab with 4 mini-cards + narrative) all show massive blank canvas below content. This reads as incomplete pages rather than disciplined whitespace. The layout does not scale gracefully with sparse data.

### 3. Case Detail Page is Visually Anemic
The case detail Overview tab has one section header ("Case Narrative"), four small metadata cards, and a single large CTA button, all floating in a near-empty screen. This is a key workflow screen and it looks unfinished. The Codings and Submissions tabs are better but still leave enormous dead space below the table.

### 4. Analytics Charts Are Visually Basic
The pie charts use only two colors (teal and a salmon-red), the bar chart is monochrome teal with no axis labels beyond category names, and there are no tooltips or interactive hover states visible. For a data-intensive compliance platform, this is below expectations. No trend lines, no time-series, no sparklines.

### 5. Modal Design is Functionally Fine but Aesthetically Flat
All modals (Add Product, Create Case, Add Literature Article, Update Signal Status, Create Submission) share the same dark-blue background with no visual distinction from the page canvas beneath the overlay. The backdrop overlay is barely visible. Modal headers are just bold white text — no icon, no accent line, no visual hierarchy separating title from fields.

### 6. Sidebar Active State is Too Subtle in Some Views
On the Products and Literature pages, the active nav item uses a mild teal background highlight. On the Dashboard and Cases pages it's clearer. Inconsistency — some views show a teal left-border, others only a background fill. The Products page sidebar (screenshot 005) shows NO active state at all on some items.

### 7. Typography Scale is Compressed
Page titles (Dashboard "Welcome back, Dr. Chen") use ~28px bold white — fine. But secondary text (card labels, table headers, sidebar items) uses the same font size range (~13-14px) creating a flat typographic hierarchy. No visible use of a third size tier for captions/meta text.

### 8. Pie Chart Color Conflict
In the Analytics page, the "Cases by Source Type" pie chart uses a bright red for "Spontaneous 78%" — the exact same red used for "Serious" case badges. This creates false severity association for a source type that is routine and expected in pharmacovigilance.

### 9. Login Page Has No Brand Gravity
The login page is centered, minimal, and technically correct, but it communicates nothing about the platform's sophistication. No background pattern, no product tagline beyond "Pharmacovigilance Signal Intelligence," no regulatory compliance badges (ICH E2B(R3) badge is tiny and low-contrast at the bottom). A platform of this domain maturity should have a more confident first impression.

### 10. Signals Table Product Name Truncation
In the "signals-compute-and-update" screenshot, the Product column shows "f76708b3..." — a UUID fragment — instead of a product name. This is a data rendering bug but it also surfaces a UX gap: no fallback label/tooltip is shown.

---

## Critical Problems

### CRITICAL-1: Near-Zero Contrast on Sidebar Subtitle Text
The sidebar shows "Signal Intelligence Platform" in a teal-on-dark-navy combination. The contrast ratio appears to be approximately 2.5:1 — far below the WCAG AA minimum of 4.5:1 for normal text. This will fail accessibility audits and is unreadable in low-light conditions.

### CRITICAL-2: Compliance Rate Widget Uses Wrong Warning Color Semantics
The "Submission Compliance Rate" widget at 62.5% is outlined with an amber/orange border and tagged "Warning." The KPI number itself is displayed in bright yellow-amber. However, 62.5% compliance in pharmacovigilance is a genuine regulatory risk — this should be red and labeled "At Risk" or "Non-Compliant." Amber/yellow visually communicates "caution, attention needed" not "regulatory failure." This could cause a PV officer to underestimate urgency.

### CRITICAL-3: No Search Functionality Anywhere Visible
Zero search inputs are shown across all 22 screens. The Cases table has filters (status, source, seriousness) but no free-text search. With potentially hundreds of cases, products, and literature articles, the absence of a global or contextual search is a critical UX gap.

### CRITICAL-4: Case Detail ID is Unreadable at a Glance
Case identifiers like "PV-20260517203840-18907E" are 22 characters long and include a timestamp embedded in the case number. This violates PV best practices (case numbers should be short and memorable) and forces the user to read every character to distinguish between cases. This is not a UI problem alone but it manifests visually as a wall of characters.

### CRITICAL-5: No Pagination Controls Visible
The Cases table displays 14+ rows with no visible pagination, "load more," or scroll indicator. On pages with 22+ cases, it is unclear whether all cases fit or if the list scrolls. No footer row count ("Showing 14 of 22 cases") is present.

---

## Color System Analysis

### Current Color System

| Role | Color | Hex (Approx) | Issues |
|---|---|---|---|
| Background base | Deep navy | `#0d2035` | Good anchor, appropriate for medical |
| Surface / Card | Medium navy | `#143250` | Too close to background — low depth |
| Sidebar active | Teal fill | `#1a4060` | Not distinct enough from inactive |
| Primary action | Teal-green | `#20c997` | Strong — best color in the system |
| Primary CTA hover | Lighter teal | `#26dba8` | Good |
| Accent / link text | Cyan-teal | `#17a2b8` | Overused — also used for metadata text |
| Serious badge | Coral-red | `#e74c3c` | Good for severity |
| Non-serious badge | Olive-green | `#27ae60` | Acceptable |
| Warning / amber | Amber-yellow | `#f39c12` | Semantically ambiguous (see Critical-2) |
| Signal PRR high | Orange-red | `#e74c3c` | Conflicts with seriousness red |
| Success toast | Teal-green | `#20c997` | Good |
| Overdue text | Red | `#e74c3c` | Good — matches urgency |
| Pie chart red | Bright red | `#e74c3c` | Wrong semantic for source type |
| Sidebar text | Light blue-gray | `#8db4d0` | Contrast too low (~2.5:1) |

### Core Problem
The system uses `#e74c3c` (red) for three distinct semantic concepts: serious seriousness, overdue deadlines, and source-type in charts. And `#17a2b8` (cyan) appears as both link/accent color AND metadata label color — destroying hierarchy. The system has 3 real colors doing the work of 8.

---

## Recommended Color System

| Token | Purpose | Recommended Hex | Notes |
|---|---|---|---|
| `--color-bg-base` | Page background | `#0a1929` | Deeper navy, more premium |
| `--color-bg-surface` | Card / panel background | `#0f2540` | Clearer step from base |
| `--color-bg-surface-raised` | Modal / elevated surface | `#163354` | Distinct elevation layer |
| `--color-primary` | CTAs, active states | `#00d4aa` | Brighter, more distinct teal |
| `--color-primary-subtle` | Hover fills, highlights | `#003d30` | Teal background tint |
| `--color-accent` | Links, metadata | `#38bdf8` | Sky blue — distinct from primary |
| `--color-success` | Success states, submitted | `#22c55e` | Clear green |
| `--color-warning` | Caution, in-review | `#f59e0b` | Amber — reserve strictly for caution |
| `--color-danger` | Critical, serious, overdue | `#ef4444` | Reserve strictly for danger |
| `--color-danger-subtle` | Serious badge fill | `#3d1010` | Low-opacity red bg |
| `--color-info` | Non-critical signals, new | `#818cf8` | Indigo — new/neutral state |
| `--color-neutral` | Body text | `#cbd5e1` | Readable on dark bg — ~7:1 ratio |
| `--color-neutral-muted` | Metadata, captions | `#94a3b8` | ~4.8:1 — meets WCAG AA |
| `--color-chart-1` | Chart series 1 | `#00d4aa` | Primary teal |
| `--color-chart-2` | Chart series 2 | `#38bdf8` | Sky blue |
| `--color-chart-3` | Chart series 3 | `#818cf8` | Indigo |
| `--color-chart-4` | Chart series 4 | `#fb923c` | Orange |
| `--color-chart-5` | Chart series 5 | `#f472b6` | Pink |

---

## Priority Fix List

### P0 — Must Fix Before Any Demo or User Testing

- [ ] **Fix sidebar subtitle contrast** — Increase "Signal Intelligence Platform" text to minimum 4.5:1 contrast ratio. Use `#94a3b8` or lighter.
- [ ] **Fix compliance rate warning semantics** — 62.5% compliance must render in red (`#ef4444`) with label "At Risk" not amber "Warning." This is a patient safety signal issue.
- [ ] **Fix UUID truncation in Signals table** — Product column shows "f76708b3..." — display the actual product name or add a tooltip on truncated text.
- [ ] **Add pagination / row count to Cases table** — Show "Displaying X of Y cases" and Previous/Next controls.

### P1 — High Impact Visual Improvements

- [ ] **Deconflict red color usage** — Red (`#ef4444`) must only mean danger/critical. Use `#fb923c` (orange) for PRR signal values that are elevated but not critical. Use distinct chart palette for pie charts.
- [ ] **Add search input to Cases page** — A global search or at minimum a case number/product text search above the filter row.
- [ ] **Fill empty page space on sparse data views** — Signals page and Case Detail overview should show an empty-state illustration or guidance panel when content is minimal, not a blank void.
- [ ] **Improve case detail Overview tab** — Add a structured metadata section, a timeline preview strip, and a status change CTA. The current 4-card + narrative + one button layout reads as a skeleton screen.
- [ ] **Add modal visual distinction** — Give modals a slightly lighter surface background (`#163354`), a 1px teal top accent border, and an icon in the header. The current modals are nearly invisible against the page.

### P2 — UI Polish and Consistency

- [ ] **Standardize sidebar active state** — Ensure every page shows a consistent active indicator (left-border accent + background fill). Products page is missing this.
- [ ] **Expand typography scale** — Introduce a caption/meta size (11-12px, `--color-neutral-muted`) for secondary label text on cards and table cells. Current scale is too flat.
- [ ] **Improve login page brand presence** — Add a subtle background mesh/gradient pattern, make the ICH E2B(R3) compliance badge more prominent, add a brief value proposition line beneath the subtitle.
- [ ] **Add sparklines to Dashboard KPI cards** — The four top-row stat cards (Total Cases, Pending Submissions, Open Signals, Literature Pending) should include a mini 7-day trend line. This transforms raw numbers into actionable trends.
- [ ] **Improve Analytics chart quality** — Add axis labels, grid lines, tooltips on hover, and a distinct color per data series. The current single-teal bar chart is visually primitive for a KPI analytics page.
- [ ] **Add a visual PRR threshold line** — In the Signals table, PRR values above a regulatory threshold (typically 2.0) should show a red background tint on the row. Currently only the PRR number is colored but the row has no visual urgency.

### P3 — WOW Factor Enhancements

- [ ] **Add animated confidence bars in Codings tab** — The 100% confidence progress bars on MedDRA coding should animate in on page load. Currently they appear as static green bars.
- [ ] **Add a compliance trend sparkline to the SLA/Dashboard** — Show 30-day compliance rate trend, not just the current value.
- [ ] **Add a global notification bell** — A bell icon in the top-right of the sidebar or header showing unread signal alerts and overdue case counts.
- [ ] **Add keyboard shortcut indicators** — For power users (PV officers process hundreds of cases), show keyboard shortcuts on quick action items (e.g., "N — New Case").

---

## WOW Effect Upgrade Path

### Stage 1: Visual Foundation (1-2 days)
Implement the recommended color token system. Fix contrast failures. Deconflict the red semantic. Expand typography scale. These changes alone will lift the score from 72 to approximately 78.

### Stage 2: Data Density (2-3 days)
Add sparkline trend indicators to Dashboard KPI cards. Add pagination and row-count to all tables. Add global search. Implement proper empty states with illustrated guidance. Expected score lift: 78 to 83.

### Stage 3: Chart Upgrade (2-3 days)
Replace basic pie/bar charts with interactive charts (Recharts or Nivo) featuring hover tooltips, multi-series color coding, time-series compliance trend charts, and animated entry. Add a PRR heatmap row coloring to the Signals table. Expected score lift: 83 to 87.

### Stage 4: AI Storytelling (1-2 days)
The Auto-Code MedDRA feature and signal detection are genuine differentiators but they are buried. Add an "AI Activity" panel on the Dashboard showing recent auto-coding events, signal detections, and literature relevance scores. Add animated confidence bars. Display AI reasoning snippets inline. Expected score lift: 87 to 92 (Elite territory).

### Stage 5: Polish and Microinteractions (1-2 days)
Add sidebar collapse/expand, page transition animations, skeleton loading states, row hover highlight on tables, modal entrance animations, and a mobile-responsive layout for the login screen at minimum. Final expected score: 90-94 (Elite).

---

## Final Verdict

**PharmaVig AI earns a 72/100 (Moderate).** It is a serious, domain-aware pharmacovigilance platform with a professionally executed dark theme, a strong AI feature set, and a logical information architecture. It is not embarrassing to show to a pharmaceutical compliance audience today.

However, it falls short of Elite because it fails the core test: **a PV officer seeing the Compliance Rate widget at 62.5% in amber may not feel the urgency they should feel.** In a regulatory context, color semantics are not aesthetic preference — they are patient safety signals. The color system must be rebuilt with strict semantic separation between warning and danger states.

The path to a 90+ score is well-defined, achievable in under two weeks of focused UI work, and the underlying domain logic and AI features are already strong enough to carry an Elite-grade interface.
