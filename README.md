# PharmaVig AI

> Runs PRR + ROR + χ² disproportionality analysis against MedDRA-coded case data and auto-codes voice ADR reports — replacing the spreadsheet-and-SAS pipeline every pharma PV team runs today.

<p align="center">
  <img src="docs/screenshots/01_HERO_prr_signals_meddra.png" alt="PharmaVig Safety Signals page with threshold PRR ≥ 2.0, N ≥ 3, χ² ≥ 4.0 auto-validated against MedDRA SOC hierarchy, showing real ADR pairs (Atorvastatin 20mg / Myalgia PT 10028411, Metformin 500mg / Nausea, Sildenafil 25mg / Headache) each with PRR, ROR, N, status, and AI-detected badge — with GPT-4o + Whisper sidebar." width="720">
</p>

---

## The problem

Pharmacovigilance officers at pharma companies and CROs are responsible for ICH E2B(R3) Individual Case Safety Reports (ICSRs), MedDRA Preferred Term (PT) coding, and signal detection across 4,000-record FAERS-grade datasets. The current state is SAS or Excel macros, manual MedDRA coding, and quarterly signal reviews. Critical signals slip; expedited 7/15-day reporting deadlines under ICH-E2B get missed; FDA inspections punish the gaps.

## What this does

PharmaVig ingests ICSR data, auto-codes voice ADR reports to MedDRA Preferred Terms (Whisper Large v3 + GPT-4o for PT extraction across 23 common ADRs — rash → 10037844, Stevens-Johnson → 10042033 SJS, anaphylaxis → 10002218, hepatic failure → 10019663, neutropenia → 10029354), runs the disproportionality analysis (PRR ≥ 2.0 + N ≥ 3 + χ² ≥ 4.0 — auto-validated against MedDRA System Organ Class hierarchy), detects seriousness drift between voice statement and case coding (which triggers ICH-E2B expedited 7/15-day reporting), and exports E2B(R3) XML.

## Real-world scenario

> A PV officer opens the safety-signals dashboard at 09:00. PharmaVig shows: **Atorvastatin 20mg ↔ Myalgia (PT 10028411) — PRR 5.60, ROR 6.30, N=3, OPEN**; **Metformin 500mg ↔ Nausea (PT 10028813) — PRR 3.80, ROR 4.20, N=4, OPEN**; **Nexarelin 25mg ↔ Headache — PRR 4.50, VALIDATED**; **Nexarelin 25mg ↔ Nausea — PRR 7.50, UNDER REVIEW**. The officer opens case PV-2026-0022 (Omeprazole 20mg, SERIOUS / UNEXPECTED / EHR / **EXPEDITED 15-DAY**). She clicks *Auto-Code MedDRA*, reviews the AI-extracted PTs with confidence scores, runs *Voice Audit* on a follow-up patient call, and exports the case to E2B(R3) XML for FDA submission.

## Why it saves time

| Metric | Manual approach | PharmaVig | Improvement |
|---|---|---|---|
| Per-case MedDRA coding | manual lookup | **AI-auto-coded with confidence** | qualitative |
| Signal detection cycle | quarterly | live as cases land | qualitative |
| Seriousness drift catch | by review | automatic with expedited-reporting flag | systematic |

## Key features

- **MedDRA Auto-Code** with PT codes + HLT + SOC + match + confidence per row.
- **Whisper Large v3 voice ADR intake** with British + American spelling tolerance.
- **PRR + ROR + χ² disproportionality** auto-validated against MedDRA SOC hierarchy.
- **Seriousness drift detector** triggering ICH-E2B expedited 7/15-day reporting.
- **Voice Audit** on follow-up patient calls.
- **ICH E2B(R3) XML export**.
- **Case Brief PDF** for the engagement partner.
- **Signal of concern matcher** against the SignalMetric catalogue.

## How it works

The non-obvious decision was to **render the disproportionality thresholds (PRR ≥ 2.0, N ≥ 3, χ² ≥ 4.0) in the page header**. PV officers know the thresholds in theory; seeing them at the top of the screen, with the current dataset auto-validated against the MedDRA SOC hierarchy, removes the "wait, am I applying this correctly?" hesitation that costs hours per inspection cycle.

## Architecture

```mermaid
flowchart LR
    Voice[Voice ADR Report] -->|Whisper| Transcript
    Transcript --> AutoCode[GPT-4o MedDRA Auto-Coder]
    ICSR[(ICSR Records)] --> Coding[Case Coding]
    AutoCode --> Coding
    Coding --> Dispro[PRR / ROR / χ² Engine]
    Dispro --> Signals[(Safety Signals)]
    Signals --> Drift[Seriousness Drift Detector]
    Drift --> Expedited[Expedited 7/15-Day Trigger]
    Coding --> E2B[E2B(R3) XML Export]
```

## Screenshots

### Safety signals (PRR / ROR / χ²)

<img src="docs/screenshots/01_HERO_prr_signals_meddra.png" alt="Safety signals page with thresholds and signal table." width="720">

### MedDRA auto-code

<img src="docs/screenshots/02_meddra_auto_code.png" alt="Auto-code MedDRA tab on a case showing PT codes and confidence." width="640">

### ICH E2B XML

<img src="docs/screenshots/03_ich_e2b_xml.png" alt="E2B XML export view." width="640">

### Case overview

<img src="docs/screenshots/04_case_overview.png" alt="Case detail with SERIOUS / EXPEDITED 15-DAY badges." width="640">

### Cases list

<img src="docs/screenshots/06_cases_list.png" alt="Cases list with severity and reporting deadline." width="640">

### Literature

<img src="docs/screenshots/07_literature.png" alt="Literature ingestion view." width="640">

### Products

<img src="docs/screenshots/08_products.png" alt="Products list with per-product PV history." width="640">

### Analytics

<img src="docs/screenshots/05_analytics.png" alt="Analytics with signal-mix and seriousness-drift trends." width="640">

### Dashboard

<img src="docs/screenshots/09_dashboard.png" alt="PV dashboard with KPIs." width="640">

## Stack

- **Backend:** `fastapi`, `sqlalchemy` + PostgreSQL, `openai` SDK (GPT-4o for MedDRA auto-code) + DeepInfra (Whisper Large v3), `numpy` + `scipy` for the PRR / ROR / χ² engine, `reportlab` for case brief PDF.
- **Frontend:** `react` + `vite` + `react-router-dom`, `@tanstack/react-query`, `recharts`.
- **Infra:** Docker Compose (api, worker, postgres, redis, frontend).

## Quick start

```bash
git clone https://github.com/wissalbenothmen/pharmavig-ai.git
cd pharmavig-ai
cp .env.example .env   # DEEPINFRA_API_KEY, OPENAI_API_KEY, JWT_SECRET
docker compose up -d
# API: http://localhost:8027/docs — UI: http://localhost:5027
```

## Limitations

- **MedDRA term subset bundled.** Full MedDRA licence + complete code set is the customer's responsibility (MedDRA is licensed by the MSSO).
- **English voice ADR intake.** Multilingual ADR intake needs re-tuned regexes.
- **PRR / ROR / χ² as the disproportionality stack.** Empirical Bayes Geometric Mean (EBGM) is a roadmap item.
- **FDA-focused expedited deadlines.** EMA + PMDA expedited deadlines need their own profile.

## Roadmap

- [ ] EBGM disproportionality method.
- [ ] EMA + PMDA expedited-reporting profiles.
- [ ] Multilingual voice ADR intake.
- [ ] Direct FDA FAERS submission.
- [x] MedDRA auto-code with PT confidence.
- [x] PRR / ROR / χ² engine.
- [x] ICH E2B(R3) XML export.
- [x] Seriousness drift detector with expedited-reporting trigger.

## What I learned

- **Disproportionality thresholds in the page header** removed the "am I applying this correctly?" hesitation.
- **British + American spelling tolerance** ("hospitalised" + "hospitalized") matters more than expected — pharma is a multinational discipline.

## License

Released under the [MIT License](LICENSE).

## Acknowledgements

Built with [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy](https://www.sqlalchemy.org/), [React](https://react.dev/), [Whisper](https://github.com/openai/whisper) Large v3 via [DeepInfra](https://deepinfra.com/), [NumPy](https://numpy.org/), [SciPy](https://scipy.org/), and [ReportLab](https://www.reportlab.com/). MedDRA terminology is provided by the MSSO under licence.
