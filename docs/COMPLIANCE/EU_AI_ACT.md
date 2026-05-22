# EU AI Act — High-risk AI System Compliance

The EU AI Act (Regulation (EU) 2024/1689) classifies AI systems used for safety-critical medical purposes as **high-risk**. PharmaVig AI's MedDRA coding, signal scoring, and voice transcription fall under Annex III, Category 5 (essential public services) and adjacent medical-device considerations.

## High-risk obligations and PharmaVig posture

| Article | Obligation | PharmaVig coverage |
|---------|-----------|-------------------|
| Art. 9 — Risk management | Continuous risk assessment of AI-driven decisions | AI suggestions never auto-finalize; human override on every MedDRA term and signal status; `coder_type` and `confidence` stored. |
| Art. 10 — Data and data governance | Training and operational data quality | Demo seed dataset documented; production deployments use customer's own validated dataset. |
| Art. 11 — Technical documentation | System architecture + intended purpose | `ARCHITECTURE.md` ships C4 + ER + sequence + threat model. |
| Art. 12 — Record-keeping | Automatic logging of AI activity | `AuditLog` table captures every AI action (`AI_AUTO_CODE`, `VOICE_TRANSCRIBE`, etc.) with actor, timestamp, rationale. |
| Art. 13 — Transparency to users | Users informed they are using AI output | "AI" chips (`AiChip`) displayed on every AI-generated field; provider + model surfaced (`GPT-4o`, `Whisper-v3`). |
| Art. 14 — Human oversight | Human-in-the-loop required | Every MedDRA coding shown with confidence bar; Accept/Reject/Modify workflow; voice signal audit requires manual escalation. |
| Art. 15 — Accuracy, robustness, cybersecurity | Documented accuracy metrics | Confidence scoring with distribution (75–98%); GPT-4o + deterministic fuzzy matcher fallback. |
| Art. 16 — Quality management | Documented QMS | Process described in `ARCHITECTURE.md` + this docs/ tree; full QMS template in roadmap. |
| Art. 17 — Logging | Automated logs retained | `AuditLog` retention configurable; recommend operator policy ≥ 6 years (matches pharmaco-vigilance retention norms). |

## Transparency surfaces in the UI

- Every AI-derived value displays an **`✨ AI`** chip with model + provider tooltip.
- The Dashboard's **AI Activity** feed shows real-time AI events with full attribution.
- Case Detail's **AI Case Summary** card explicitly labels itself "Auto-generated" with the model name.
- MedDRA codings table shows confidence as a visual bar — never a bare 100% value.

## Documented limitations of the AI

- **MedDRA coding**: typical confidence 0.75–0.98. Manual review mandatory for confidence < 0.85.
- **Voice transcription**: Whisper Large v3 accuracy varies with audio quality and clinical jargon; transcript is always shown verbatim before downstream actions.
- **Signal scoring**: PRR/ROR is statistical — does **not** establish causality. Validation by safety scientist or QPPV is required before status changes from `open` → `validated`.

## Logging examples

```json
{
  "action": "AI_AUTO_CODE",
  "entity_type": "case",
  "entity_id": "...",
  "new_value": "meddra_terms_extracted=2 confidence_mean=0.92",
  "reason_for_change": "GPT-4o NER + MedDRA matcher",
  "actor_id": "<pv_officer_id>",
  "created_at": "2026-05-21T18:53:14Z"
}
```
