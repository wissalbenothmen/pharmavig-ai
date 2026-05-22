# PharmaVig AI — Visual Audit Report

> Auditor: Senior UI/UX + AI Product + Branding specialist
> Screenshots analyzed: 22
> Date: 17 May 2026
> Scope: Full visual, functional, AI experience, branding, and data quality audit

---

## Executive Summary

| Dimension | Score /10 |
|---|---|
| Visual Design & Consistency | 6.5 |
| AI Experience Quality | 5.0 |
| Branding & Naming | 7.0 |
| Data Quality & Realism | 6.0 |
| Functionality & UX Logic | 5.5 |
| Feedback & Responsiveness | 4.0 |
| Accessibility | 4.5 |
| WOW Effect | 3.5 |
| **Overall** | **5.25** |

**First Impression:** The platform presents a coherent dark-teal color system and a clear regulatory-grade domain identity. On first glance it reads as a legitimate pharmacovigilance tool. However, within seconds the cracks appear: the greeting breaks immediately ("Welcome back, Dr." — no last name ever renders), the compliance rate sits at a crisis-level 37.5% with zero urgency treatment, the AI automation badge is barely visible, and the dashboard is depressingly sparse for a tool that claims "Signal Intelligence."

**Professionalism Level:** Mid-tier SaaS prototype. The design language is cleaner than most demos but falls far short of what a regulated-industry buyer (Novartis, Roche, a CRO) would accept. The regulatory vocabulary is correct (ICH E2B(R3), MedDRA, PRR/ROR, ICSR) which is a meaningful strength, but the execution leaves critical compliance workflows half-built.

**Strengths:**
- Consistent dark-teal color palette with teal/cyan accent, clean hierarchy.
- Correct pharmacovigilance terminology and workflow logic (cases, signals, literature screening, submissions).
- MedDRA auto-coding with verbatim, PT code, PT text, HLT, SOC, confidence score — this is genuinely impressive domain coverage.
- PRR/ROR signal metrics shown in the table — correct formula choices for disproportionality analysis.
- Literature relevance scoring visible per article — good AI signal.
- ICH E2B(R3) compliance claim visible on login.

**Weaknesses:**
- No success/error toasts visible anywhere after form submissions.
- AI output has zero explainability — confidence is "100%" on all MedDRA codings, which is both unrealistic and unexplained.
- 37.5% compliance rate shown with no urgency, no alert, no action trigger.
- Product column in Signals table shows truncated UUIDs ("f76708b3...") instead of product names — this is a critical display bug.
- Dashboard shows duplicate screenshots (003 and 004 are identical; 019 and 020 appear near-identical).
- No toast, banner, or confirmation anywhere after successful creation of products, cases, or articles.
- "Welcome back, Dr." — first name never appears. Incomplete personalization.
- Literature article form exposes raw "Relevance Score (0-1)" field to the user — this is a developer field, not a user-facing field.
- Signal status update modal is extremely bare: single dropdown, no context, no impact description.
- "SLA Dashboard" (screenshot 020) is identical to the regular dashboard — there appears to be no dedicated SLA view.

---

## Forbidden Content Detection

No references to extremist organizations, terrorism, hate groups, or political extremism detected across all 22 screenshots. **CLEAN.**

---

## Critical Issues

**Issue 1**
**Severity:** CRITICAL
**Problem:** Product column in the Safety Signals table (screenshots 012, 013) displays truncated UUID strings ("f76708b3...") instead of human-readable product names.
**Why it matters:** A pharmacovigilance officer cannot assess a signal without knowing which product it belongs to. This is a fundamental data display failure in a safety-critical context. Regulatory auditors would flag this immediately.
**Recommended fix:** Join the signal record to the product table and display the product commercial name + INN (e.g., "Nexarelin 25mg / Nexarelinide Phosphate"). The UUID should be stored internally and never surfaced in any table column.
**Expected impact:** Eliminates confusion, makes the signals page actually usable.

**Issue 2**
**Severity:** CRITICAL
**Problem:** Submission Compliance Rate of 37.5% is displayed with zero urgency. The metric is shown in teal on a neutral card with a progress bar that looks nearly identical to a healthy state. There is no red alert, no banner, no push notification, no escalation path.
**Why it matters:** In pharmacovigilance, missing expedited 15-day reporting deadlines is a regulatory violation. A 37.5% compliance rate means 62.5% of submissions are failing their deadlines — this is a catastrophic compliance failure. The UI treats it like a mildly interesting KPI. This would cause a regulated pharmaceutical company to reject the tool outright.
**Recommended fix:** Any compliance rate below 80% must trigger a red banner at the top of the dashboard. Below 50% must block the dashboard with a mandatory "Critical Compliance Alert" modal requiring acknowledgment. The progress bar must use color-coded thresholds: green (>90%), amber (70–90%), red (<70%).
**Expected impact:** Transforms the tool from a passive display to an active compliance management system.

**Issue 3**
**Severity:** CRITICAL
**Problem:** "Welcome back, Dr." — no last name ever renders. The user profile shows "Dr. Sarah Chen" in the sidebar but the greeting is permanently incomplete.
**Why it matters:** In a regulated-industry tool where every action is audit-trailed and tied to a named officer, displaying an incomplete name greeting destroys trust. It signals that the personalization system is broken or the user data model is incomplete.
**Recommended fix:** Render "Welcome back, Dr. Chen" or "Welcome back, Dr. Sarah Chen" using the authenticated user's profile data. Test with users whose names contain special characters or non-Latin scripts.
**Expected impact:** Immediately improves perceived professionalism and trust.

**Issue 4**
**Severity:** CRITICAL
**Problem:** No toast notifications, success banners, or error messages visible after any CRUD operation across all 22 screenshots. After creating a product (screenshot 007), creating a case (screenshot 010), adding a literature article (screenshot 016), or updating a signal status — the user receives zero visual confirmation.
**Why it matters:** In safety-critical software, users must know whether their action was recorded. A missing confirmation after creating an ICSR (Individual Case Safety Report) could lead to duplicate entries or missed filings if the user assumes failure and retries.
**Recommended fix:** Implement toast notifications for every create/update/delete action. Use green for success ("Case PV-20260517... created"), amber for warnings, red for errors. Make them persistent for destructive actions, auto-dismiss for non-critical ones.
**Expected impact:** Core usability fix. Eliminates uncertainty across all workflows.

---

## AI Experience Problems

**Issue 5**
**Severity:** HIGH
**Problem:** MedDRA auto-coding (screenshot 021) shows 100% confidence for all three codings (nausea, headache, dizziness). This is statistically implausible and pedagogically misleading. No real NLP/NER system achieves 100% confidence on open-ended clinical narratives.
**Why it matters:** Pharmacovigilance coders and medical officers use confidence scores to prioritize manual review. If every score is 100%, the score conveys zero information and will be immediately dismissed as fabricated. It also creates regulatory risk if the system's confidence claims are tested against actual accuracy.
**Recommended fix:** Show realistic confidence distributions: exact matches at 95–99%, partial matches at 60–85%, inferred terms at 40–70%. Add a confidence threshold filter. Show what AI model/version was used and its documented accuracy statistics.
**Expected impact:** Makes AI output credible and actionable.

**Issue 6**
**Severity:** HIGH
**Problem:** Auto-Code MedDRA button (screenshot 011) sits alone at the bottom of the Overview tab with no explanation, no loading state description, no result preview, and no "what happens next" context.
**Why it matters:** PV officers unfamiliar with the system will hesitate to click an unexplained AI action button on a regulatory case. The absence of any UI explanation ("AI will analyze the narrative and suggest MedDRA preferred terms for your review") violates informed consent for AI-assisted decisions.
**Recommended fix:** Add a tooltip or inline description. Show a preview of what will be coded before committing. After auto-coding, show a "Review and Confirm" state before the codings are saved. Allow individual coding rejection/override directly from the result table.
**Expected impact:** Increases AI feature adoption and meets regulatory explainability requirements.

**Issue 7**
**Severity:** HIGH
**Problem:** The "Coder" column in the Codings tab (screenshot 021) shows "exact" as the coder identifier. This should distinguish between AI-generated codings and human codings. If "exact" means match type, it is misplaced in a "CODER" column.
**Why it matters:** Regulatory submissions require an audit trail of who or what performed each coding action. Mixing match-type information with coder attribution in the same column is both logically wrong and compliance-risky.
**Recommended fix:** Separate "Match Type" (exact, partial, inferred) and "Coder" (AI: PharmaVig v2.1, or human: Dr. Sarah Chen) into two distinct columns. Add a timestamp per coding action.
**Expected impact:** Fixes audit trail accuracy and column semantics.

**Issue 8**
**Severity:** HIGH
**Problem:** The Safety Signals page (screenshot 012) has duplicate signal rows — Nausea (PRR 7.50, 5 cases) and Headache (PRR 4.50, 3 cases) appear twice each, with different statuses. There is no explanation for why duplicates exist.
**Why it matters:** Duplicate signal records with different statuses create serious regulatory confusion. A PV officer cannot tell which record is the authoritative one. This may indicate a race condition in the compute metrics function, or a seeding/data generation bug.
**Recommended fix:** Deduplicate signals at the data layer. If historical versions of a signal need to be shown, implement a proper version history sub-view. The primary table should show one current record per product-PT term combination.
**Expected impact:** Eliminates confusion about signal authority and state.

**Issue 9**
**Severity:** MEDIUM
**Problem:** Signal "Compute Metrics" button (screenshot 012) has no loading indicator, no result confirmation, and no explanation of what the computation produces or how long it takes.
**Why it matters:** PRR/ROR computation can take significant time with large datasets. Clicking a button with no feedback loop leads to duplicate clicks, confusion, and distrust.
**Recommended fix:** Show a spinner on the button during computation. On completion, show a toast: "Signal metrics recomputed for 5 products — 4 signals detected." Explain the computation method (PRR threshold > 2 with N cases > 3) in a tooltip.
**Expected impact:** Makes the most important AI computation action trustworthy and understandable.

**Issue 10**
**Severity:** MEDIUM
**Problem:** Literature relevance scores are shown as percentages (71%, 87%, 94%, 98%) but the Add Article form asks the user to manually input a "Relevance Score (0-1)". This means the user is computing their own relevance score — defeating the purpose of an AI screening tool.
**Why it matters:** Literature monitoring in pharmacovigilance is supposed to be automated (FDA/EMA guidance). If users must manually assign relevance scores, this is not AI screening — it is a glorified spreadsheet with a modal.
**Recommended fix:** Remove the manual relevance score field from the Add Article form. Auto-compute relevance via NLP comparison of the abstract against the product's MedDRA-coded adverse event profile. Show the computed score as read-only with an explainability chip ("high relevance: 3 matching AE terms detected").
**Expected impact:** Converts a paper process into actual AI automation.

---

## Voice UX Problems

No voice interface, voice input, or speech-related features were detected in any of the 22 screenshots. This is expected for a pharmacovigilance platform. No voice UX issues to report. However, the absence of any keyboard shortcut affordances or command palette (especially for power users who manage hundreds of cases daily) is noted under Accessibility.

---

## Feedback & Responsiveness Problems

**Issue 11**
**Severity:** HIGH
**Problem:** Zero visual feedback mechanism exists across the entire application. After form submission in every modal (Add Product, Create Case, Add Article, Update Signal Status, Create Submission), the modal closes and the list updates silently. No toast, no banner, no snackbar, no confirmation dialog.
**Why it matters:** Users cannot tell if their action succeeded or failed. In a compliance-critical system, this is a fundamental safety issue — not just a UX issue.
**Recommended fix:** Implement a global toast system (top-right, z-index above all content). Green for success, red for errors, amber for warnings. Success toasts auto-dismiss after 4 seconds; error toasts require manual dismissal. All toasts must include the entity ID/name that was affected.
**Expected impact:** Resolves one of the most damaging UX deficiencies in the entire product.

**Issue 12**
**Severity:** HIGH
**Problem:** The Submission Compliance Rate progress bar (screenshots 003, 004, 019, 020) represents 37.5% but uses the same teal color as healthy states elsewhere. The bar appears disproportionately short but is not visually alarming.
**Why it matters:** Color-blind and color-normal users alike expect a progress bar below 50% in a compliance context to be red. The current neutral color is actively dangerous — it normalizes a crisis.
**Recommended fix:** Apply conditional color logic: teal/green for >85%, amber for 60–85%, red for <60%. Add a red warning icon next to the percentage when below threshold. Add a "View overdue cases" link directly on the card.
**Expected impact:** Makes compliance state immediately scannable without reading numbers.

**Issue 13**
**Severity:** MEDIUM
**Problem:** The Update Signal Status modal (screenshot 013) provides a dropdown pre-set to "open" with zero additional context — no impact description, no "what changes when I set this to validated" explanation, no audit note field.
**Why it matters:** Changing signal status from "open" to "validated" or "closed" is a significant regulatory action. In ICH E2(R1) guidance, signal management requires documented rationale for status changes.
**Recommended fix:** Add a mandatory "Rationale / Notes" text area to the status update modal. Show the current status vs. new status clearly ("Changing from: Under Review → Validated"). Require a minimum 20-character rationale for non-trivial status changes.
**Expected impact:** Adds regulatory compliance depth and creates a proper audit trail.

---

## High Priority Improvements

**Issue 14**
**Severity:** HIGH
**Problem:** The Cases table (screenshots 008, 010) has no search bar. With 15–16 cases visible, searching by case number, product, or adverse event is already necessary. At scale (hundreds of cases), this table is completely unusable.
**Why it matters:** PV officers need to quickly locate specific cases by patient ID, case number, or AE term. The three filter dropdowns (Status, Source, Seriousness) are necessary but not sufficient.
**Recommended fix:** Add a full-text search bar at the top of the cases table. Enable search across case number, product name, narrative keyword, and reporter name. Implement debounced search with result count ("14 of 16 cases match").
**Expected impact:** Essential for real-world daily use.

**Issue 15**
**Severity:** HIGH
**Problem:** The Case Detail page (screenshot 011) is nearly empty below the narrative. It has Seriousness, Expectedness, Reporting Category, and Received date — but is missing: patient demographics, reporter information, suspect drug dose/duration/route, concomitant medications list, outcome, rechallenge/dechallenge data.
**Why it matters:** An ICSR without patient demographics, reporter details, and suspect drug information cannot be submitted to any regulatory agency. The current detail view shows a fraction of what ICH E2B(R3) requires.
**Recommended fix:** Add collapsible sections for: Patient Information (age, sex, weight, DOB), Reporter (name, type, country), Suspect Drug (dose, route, start/end dates), Concomitant Medications, Outcome, and Regulatory Agency metadata. Each section should be AI-pre-filled from the narrative where possible.
**Expected impact:** Transforms the case detail from a proof-of-concept into a functional ICSR workbench.

**Issue 16**
**Severity:** HIGH
**Problem:** Products page (screenshots 005, 007) uses a card layout with no pagination, no sorting, no search, no filter. At 5 products it looks acceptable. At 50+ products this breaks entirely.
**Why it matters:** A pharmaceutical company under PV typically monitors dozens to hundreds of products. The card grid layout without any organizational affordance is a scalability failure.
**Recommended fix:** Add search by product name or INN. Add sort by name/auth number/date added. Add a list/grid toggle. Add a product status filter (Active/Suspended/Withdrawn). Consider a table view as the default for dense product portfolios.
**Expected impact:** Makes the product management section production-ready.

**Issue 17**
**Severity:** HIGH
**Problem:** The "SmPC Events (JSON)" field in the Add Product modal (screenshot 006) directly exposes JSON format to the user ("["nausea","headache"]"). This is a developer implementation detail leaked into the UI.
**Why it matters:** Medical officers and PV scientists are not developers. Requiring them to format adverse events as a JSON array is a UX failure that would cause immediate rejection by regulated-industry buyers.
**Recommended fix:** Replace the JSON field with a tag-based multi-select input. Show a search-enabled dropdown of MedDRA preferred terms. Selected terms render as removable chips. The UI layer serializes to JSON internally.
**Expected impact:** Makes product creation accessible to non-technical PV staff.

**Issue 18**
**Severity:** HIGH
**Problem:** The Submissions tab (screenshot 022) appears to create submissions with just "Submission Type" (e2b_xml) and "Jurisdiction" (FDA). There is no indication of what data is included in the submission, no preview, no validation check, no estimated file size, and no delivery method.
**Why it matters:** E2B XML submissions to the FDA/EMA are standardized regulatory filings. Creating one with two dropdowns and a "Create" button, with no validation or preview, is dangerously superficial.
**Recommended fix:** Add a pre-submission validation checklist that verifies all required E2B(R3) fields are populated before allowing submission creation. Show a read-only XML preview. Add delivery method (Gateway, eMDR, manual upload). Show submission deadline prominently based on case seriousness.
**Expected impact:** Moves the submission feature from decorative to functional.

---

## Medium Priority Improvements

**Issue 19**
**Severity:** MEDIUM
**Problem:** The Login page (screenshots 001, 002) shows "officer@pharmaco.com" as placeholder text in the email field. This is a generic demo placeholder, not aligned with the product identity.
**Why it matters:** Minor but unprofessional. The placeholder should use the product's own email domain (e.g., "dr.chen@pharmavigai.com") or a descriptive label like "Your institutional email address."
**Recommended fix:** Update placeholder to "your.name@institution.com". Remove any references to external fictional organizations in UI copy.
**Expected impact:** Small branding polish.

**Issue 20**
**Severity:** MEDIUM
**Problem:** The Dashboard "Cases by Status" widget (screenshot 003) shows counts as a plain list: "In Review: 2, New: 11, Submitted: 2." No visualization — no mini bar chart, no sparkline, no donut chart. The "Analytics" page duplicates the same data with a bar chart.
**Why it matters:** Dashboard-level status widgets exist for at-a-glance scanning. A plain text list requires cognitive effort to compare proportions. The chart exists on Analytics but is buried one click deeper.
**Recommended fix:** Replace the plain list on the Dashboard widget with a horizontal mini bar chart or segmented progress bars with color coding per status. Keep the counts but make proportions visually scannable.
**Expected impact:** Improves dashboard scanning speed.

**Issue 21**
**Severity:** MEDIUM
**Problem:** The Literature Monitoring page (screenshot 014) shows articles without a published date, author list, or DOI/URL. The PMID is shown but not hyperlinked to PubMed.
**Why it matters:** Literature review requires traceability. PV officers need to open the original article. PMIDs should be links. Missing dates make it impossible to sort by recency.
**Recommended fix:** Make every PMID a clickable external link to https://pubmed.ncbi.nlm.nih.gov/{PMID}/. Add published date and first author display. Add sort by relevance, date, and status.
**Expected impact:** Makes literature monitoring actually usable for real literature review work.

**Issue 22**
**Severity:** MEDIUM
**Problem:** The Analytics page "Cases by Source Type" pie chart (screenshot 017) labels show lowercase source names with percentage signs ("spontaneous 75%", "social media 6%", "ehr 6%"). "Ehr" should be "EHR" — it is an acronym. "social media" and "literature" should be title-cased.
**Why it matters:** Inconsistent casing in data labels signals low quality control and will be noticed by any regulated-industry professional.
**Recommended fix:** Normalize all display labels: "Spontaneous", "Social Media", "EHR", "Literature", "Clinical Trial". Apply consistent title case everywhere labels appear (also in the Cases by Source dashboard widget where "Ehr" appears).
**Expected impact:** Eliminates obvious quality signal issues.

**Issue 23**
**Severity:** MEDIUM
**Problem:** The "Signal Alerts by Status" pie chart on the Analytics page (screenshot 017) has no data labels visible on the chart segments. The legend shows "open", "under review", "validated" but there are no percentages, no counts, and the pie chart segment sizes do not have hover tooltips visible.
**Why it matters:** A chart with a legend but no numbers is decorative, not analytical.
**Recommended fix:** Add data labels showing both count and percentage on each pie segment. Add hover tooltips. Add an option to switch to a donut chart with total count in the center.
**Expected impact:** Makes the signal status chart actually informative.

**Issue 24**
**Severity:** MEDIUM
**Problem:** Screenshots 003 and 004 are identical (both labeled "dashboard" and "dashboard-analytics-widgets") and screenshots 019 and 020 are near-identical ("dashboard-final-state" and "sla-dashboard"). There is no visible SLA dashboard differentiated from the regular dashboard.
**Why it matters:** If there is an SLA dashboard feature, it is not visually distinguishable from the regular dashboard — which means either the feature is not built or it is not reachable through the UI.
**Recommended fix:** Build a dedicated SLA Dashboard tab or sub-page showing: overdue cases with countdown timers, cases approaching deadline in the next 24/48/72 hours, historical SLA compliance trend chart, per-product SLA compliance breakdown.
**Expected impact:** Creates a genuine compliance monitoring workflow.

**Issue 25**
**Severity:** MEDIUM
**Problem:** The Cases table deadline column (screenshot 008) shows dates but no visual urgency differentiation. Cases with deadline "01/06/2026" (15 days away for a serious case) look identical to cases with deadline "15/08/2026" (90 days away).
**Why it matters:** PV officers must prioritize expedited cases (15-day reports). The deadline column needs urgency indicators.
**Recommended fix:** Color-code deadline dates: red + clock icon for overdue, orange for within 5 days, yellow for within 15 days, neutral for >15 days. Add a sortable deadline column with ascending sort as default.
**Expected impact:** Immediately improves case prioritization.

---

## Low Priority Improvements

**Issue 26**
**Severity:** LOW
**Problem:** The sidebar navigation (all screenshots) has no badge/notification count on any nav item. Literature shows 4–5 pending articles, Signals shows open items — but none are reflected in the nav.
**Recommended fix:** Add numeric badge counts on "Cases" (new cases count), "Signals" (open signals count), "Literature" (pending review count). Remove badge when count reaches 0.
**Expected impact:** Enables at-a-glance workload awareness from any page.

**Issue 27**
**Severity:** LOW
**Problem:** The "pv officer" role badge in the sidebar (all authenticated screenshots) is lowercased. It reads "pv officer" in a small pill badge. In regulated industry, role labels carry governance weight.
**Recommended fix:** Title-case to "PV Officer" and consider adding the role to the user's display in page-level audit trails.
**Expected impact:** Minor polish but matters for enterprise impressiveness.

**Issue 28**
**Severity:** LOW
**Problem:** The Sign Out button in the sidebar sits at the bottom left with a right-arrow icon. The icon semantics suggest "navigate forward" rather than "exit the session."
**Recommended fix:** Use a door/exit icon or a power icon for Sign Out. Alternatively, use a left-arrow with "Sign Out" text to indicate leaving the system.
**Expected impact:** Minor clarity improvement.

**Issue 29**
**Severity:** LOW
**Problem:** The Case Detail page tab "Timeline" (screenshot 011) is visible but never shown in any screenshot. This is either not implemented or was excluded from the audit demo.
**Recommended fix:** Implement and demonstrate the Timeline tab showing a chronological audit trail: case received, MedDRA coded, submission created, signal linked, status changes — with user attribution and timestamps.
**Expected impact:** Adds regulatory audit trail transparency.

---

## WOW Effect Upgrades

The platform currently has zero WOW moments. Every interaction is utilitarian at best. Here is what would make this stand out in a competitive RFP demo against Veeva Vault Safety or Arisglobal AWaRe:

**WOW Upgrade 1: Live Signal Heatmap**
Replace the plain text "Cases by Source" dashboard widget with a real-time animated heatmap showing adverse event frequency by MedDRA SOC. As cases arrive, the heatmap updates. Color intensity maps to case count. Hovering reveals PT-level breakdown. This is the single most visually impressive thing a PV platform can show a regulatory affairs director.

**WOW Upgrade 2: AI Narrative Autofill**
When a user clicks "Create New Case" and selects a product, the form should offer a microphone icon or a paste-from-report option. Pasting a raw CIOMS I form or a patient narrative triggers NLP extraction that pre-fills Seriousness, Source, Expectedness, and the full narrative field. The user reviews and corrects. This demonstrates real AI value in under 10 seconds.

**WOW Upgrade 3: Signal Timeline with Trend Lines**
The Safety Signals page should show a time-series chart below the table: PRR trend over the last 6 months per signal. A rising PRR line with a threshold marker (PRR=2 dotted line) instantly communicates whether a signal is intensifying or resolving. This is what regulatory medical officers actually use to make label change decisions.

**WOW Upgrade 4: Animated Compliance Gauge**
Replace the static progress bar for Submission Compliance Rate with an animated radial gauge dial — like a speedometer. Red zone below 70%, green above 90%. Add a comparison to previous period ("Down 12.5% from last month"). Make the number animate when the dashboard loads.

**WOW Upgrade 5: AI Summary Panel on Case Detail**
Below the Case Narrative, add an AI Summary section that auto-generates: "This is an expedited serious unexpected case involving a 74F patient on Nexarelin 25mg reporting CNS and GI adverse events. 3 MedDRA PTs coded. Signal contribution: +1 case to Nausea PRR signal. Recommended action: Submit E2B(R3) to EMA within 15 days (deadline: 01/06/2026)." This one panel communicates more value than the entire current case detail page.

---

## AI UX Improvements

**Issue 30:** Replace all hardcoded 100% confidence scores with realistic distributions based on verbatim-PT similarity scoring. Display confidence as a visual progress bar, not just a percentage.

**Issue 31:** Add AI explainability chips on the MedDRA codings table. For each coding, show a tooltip: "Matched because: 'nausea' appears verbatim in narrative. MedDRA PT 10028813 is a direct string match with NER confidence 0.97."

**Issue 32:** Add a "Review All AI Suggestions" workflow for new cases — a step-by-step wizard that shows each AI-suggested MedDRA term with Accept/Reject/Modify buttons. This creates a proper human-in-the-loop AI review flow required for GVP Module VI compliance.

**Issue 33:** The literature relevance score should be explained: why is PMID 38003456 scored at 98%? Add a "Why this score?" chip that expands to show: "3 matching adverse event terms (nausea, headache, immunomodulatory), 1 matching product class (immunomodulators), publication in tier-1 pharmacoepidemiology journal."

**Issue 34:** Signal duplicate detection is broken or absent — four signal rows for the same two PT terms (Nausea, Headache) across two products with inconsistent PRR values suggests the compute metrics function may not be deduplicated. Add a deduplication pass and a "Signal History" view for tracking metric evolution.

---

## UI/UX Redesign Suggestions

**Suggestion 1: Unified Work Queue as Default Landing**
Replace the current static dashboard as the post-login landing with a priority-ordered work queue showing: overdue submissions, open signals requiring action, literature pending review, cases awaiting MedDRA coding. This is how actual PV officers start their day — not by looking at aggregate counts.

**Suggestion 2: Case Detail as Full-Page Workbench**
The Case Detail page should be a full-page split-pane workbench — left side: case narrative and structured fields; right side: AI coding suggestions, signal links, regulatory deadline tracker, and submission history. The current tabbed layout forces excessive clicking and loses context.

**Suggestion 3: Signals Page Data Table Enhancement**
The signals table needs: sortable columns (click header to sort by PRR, ROR, N Cases), inline sparkline showing PRR trend over time, signal strength indicator (low/medium/high based on PRR threshold), and a detail drawer that expands a signal row to show all linked cases without navigation.

**Suggestion 4: Literature Card Redesign**
Literature cards should show: abstract excerpt (first 150 characters), relevance score as a color-coded badge (not plain text), matched AE terms highlighted, and a "Assign to Case" action button. Currently, clicking a literature card does nothing — this is dead interaction space.

**Suggestion 5: Product Card Redesign**
Product cards (screenshots 005, 007) are bare. Add to each card: active case count, open signal count, last case received date, compliance rate per product. A product with 8 active cases and a PRR signal should look visually different from one with 0 cases.

---

## Branding & Naming Fixes

**Issue 35:**
**Severity:** LOW
**Problem:** "PharmaVig AI" is a generic, descriptive compound name. While functional, it competes poorly against established brands (Veeva, Arisglobal, Oracle Argus). The "AI" suffix is becoming a commodity marketing term.
**Recommended fix:** Consider repositioning to a more distinctive identity — e.g., "VigilanceIQ", "SafetyPulse", "SignalCore", or keeping "PharmaVig" but dropping the "AI" suffix (the AI is table stakes, not a differentiator at this point).
**Expected impact:** Branding differentiation in a competitive regulated-industry market.

**Issue 36:**
**Severity:** LOW
**Problem:** The sidebar subtitle "Pharmacovigilance" is grammatically incomplete as a subtitle. Compare to the login page which correctly says "Pharmacovigilance Signal Intelligence."
**Recommended fix:** Update sidebar subtitle to "Pharmacovigilance Signal Intelligence" or "Signal Intelligence Platform" for consistency.
**Expected impact:** Brand voice consistency.

**Issue 37:**
**Severity:** MEDIUM
**Problem:** "EHR" is displayed as "Ehr" throughout the application (cases table Source column, analytics pie chart, dashboard widget). This is incorrect casing for a well-known medical acronym.
**Recommended fix:** Global search-and-replace "Ehr" → "EHR" in all UI display text.
**Expected impact:** Eliminates an obvious quality signal that trained medical users would notice immediately.

---

## Potential Broken Functionalities

**Issue 38:** The "Timeline" tab on Case Detail (screenshot 011) is never shown populated. Likely not implemented or empty for all cases.

**Issue 39:** The "SLA Dashboard" (screenshot 020) appears to be the same page as the regular dashboard — either the SLA sub-view is not built or the navigation to it is broken.

**Issue 40:** Literature articles have "Mark ICSR" and "Irrelevant" action buttons, but no demonstration of what happens after clicking "Mark ICSR" — does it create a case? Does it link to an existing case? The workflow is undefined in the UI.

**Issue 41:** The Submissions tab (screenshot 022) shows a "Create Submission" modal but no created submissions in the table — either the create action failed silently or the table was not refreshed after creation (confirming the missing feedback system).

**Issue 42:** The signal "Compute Metrics" button (screenshot 012) appears to have added new rows with different PRR values in screenshot 013 (PRR 3.86 appears for Headache where previously only 4.50 existed). This suggests the computation appends new records rather than updating existing ones — a data logic bug.

**Issue 43:** The Create Case form (screenshot 009) has no "Patient Information" section. If the case is created without patient data (age, sex) it cannot be a valid ICSR under ICH E2B(R3). The saved case would fail regulatory validation on submission.

---

## Data Quality Problems

**Issue 44:**
**Severity:** HIGH
**Problem:** PRR values for the same signal (Headache, PT 10019211) differ across screenshots: PRR 4.50 in screenshot 012, PRR 3.86 in screenshot 013. This inconsistency within the same session suggests the compute function changes values unpredictably.
**Why it matters:** PRR thresholds (typically PRR ≥ 2 with chi-squared significance) are the regulatory basis for signal validation decisions. Fluctuating PRR values with no explanation invalidate the statistical basis of the entire signals module.
**Recommended fix:** Version PRR computations with timestamp and computation parameters. Show which dataset snapshot each PRR was computed on. Make PRR recalculation an explicit action with audit logging.

**Issue 45:**
**Severity:** MEDIUM
**Problem:** "Ehr" as a source type should be "EHR" (Electronic Health Record). This is a data quality issue at the enumeration level — the backend is storing the wrong casing.
**Recommended fix:** Normalize the source type enum to: "spontaneous", "clinical_trial", "ehr", "literature", "social_media" at backend. Map to display values: "Spontaneous", "Clinical Trial", "EHR", "Literature", "Social Media" in the frontend display layer.

**Issue 46:**
**Severity:** MEDIUM
**Problem:** All 5 products in the system share the same Sponsor ("NovaPharma Inc."). While this may reflect the demo dataset, a multi-tenant PV platform should support products from different sponsors per organization. The lack of sponsor diversity makes the data feel fabricated.
**Recommended fix:** In the demo dataset, diversify sponsors to show at least 2–3 different pharmaceutical companies, reflecting a realistic CRO or regional PV service provider scenario.

**Issue 47:**
**Severity:** LOW
**Problem:** Dashboard (screenshot 003) shows "Total Cases: 15" and "New: 11" in Cases by Status. But "In Review: 2" + "New: 11" + "Submitted: 2" = 15. The new case added (screenshot 010) brings total to 16, New to 12, confirmed in screenshot 019. The arithmetic is correct — but the 37.5% compliance rate (3/8 submitted on time) does not match the visible submitted count of 2. Minor data inconsistency or different denominator logic needs documentation.
**Recommended fix:** Add a footnote or tooltip on the compliance rate explaining the calculation: "X of Y serious cases submitted within regulatory deadline."

---

## Accessibility Problems

**Issue 48:**
**Severity:** HIGH
**Problem:** The entire application uses a dark background (dark teal #0D2137 range) with teal/cyan text for labels and body text. Contrast ratios for secondary text elements (e.g., sidebar labels when inactive, card subtext like "Pharmacovigilance Signal Intelligence") are likely below WCAG AA 4.5:1 minimum.
**Why it matters:** Healthcare software used by medical professionals must meet accessibility standards. In many jurisdictions, software used in professional regulated contexts has legal accessibility requirements.
**Recommended fix:** Audit all text/background combinations using a contrast checker. Increase lightness of secondary text elements to achieve minimum 4.5:1 ratio. The cyan-on-dark-teal combinations used for metadata text are particularly at risk.

**Issue 49:**
**Severity:** HIGH
**Problem:** No keyboard navigation affordances are visible. Modals (Add Product, Create Case, Update Signal) would need to trap focus correctly. Tab order, Escape key behavior, and Enter key confirmation are not demonstrable from screenshots but must be verified.
**Recommended fix:** Ensure all modals trap focus on open, return focus on close, support Escape to cancel, and support Enter to confirm primary action. All interactive elements must have visible focus rings.

**Issue 50:**
**Severity:** MEDIUM
**Problem:** Status badges ("serious", "non serious", "new", "submitted", "in review", "open", "under review", "validated") rely entirely on color differentiation. A colorblind user cannot distinguish "serious" (red) from "in review" (amber) or "non serious" (dark green) from "submitted" (teal).
**Why it matters:** Color alone cannot be the only differentiator for status information per WCAG 1.4.1.
**Recommended fix:** Add distinct icons to each status badge: warning triangle for "serious", check circle for "submitted", clock for "in review", shield for "validated". Icons communicate status independently of color.

**Issue 51:**
**Severity:** MEDIUM
**Problem:** No visible screen reader labels (aria-label), no skip links, no landmark regions are verifiable from screenshots. The rich data table in Cases lacks visible column sort indicators and may lack proper table headers for screen reader traversal.
**Recommended fix:** Audit all tables for proper thead/th scope attributes. Add aria-labels to icon-only buttons (the ">" expand arrow in cases table). Add landmark roles to sidebar navigation.

---

## Modernization Suggestions

**Suggestion 1: Real-Time Dashboard with WebSocket Updates**
PV platforms handle time-critical data. Cases and signals should update in real time via WebSocket. A "live" indicator on the dashboard (pulsing green dot) showing last updated timestamp would immediately position this above legacy tools.

**Suggestion 2: AI Chat Assistant for Case Analysis**
Add a floating AI assistant button (similar to Intercom but for medical queries): "Ask PharmaVig AI — Analyze this case" → opens a side panel where the officer can ask "What similar cases have we seen for this drug?" or "What is the current PRR trend for nausea with Nexarelin?" This is the highest-value AI UX addition possible.

**Suggestion 3: Export and Report Generation**
No export functionality is visible anywhere. PV systems live and die on their ability to generate PSUR sections, signal evaluation reports, and case line listings. Add: CSV export on tables, PDF case summary generation, PBRER/DSUR module data export.

**Suggestion 4: Mobile-Responsive Layout**
The current layout is fixed-width desktop only. Modern SaaS tools must support at minimum tablet-level responsive layout for PV officers reviewing cases on iPads during site visits.

**Suggestion 5: Configurable Dashboard Widgets**
Let users drag, resize, add, and remove dashboard widgets. A senior medical officer wants different KPIs than a junior data entry specialist. Personalization dramatically increases perceived platform value.

---

## Final Action Plan

### P0 — Fix Before Any Demo or Beta Release

- [ ] Fix Product column in Signals table — display product name, not UUID fragment
- [ ] Implement global toast notification system for all CRUD operations
- [ ] Apply color-coded urgency to Submission Compliance Rate (red below 60%, amber 60–85%)
- [ ] Fix "Welcome back, Dr." greeting to include user last name
- [ ] Deduplicate signal rows — one current record per product-PT term
- [ ] Fix "Ehr" → "EHR" everywhere in the UI (display layer fix)
- [ ] Remove raw JSON SmPC Events field — replace with tag/chip multi-select input

### P1 — Fix Within First Sprint Post-Launch

- [ ] Add mandatory "Rationale" text field to Update Signal Status modal
- [ ] Add pre-submission validation checklist to Create Submission modal
- [ ] Add full-text search to Cases table
- [ ] Color-code deadline dates in Cases table (red/orange/yellow by urgency)
- [ ] Make PMID values hyperlinks to PubMed
- [ ] Add numeric badge counts on sidebar navigation items
- [ ] Add missing patient demographics fields to Create Case form
- [ ] Replace 100% AI confidence values with realistic confidence distributions
- [ ] Separate "Match Type" and "Coder" columns in the MedDRA Codings tab
- [ ] Build and differentiate a real SLA Dashboard distinct from main dashboard
- [ ] Add a Timeline tab implementation for case audit trail

### P2 — Product Quality and Depth Sprint

- [ ] Redesign Case Detail page as full-page workbench with structured ICSR data sections
- [ ] Add "Review AI Suggestions" workflow for MedDRA codings (accept/reject per term)
- [ ] Add AI explainability tooltips to relevance scores and confidence scores
- [ ] Remove user-facing Relevance Score field from Add Article modal — auto-compute it
- [ ] Add sparkline PRR trend charts to the Signals table
- [ ] Redesign Product cards to show live case/signal counts
- [ ] Redesign Literature cards with abstract excerpt, matched terms, and Assign to Case action
- [ ] Add sort capability to all data table columns

### P3 — WOW Effect and Competitive Differentiation

- [ ] Build live signal heatmap by MedDRA SOC on dashboard
- [ ] Implement AI narrative autofill for case creation from pasted reports
- [ ] Add AI Summary panel on Case Detail overview tab
- [ ] Implement PRR/ROR trend line charts on signals page
- [ ] Animated compliance gauge replacing static progress bar
- [ ] Add AI chat assistant for case/signal queries
- [ ] Add export functionality (CSV, PDF case summary, E2B XML preview)
- [ ] Audit and fix all WCAG AA contrast ratio violations
- [ ] Add keyboard navigation and screen reader support to all modals and tables
- [ ] Add status icon+color accessibility to all status badges

---

*End of PharmaVig AI Visual Audit Report — 17 May 2026*
