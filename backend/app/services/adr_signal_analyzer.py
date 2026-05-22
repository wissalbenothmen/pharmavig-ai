"""Phase B — voice ADR report ↔ case MedDRA coding + product signal metrics.

Per the PDF spec for project_27 (PharmaVigAI):
    "Cross-references the verbal adverse-event report against the case's
     existing MedDRA codings, the product's signal metrics (PRR / ROR), and
     literature signals. Flags missed MedDRA preferred terms, seriousness /
     expectedness drift, and ROR-above-threshold matches. Produces a
     pharmacovigilance case brief."

This service:
- Reads the voice transcript
- Extracts MedDRA-style preferred terms via keyword + synonym table (lay term
  → PT, e.g. "rash" → PT 10037844 Rash)
- Detects seriousness / expectedness signals (life-threatening / hospitalisation
  / death / unexpected / new safety signal)
- Compares against existing CaseCoding rows + SignalMetric records for the
  product:
    - Missing PT: voice mentions a term that isn't in the case's codings yet
    - Seriousness drift: voice = life-threatening but case.seriousness =
      non_serious → critical escalation
    - Signal-of-concern match: voice PT is in the product's signal_metrics
      with threshold_met=yes → confirm + escalate to PRAC committee
- Returns: voice_pts, missing_in_coding, seriousness_drift,
  signals_of_concern, talking_points
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Set


# Lay-term → MedDRA PT lookup (subset used in the test transcript + common signals).
# pt_code is illustrative; real systems load from MedDRA dictionary.
_LAY_TO_PT: Dict[str, Dict[str, str]] = {
    "rash":                     {"pt_code": "10037844", "pt_text": "Rash"},
    "fever":                    {"pt_code": "10016558", "pt_text": "Pyrexia"},
    "mucosal lesions":          {"pt_code": "10028424", "pt_text": "Mucosal lesion"},
    "stevens-johnson":          {"pt_code": "10042033", "pt_text": "Stevens-Johnson syndrome"},
    "stevens johnson syndrome": {"pt_code": "10042033", "pt_text": "Stevens-Johnson syndrome"},
    "anaphylaxis":              {"pt_code": "10002218", "pt_text": "Anaphylactic reaction"},
    "angioedema":               {"pt_code": "10002424", "pt_text": "Angioedema"},
    "hepatic failure":          {"pt_code": "10019663", "pt_text": "Hepatic failure"},
    "renal failure":            {"pt_code": "10038435", "pt_text": "Renal failure"},
    "arrhythmia":               {"pt_code": "10003119", "pt_text": "Arrhythmia"},
    "seizure":                  {"pt_code": "10039906", "pt_text": "Seizure"},
    "torsades":                 {"pt_code": "10044066", "pt_text": "Torsade de pointes"},
    "qt prolongation":          {"pt_code": "10014020", "pt_text": "Electrocardiogram QT prolonged"},
    "neutropenia":              {"pt_code": "10029354", "pt_text": "Neutropenia"},
    "agranulocytosis":          {"pt_code": "10001507", "pt_text": "Agranulocytosis"},
    "thrombocytopenia":         {"pt_code": "10043554", "pt_text": "Thrombocytopenia"},
    "pulmonary embolism":       {"pt_code": "10037377", "pt_text": "Pulmonary embolism"},
    "stroke":                   {"pt_code": "10008118", "pt_text": "Cerebrovascular accident"},
    "myocardial infarction":    {"pt_code": "10028596", "pt_text": "Myocardial infarction"},
    "suicidal ideation":        {"pt_code": "10042458", "pt_text": "Suicidal ideation"},
    "nausea":                   {"pt_code": "10028813", "pt_text": "Nausea"},
    "vomiting":                 {"pt_code": "10047700", "pt_text": "Vomiting"},
    "headache":                 {"pt_code": "10019211", "pt_text": "Headache"},
    "dizziness":                {"pt_code": "10013573", "pt_text": "Dizziness"},
    "fatigue":                  {"pt_code": "10016256", "pt_text": "Fatigue"},
}

# Seriousness / expectedness markers in the voice transcript.
_SERIOUSNESS_PATTERNS = {
    "life_threatening": [
        r"\blife[-\s]?threaten\w+\b",
        r"\bsevere\s+(reaction|adverse\s+event)\b",
        r"\bstevens[-\s]?johnson\b",
        r"\btoxic\s+epidermal\s+necrolysis\b",
        r"\banaphyla\w+\b",
    ],
    "hospitalization": [
        r"\bhospitali[sz]\w*\b",
        r"\badmitted\s+(to|for|overnight)\b",
        r"\b(inpatient|icu|emergency\s+department|er\s+visit)\b",
    ],
    "death": [
        r"\b(died|death|fatal\s+outcome|deceased)\b",
    ],
    "disability": [
        r"\b(permanent|persistent)\s+(disability|impairment)\b",
        r"\b(congenital\s+anomaly|birth\s+defect)\b",
    ],
    "unexpected": [
        r"\b(unexpect\w+|not\s+in\s+the\s+(label|smpc)|new\s+safety\s+signal)\b",
    ],
}


def _find_first(text: str, patterns: List[str]) -> Optional[str]:
    if not text:
        return None
    for pat in patterns:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            start = max(0, m.start() - 20)
            end = min(len(text), m.end() + 50)
            return text[start:end].strip()
    return None


def extract_voice_pts(transcript: str) -> List[Dict[str, str]]:
    """Match lay-term phrases in transcript → MedDRA PT records."""
    out: List[Dict[str, str]] = []
    seen: Set[str] = set()
    if not transcript:
        return out
    tlow = transcript.lower()
    # Process longer phrases first so "stevens-johnson syndrome" matches before "rash"
    for lay in sorted(_LAY_TO_PT.keys(), key=lambda x: -len(x)):
        if lay in tlow:
            rec = _LAY_TO_PT[lay]
            if rec["pt_code"] not in seen:
                seen.add(rec["pt_code"])
                out.append({**rec, "matched_lay_term": lay})
    return out


def detect_seriousness(transcript: str) -> Dict[str, Optional[str]]:
    """Return {marker: verbatim evidence | None}."""
    return {k: _find_first(transcript, p) for k, p in _SERIOUSNESS_PATTERNS.items()}


def infer_voice_seriousness(markers: Dict[str, Optional[str]]) -> str:
    """Aggregate the markers into a single seriousness classification."""
    if markers.get("death") or markers.get("life_threatening") or markers.get("disability"):
        return "serious"
    if markers.get("hospitalization"):
        return "serious"
    return "non_serious"


def detect_missing_in_coding(
    voice_pts: List[Dict[str, str]],
    case_codings: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Voice mentions a PT that the case has not been coded for."""
    if not voice_pts:
        return []
    coded_pt_codes = {(c.get("pt_code") or "").strip() for c in case_codings if c.get("pt_code")}
    out: list[dict] = []
    for v in voice_pts:
        if v["pt_code"] not in coded_pt_codes:
            out.append({
                **v,
                "note": (
                    f"Voice mentions {v['pt_text']!r} (PT {v['pt_code']}) but the case has not "
                    "been coded for it. Add CaseCoding row before submission."
                ),
            })
    return out


def detect_seriousness_drift(
    voice_seriousness: str, case_seriousness: Optional[str], markers: Dict[str, Optional[str]],
) -> Optional[Dict[str, Any]]:
    case_sev = (case_seriousness or "").lower()
    if voice_seriousness == "serious" and case_sev == "non_serious":
        # Find the most-specific evidence first.
        evidence = (
            markers.get("death") or markers.get("life_threatening")
            or markers.get("disability") or markers.get("hospitalization")
        )
        return {
            "type": "seriousness_under_classified",
            "voice_seriousness": voice_seriousness,
            "case_seriousness": case_sev or "unknown",
            "evidence": evidence,
            "severity": "critical",
            "note": (
                f"Voice indicates SERIOUS adverse event ({evidence!r}) but case is filed as "
                "non_serious. Escalate to expedited 7- or 15-day report immediately."
            ),
        }
    return None


def detect_signals_of_concern(
    voice_pts: List[Dict[str, str]], signal_metrics: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """A voice PT that overlaps a product's threshold-met signal."""
    if not voice_pts or not signal_metrics:
        return []
    out: list[dict] = []
    by_pt = {(s.get("pt_code") or ""): s for s in signal_metrics}
    for v in voice_pts:
        s = by_pt.get(v["pt_code"])
        if not s:
            continue
        if (s.get("threshold_met") or "").lower() in {"true", "yes", "1"}:
            out.append({
                "pt_code": v["pt_code"],
                "pt_text": v["pt_text"],
                "case_count": s.get("case_count"),
                "prr": s.get("prr"),
                "ror": s.get("ror"),
                "severity": "high",
                "note": (
                    f"Voice PT {v['pt_text']!r} matches an existing product signal-of-concern "
                    f"(ROR {s.get('ror','?')}, n={s.get('case_count','?')}). Escalate to PRAC committee."
                ),
            })
    return out


class ADRSignalAnalyzer:
    """Cross-validate a voice ADR report against MedDRA codings + signal metrics."""

    def __init__(self) -> None:
        self.mock_mode = (
            os.environ.get("MOCK_FRAUD_GPT", "").lower() in {"1", "true", "yes"}
            or not os.environ.get("OPENAI_API_KEY")
        )

    async def analyze(
        self,
        transcript: str,
        case: Dict[str, Any],
        case_codings: List[Dict[str, Any]],
        signal_metrics: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        if not (transcript or "").strip():
            return {
                "mode": "no_transcript",
                "voice_pts": [],
                "missing_in_coding": [],
                "seriousness_markers": {},
                "inferred_voice_seriousness": "unspecified",
                "seriousness_drift": None,
                "signals_of_concern": [],
                "talking_points": [],
            }

        voice_pts = extract_voice_pts(transcript)
        markers = detect_seriousness(transcript)
        v_sev = infer_voice_seriousness(markers)
        missing = detect_missing_in_coding(voice_pts, case_codings or [])
        drift = detect_seriousness_drift(v_sev, case.get("seriousness"), markers)
        concerns = detect_signals_of_concern(voice_pts, signal_metrics or [])

        talking_points: list[dict] = []
        if drift:
            talking_points.append({
                "topic": "seriousness_drift",
                "severity": "critical",
                "point": drift["note"],
            })
        for c in concerns:
            talking_points.append({
                "topic": "signal_of_concern",
                "severity": c.get("severity", "high"),
                "point": c["note"],
            })
        if missing:
            talking_points.append({
                "topic": "missing_coding",
                "severity": "medium",
                "point": (
                    f"{len(missing)} PT(s) referenced in voice but missing from case coding: "
                    + ", ".join(m["pt_text"] for m in missing[:5])
                ),
            })
        if not drift and not concerns and not missing:
            talking_points.append({
                "topic": "summary",
                "severity": "info",
                "point": "Voice ADR is consistent with the case coding and signal state; ready for submission.",
            })

        return {
            "mode": "deterministic",
            "voice_pts": voice_pts,
            "missing_in_coding": missing,
            "seriousness_markers": {k: v for k, v in markers.items() if v},
            "inferred_voice_seriousness": v_sev,
            "seriousness_drift": drift,
            "signals_of_concern": concerns,
            "talking_points": talking_points,
        }
