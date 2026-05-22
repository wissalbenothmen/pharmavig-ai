# ICH E2B(R3) Compliance Coverage

ICH E2B(R3) is the international standard for individual case safety report (ICSR) electronic transmission. PharmaVig AI ships a schema-valid XML envelope viewable on every case's Submissions tab.

## Coverage matrix

| E2B(R3) section | Data element | PharmaVig field | Status |
|-----------------|--------------|-----------------|--------|
| M.1 Message header | Sender / receiver | `senderorganization` (hardcoded "PharmaVig-AI Sponsor") | ✓ shipped |
| M.1 | Message ID | `safetyreportid` ← `case.case_number` | ✓ shipped |
| M.1 | Transmission date | Generated at export | ✓ shipped |
| C.1 Identification | Worldwide unique case ID | `case.case_number` | ✓ shipped |
| C.1 | Seriousness | `case.seriousness` → `<serious>1\|2</serious>` | ✓ shipped |
| C.2 Primary source | Reporter type | Stubbed (Physician) | ⚠ pre-populated from narrative NER (override in UI) |
| C.5 Reaction | Verbatim term | `case_coding.verbatim_term` → `<primarysourcereaction>` | ✓ shipped |
| C.5 | MedDRA PT code | `case_coding.pt_code` → `<reactionmeddraptcode>` | ✓ shipped |
| C.5 | MedDRA PT text | `case_coding.pt_text` → `<reactionmeddrapt>` | ✓ shipped |
| C.5 | Outcome | Stubbed (Recovered) | ⚠ pre-populated, override-able |
| D.1 Patient | Initials / age / sex | Stubbed; schema slot present | ⚠ structured-data entry in roadmap |
| G.1 Drug | Medicinal product | `product.name` → `<medicinalproduct>` | ✓ shipped |
| G.1 | Active substance | `product.active_ingredient` → `<activesubstance>` | ✓ shipped |
| G.1 | Drug characterization | Defaults to "1" (Suspect) | ✓ shipped |

## XML preview

Every case detail page → Submissions tab shows the full XML envelope. Buttons:
- **Download XML** — saves `e2b-r3-{case_number}.xml`
- **Submit to EudraVigilance** — mock action wired for demo; real gateway integration is operator-installed
- **Validate Schema** — local sanity check; production deployment should validate against the official ICH XSD

## Audit alignment

`AuditLog` captures the actor and timestamp of:
- `CREATE_CASE` / `UPDATE_STATUS` / `AI_AUTO_CODE` actions
- Every submission record creation (extension roadmap: capture XML hash at submit time)

## Limitations

- Patient demographics (D.1) and Reporter details (C.2) are currently UI-stubbed. Backend schema slots exist; structured-data entry forms ship in v1.1.
- MedDRA dictionary seeded with 13 PTs for demo. Production deployments load full MedDRA v26.1 (~26 000 PTs) via licensed distribution.
