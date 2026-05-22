"""
Initialize SQLite database with all tables and seed data.
"""
import asyncio
import os
import sys

# Set env vars before importing app modules
os.environ["SECRET_KEY"] = "fc73a2c673eadf2c1d873794355e62049bc089430b1869231774544014feb80e"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./pharmavigai_audit.db"
os.environ["ALLOWED_ORIGINS"] = '["http://localhost:5177","http://localhost:5173","http://localhost:3000"]'

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.models import Base, User, Product, Case, CaseCoding, MedDRATerm, SignalMetric, SignalAlert, SubmissionRecord, LiteratureArticle, VoiceADRReport, AuditLog
from app.auth import hash_password

import uuid
from datetime import datetime, timedelta, timezone

DATABASE_URL = "sqlite+aiosqlite:///./pharmavigai_audit.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


def _uuid():
    return str(uuid.uuid4())


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


async def main():
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created.")

    async with AsyncSessionLocal() as db:
        # Users
        users = [
            User(id=_uuid(), email="pv@pharmavigai.com", hashed_password=hash_password("PVOfficer2026!"),
                 full_name="Dr. Sarah Chen", role="pv_officer", organization="NovaPharma Inc.", account_status="active", created_at=now()),
            User(id=_uuid(), email="safety@pharmavigai.com", hashed_password=hash_password("Safety2026!"),
                 full_name="Dr. James Okafor", role="safety_scientist", organization="NovaPharma Inc.", account_status="active", created_at=now()),
            User(id=_uuid(), email="qppv@pharmavigai.com", hashed_password=hash_password("QPPV2026!"),
                 full_name="Dr. Elena Vasquez", role="qppv", organization="NovaPharma Inc.", account_status="active", created_at=now()),
        ]
        for u in users:
            db.add(u)
        await db.flush()
        pv_user = users[0]
        print(f"Users created. PV user id: {pv_user.id}")

        # Products — 8 products across multiple sponsors
        products_data = [
            Product(id=_uuid(), name="Nexarelin 25mg", active_ingredient="Nexarelinide Phosphate",
                    authorization_number="EU/1/24/1001/001", sponsor_company="NovaPharma Inc.",
                    smpc_events_json='["nausea","headache","fatigue","dizziness"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Cardivex 100mg", active_ingredient="Cardivexolol Hydrochloride",
                    authorization_number="EU/1/23/0987/001", sponsor_company="NovaPharma Inc.",
                    smpc_events_json='["bradycardia","hypotension","fatigue","dyspnoea"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Osteoflex 500mg", active_ingredient="Osteoflexanate Sodium",
                    authorization_number="EU/1/22/0756/001", sponsor_company="OrthoTherapeutics AG",
                    smpc_events_json='["arthralgia","myalgia","oedema","constipation"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Immuno-Pro 10mg", active_ingredient="Immunoprolide",
                    authorization_number="EU/1/25/1123/001", sponsor_company="BioImmune S.A.",
                    smpc_events_json='["rash","pruritus","urticaria","anaphylaxis"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Metformin 500mg", active_ingredient="Metformin Hydrochloride",
                    authorization_number="EU/1/19/0312/001", sponsor_company="GenericPharma Ltd.",
                    smpc_events_json='["nausea","diarrhoea","abdominal pain","vomiting"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Atorvastatin 20mg", active_ingredient="Atorvastatin Calcium",
                    authorization_number="FDA-NDA-2021-8831", sponsor_company="LipidCare Inc.",
                    smpc_events_json='["myalgia","fatigue","headache","constipation"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Sertraline 50mg", active_ingredient="Sertraline Hydrochloride",
                    authorization_number="EU/1/20/0601/002", sponsor_company="MindWell Pharma",
                    smpc_events_json='["nausea","insomnia","dizziness","tremor","diarrhoea"]', is_active=True, created_at=now()),
            Product(id=_uuid(), name="Omeprazole 20mg", active_ingredient="Omeprazole",
                    authorization_number="EU/1/18/0445/001", sponsor_company="GastroHealth GmbH",
                    smpc_events_json='["headache","diarrhoea","nausea","abdominal pain"]', is_active=True, created_at=now()),
        ]
        for p in products_data:
            db.add(p)
        await db.flush()
        nexarelin = products_data[0]
        cardivex = products_data[1]
        osteoflex = products_data[2]
        immunopro = products_data[3]
        metformin = products_data[4]
        atorvastatin = products_data[5]
        sertraline = products_data[6]
        omeprazole = products_data[7]
        print(f"Products created: {len(products_data)}")

        # MedDRA Terms
        meddra_terms = [
            MedDRATerm(id=_uuid(), pt_code="10028813", pt_text="Nausea", hlt_code="10028817", hlt_text="Nausea and vomiting symptoms",
                       soc_code="10017947", soc_text="Gastrointestinal disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10047700", pt_text="Vomiting", hlt_code="10028817", hlt_text="Nausea and vomiting symptoms",
                       soc_code="10017947", soc_text="Gastrointestinal disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10019211", pt_text="Headache", hlt_code="10019231", hlt_text="Headaches NEC",
                       soc_code="10029205", soc_text="Nervous system disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10013573", pt_text="Dizziness", hlt_code="10013578", hlt_text="Dizziness (excl vertigo)",
                       soc_code="10029205", soc_text="Nervous system disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10016256", pt_text="Fatigue", hlt_code="10023362", hlt_text="Loss of energy and fatigue",
                       soc_code="10018065", soc_text="General disorders and administration site conditions", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10003674", pt_text="Bradycardia", hlt_code="10003673", hlt_text="Bradyarrhythmias",
                       soc_code="10007541", soc_text="Cardiac disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10020772", pt_text="Hypotension", hlt_code="10020764", hlt_text="Hypotensive conditions",
                       soc_code="10047065", soc_text="Vascular disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10012735", pt_text="Diarrhoea", hlt_code="10012736", hlt_text="Diarrhoea (excl infective)",
                       soc_code="10017947", soc_text="Gastrointestinal disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10028411", pt_text="Myalgia", hlt_code="10028420", hlt_text="Muscle pains",
                       soc_code="10028395", soc_text="Musculoskeletal and connective tissue disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10037844", pt_text="Rash", hlt_code="10037871", hlt_text="Rashes, eruptions and exanthems NEC",
                       soc_code="10040785", soc_text="Skin and subcutaneous tissue disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10002198", pt_text="Anaphylactic reaction", hlt_code="10002218", hlt_text="Anaphylactic and anaphylactoid reactions",
                       soc_code="10021428", soc_text="Immune system disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10022437", pt_text="Insomnia", hlt_code="10022440", hlt_text="Insomnia and sleep disturbances",
                       soc_code="10037175", soc_text="Psychiatric disorders", status="current"),
            MedDRATerm(id=_uuid(), pt_code="10044565", pt_text="Tremor", hlt_code="10044569", hlt_text="Tremor (excl congenital)",
                       soc_code="10029205", soc_text="Nervous system disorders", status="current"),
        ]
        for m in meddra_terms:
            db.add(m)
        await db.flush()
        print("MedDRA terms created.")

        # Cases — 22 cases across 8 products
        # (product, source, seriousness, expectedness, category, status, narrative, days_ago)
        cases_spec = [
            # Nexarelin (0)
            (nexarelin, "spontaneous", "serious", "unexpected", "expedited_15day", "in_review",
             "68-year-old male with HTN experienced severe nausea and vomiting 4 hours after dose. Causality: probable.", 55),
            (nexarelin, "literature", "serious", "unexpected", "expedited_15day", "submitted",
             "Literature report: 54-year-old female, headache and dizziness post Nexarelin. Hospitalisation 48h.", 50),
            (nexarelin, "ehr", "serious", "unexpected", "expedited_15day", "new",
             "EHR: 72-year-old, acute dizziness and nausea. Nexarelin suspected. Symptoms resolved in 72h.", 45),
            (nexarelin, "spontaneous", "serious", "unexpected", "expedited_15day", "in_review",
             "Male 61y, headache and nausea 6 hours after Nexarelin administration. Resolved after 48 hours.", 40),
            (nexarelin, "spontaneous", "non_serious", "expected", "periodic", "submitted",
             "Patient reported mild fatigue and mild headache on day 3 of treatment. Resolved without intervention.", 35),
            (nexarelin, "spontaneous", "serious", "unexpected", "expedited_15day", "new",
             "77-year-old female, confusion and dizziness post Nexarelin dose 4. Admitted neurology ward.", 10),
            # Cardivex (1)
            (cardivex, "spontaneous", "serious", "unexpected", "expedited_15day", "in_review",
             "78-year-old female developed dyspnoea and palpitations 1 hour after first dose. ECG showed QT prolongation.", 48),
            (cardivex, "spontaneous", "serious", "unexpected", "expedited_15day", "submitted",
             "64-year-old male with bradycardia (HR 38 bpm) and hypotension during Cardivex titration. ICU admission.", 42),
            (cardivex, "clinical_trial", "serious", "unexpected", "expedited_7day", "submitted",
             "Clinical trial patient CT-0047: anaphylactic reaction 30 minutes post-dose. SUSAR filed.", 38),
            (cardivex, "spontaneous", "non_serious", "expected", "periodic", "new",
             "Mild palpitations reported by patient after 1 week on Cardivex. Self-resolved.", 30),
            # Osteoflex (2)
            (osteoflex, "spontaneous", "non_serious", "expected", "periodic", "new",
             "55-year-old reports mild myalgia after week 2 of Osteoflex therapy. Expected per SmPC.", 25),
            (osteoflex, "spontaneous", "serious", "unexpected", "expedited_15day", "in_review",
             "Unexpected severe myalgia and rhabdomyolysis in 72-year-old male. CK levels elevated 10x ULN.", 20),
            # Immuno-Pro (3)
            (immunopro, "spontaneous", "serious", "unexpected", "expedited_15day", "new",
             "Severe generalised rash and urticaria in 38-year-old female after 3rd dose. Drug suspended.", 18),
            (immunopro, "social_media", "non_serious", "unexpected", "periodic", "in_review",
             "Social media: patient describes pruritus and skin rash post-Immuno-Pro. Full clinical details unavailable.", 15),
            # Metformin (4)
            (metformin, "spontaneous", "non_serious", "expected", "periodic", "submitted",
             "45-year-old female, persistent diarrhoea and nausea weeks 1-2 of Metformin therapy. Resolved with dose reduction.", 60),
            (metformin, "spontaneous", "non_serious", "expected", "periodic", "new",
             "29-year-old, abdominal pain and nausea after Metformin initiation. Expected side effect per SmPC.", 22),
            # Atorvastatin (5)
            (atorvastatin, "spontaneous", "serious", "unexpected", "expedited_15day", "in_review",
             "58-year-old male, severe myalgia bilateral legs, CK 8x ULN after 6 weeks of Atorvastatin. Possible statin-induced myopathy.", 28),
            (atorvastatin, "spontaneous", "non_serious", "expected", "periodic", "new",
             "Mild fatigue and headache in 52-year-old patient on Atorvastatin. Non-serious, no action required.", 8),
            # Sertraline (6)
            (sertraline, "spontaneous", "serious", "unexpected", "expedited_15day", "new",
             "26-year-old female, severe insomnia and tremor after dose increase to Sertraline 100mg. Dosage reduced.", 12),
            (sertraline, "spontaneous", "non_serious", "expected", "periodic", "in_review",
             "Mild dizziness and nausea in first 2 weeks of Sertraline treatment. Expected adaptive response.", 5),
            # Omeprazole (7)
            (omeprazole, "spontaneous", "non_serious", "expected", "periodic", "submitted",
             "Persistent headache in 62-year-old on long-term Omeprazole therapy. Causal relationship possible.", 33),
            (omeprazole, "ehr", "serious", "unexpected", "expedited_15day", "new",
             "EHR: 74-year-old, hypomagnesaemia and muscle cramps after 18 months of Omeprazole. Serious unexpected event.", 3),
        ]

        cases = []
        for i, (prod, source, seriousness, expectedness, category, status, narrative, days_ago) in enumerate(cases_spec):
            base_date = now() - timedelta(days=days_ago)
            if category == "expedited_7day":
                deadline = base_date + timedelta(days=7)
            elif category == "expedited_15day":
                deadline = base_date + timedelta(days=15)
            else:
                deadline = base_date + timedelta(days=90)

            c = Case(
                id=_uuid(),
                case_number=f"PV-2026-{str(i+1).zfill(4)}",
                product_id=prod.id,
                source_type=source,
                received_date=base_date,
                seriousness=seriousness,
                expectedness=expectedness,
                reporting_category=category,
                submission_deadline=deadline,
                narrative=narrative,
                status=status,
                created_by=pv_user.id,
                created_at=base_date,
                updated_at=base_date,
            )
            cases.append(c)
            db.add(c)
        await db.flush()
        print(f"Cases created: {len(cases)}")

        # Case Codings — varied confidence (75–98%)
        codings_data = [
            # Case 0 - Nexarelin, nausea/vomiting
            (cases[0], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.97, "exact"),
            (cases[0], "vomiting", "10047700", "Vomiting", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.95, "exact"),
            # Case 1 - headache/dizziness
            (cases[1], "headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.96, "exact"),
            (cases[1], "dizziness", "10013573", "Dizziness", "Dizziness (excl vertigo)", "Nervous system disorders", 0.93, "exact"),
            # Case 2 - dizziness/nausea
            (cases[2], "dizziness", "10013573", "Dizziness", "Dizziness (excl vertigo)", "Nervous system disorders", 0.91, "exact"),
            (cases[2], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.88, "fuzzy"),
            # Case 3 - headache/nausea
            (cases[3], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.94, "exact"),
            (cases[3], "headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.92, "exact"),
            # Case 4 - fatigue
            (cases[4], "fatigue", "10016256", "Fatigue", "Loss of energy and fatigue", "General disorders and administration site conditions", 0.95, "exact"),
            # Case 5 - dizziness
            (cases[5], "dizziness", "10013573", "Dizziness", "Dizziness (excl vertigo)", "Nervous system disorders", 0.89, "exact"),
            # Case 6 - Cardivex, dyspnoea/bradycardia
            (cases[6], "dyspnoea", "10013968", "Dyspnoea", "Breathing abnormalities", "Respiratory, thoracic and mediastinal disorders", 0.97, "exact"),
            # Case 7 - bradycardia/hypotension
            (cases[7], "bradycardia", "10003674", "Bradycardia", "Bradyarrhythmias", "Cardiac disorders", 0.96, "exact"),
            (cases[7], "hypotension", "10020772", "Hypotension", "Hypotensive conditions", "Vascular disorders", 0.93, "exact"),
            # Case 8 - anaphylaxis
            (cases[8], "anaphylaxis", "10002198", "Anaphylactic reaction", "Anaphylactic and anaphylactoid reactions", "Immune system disorders", 0.99, "exact"),
            # Case 10 - Osteoflex, myalgia
            (cases[10], "myalgia", "10028411", "Myalgia", "Muscle pains", "Musculoskeletal and connective tissue disorders", 0.95, "exact"),
            # Case 11 - myalgia/rhabdomyolysis
            (cases[11], "myalgia", "10028411", "Myalgia", "Muscle pains", "Musculoskeletal and connective tissue disorders", 0.97, "exact"),
            # Case 12 - Immuno-Pro, rash/urticaria
            (cases[12], "rash", "10037844", "Rash", "Rashes, eruptions and exanthems NEC", "Skin and subcutaneous tissue disorders", 0.96, "exact"),
            (cases[12], "urticaria", "10046735", "Urticaria", "Urticarias", "Skin and subcutaneous tissue disorders", 0.94, "exact"),
            # Case 13 - pruritus/rash
            (cases[13], "rash", "10037844", "Rash", "Rashes, eruptions and exanthems NEC", "Skin and subcutaneous tissue disorders", 0.78, "ai"),
            # Case 14 - Metformin, diarrhoea/nausea
            (cases[14], "diarrhoea", "10012735", "Diarrhoea", "Diarrhoea (excl infective)", "Gastrointestinal disorders", 0.96, "exact"),
            (cases[14], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.94, "exact"),
            # Case 15 - nausea
            (cases[15], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.91, "exact"),
            # Case 16 - Atorvastatin, myalgia
            (cases[16], "myalgia", "10028411", "Myalgia", "Muscle pains", "Musculoskeletal and connective tissue disorders", 0.97, "exact"),
            # Case 18 - Sertraline, insomnia/tremor
            (cases[18], "insomnia", "10022437", "Insomnia", "Insomnia and sleep disturbances", "Psychiatric disorders", 0.93, "exact"),
            (cases[18], "tremor", "10044565", "Tremor", "Tremor (excl congenital)", "Nervous system disorders", 0.87, "fuzzy"),
            # Case 19 - dizziness/nausea
            (cases[19], "dizziness", "10013573", "Dizziness", "Dizziness (excl vertigo)", "Nervous system disorders", 0.82, "fuzzy"),
            (cases[19], "nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.79, "ai"),
            # Case 20 - Omeprazole, headache
            (cases[20], "headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.75, "ai"),
        ]
        for case, verbatim, pt_code, pt_text, hlt_text, soc_text, confidence, coder_type in codings_data:
            coding = CaseCoding(
                id=_uuid(), case_id=case.id, verbatim_term=verbatim,
                pt_code=pt_code, pt_text=pt_text, hlt_text=hlt_text,
                soc_text=soc_text, confidence=confidence, coder_type=coder_type,
                coded_at=now()
            )
            db.add(coding)
        print("Codings created.")

        # Signal Metrics — realistic PRR/ROR values
        sig_metrics = [
            SignalMetric(id=_uuid(), product_id=nexarelin.id, pt_code="10028813", case_count=5, prr=7.50, ror=8.92,
                         ror_lower_ci=3.1, ror_upper_ci=25.6, threshold_met="yes", computed_at=now()),
            SignalMetric(id=_uuid(), product_id=nexarelin.id, pt_code="10019211", case_count=3, prr=4.50, ror=5.12,
                         ror_lower_ci=1.6, ror_upper_ci=16.2, threshold_met="yes", computed_at=now()),
            SignalMetric(id=_uuid(), product_id=cardivex.id, pt_code="10003674", case_count=2, prr=3.10, ror=3.40,
                         ror_lower_ci=0.9, ror_upper_ci=12.5, threshold_met="no", computed_at=now()),
            SignalMetric(id=_uuid(), product_id=metformin.id, pt_code="10028813", case_count=4, prr=3.80, ror=4.20,
                         ror_lower_ci=1.4, ror_upper_ci=12.8, threshold_met="yes", computed_at=now()),
            SignalMetric(id=_uuid(), product_id=atorvastatin.id, pt_code="10028411", case_count=3, prr=5.60, ror=6.30,
                         ror_lower_ci=1.9, ror_upper_ci=20.8, threshold_met="yes", computed_at=now()),
        ]
        for sm in sig_metrics:
            db.add(sm)

        # Signal Alerts — varied PRR, realistic data, no duplicates
        sig_alerts = [
            SignalAlert(id=_uuid(), product_id=nexarelin.id, pt_code="10028813", pt_text="Nausea",
                        first_detected=now() - timedelta(days=14), prr=7.50, ror=8.92, n=5,
                        status="under_review", created_at=now() - timedelta(days=14)),
            SignalAlert(id=_uuid(), product_id=nexarelin.id, pt_code="10019211", pt_text="Headache",
                        first_detected=now() - timedelta(days=7), prr=4.50, ror=5.12, n=3,
                        status="validated", created_at=now() - timedelta(days=7)),
            SignalAlert(id=_uuid(), product_id=metformin.id, pt_code="10028813", pt_text="Nausea",
                        first_detected=now() - timedelta(days=5), prr=3.80, ror=4.20, n=4,
                        status="open", created_at=now() - timedelta(days=5)),
            SignalAlert(id=_uuid(), product_id=atorvastatin.id, pt_code="10028411", pt_text="Myalgia",
                        first_detected=now() - timedelta(days=3), prr=5.60, ror=6.30, n=3,
                        status="open", created_at=now() - timedelta(days=3)),
        ]
        for sa in sig_alerts:
            db.add(sa)
        print("Signals created.")

        # Submissions — 8 records with varied statuses
        sub_data = [
            (cases[0], "e2b_xml", "FDA", "submitted", now() - timedelta(days=10), now() - timedelta(days=15)),
            (cases[1], "e2b_xml", "EMA", "acknowledged", now() - timedelta(days=5), now() - timedelta(days=12)),
            (cases[4], "medwatch", "FDA", "pending", None, now() + timedelta(days=30)),
            (cases[7], "eudravigilance", "EMA", "submitted", now() - timedelta(days=2), now() - timedelta(days=8)),
            (cases[8], "e2b_xml", "BOTH", "acknowledged", now() - timedelta(days=1), now() - timedelta(days=7)),
            (cases[11], "e2b_xml", "EMA", "pending", None, now() + timedelta(days=5)),
            (cases[14], "medwatch", "FDA", "submitted", now() - timedelta(days=3), now() - timedelta(days=18)),
            (cases[20], "e2b_xml", "FDA", "pending", None, now() + timedelta(days=20)),
        ]
        for case, sub_type, jurisdiction, status, submitted_at, deadline in sub_data:
            sr = SubmissionRecord(
                id=_uuid(), case_id=case.id, submission_type=sub_type,
                jurisdiction=jurisdiction, submitted_at=submitted_at,
                status=status, deadline=deadline, created_at=now()
            )
            db.add(sr)
        print("Submissions created.")

        # Literature Articles — 7 articles with varied relevance
        lit_data = [
            ("37001234", "Nexarelinide phosphate: spontaneous adverse event analysis 2023-2024",
             "Analysis of 847 spontaneous reports for nexarelinide. Most frequent AEs: nausea (18%), headache (12%). PRR for nausea exceeds threshold.",
             "Drug Safety", 0.95, "reviewed"),
            ("37001235", "Cardiovascular safety of cardivexolol: post-marketing data",
             "Post-marketing surveillance of 3,200 patients. Bradycardia incidence 2.1%, hypotension 1.8%. Dose-dependent relationship confirmed.",
             "European Heart Journal", 0.91, "reviewed"),
            ("37001236", "Osteoflexanate and musculoskeletal adverse events: systematic review",
             "Systematic review of 12 RCTs. Myalgia reported in 8% of patients. No rhabdomyolysis cases in controlled setting.",
             "Rheumatology International", 0.87, "pending"),
            ("37001237", "Immunoprolide anaphylaxis risk: FDA FAERS analysis",
             "FAERS database analysis: 23 anaphylaxis cases for immunoprolide. Reporting odds ratio 12.4 (95% CI 6.8-22.6).",
             "Journal of Allergy and Clinical Immunology", 0.98, "icsr_created"),
            ("37001238", "Pharmacovigilance signal detection for nexarelinide in elderly patients",
             "Retrospective cohort study, 1,200 patients over 65. Dizziness rate significantly higher (OR 3.2). Falls risk elevated.",
             "Drugs & Aging", 0.92, "pending"),
            ("37001239", "Statin-associated myopathy: real-world evidence from EudraVigilance",
             "Disproportionality analysis of statin-class myopathy reports. Atorvastatin 20mg shows PRR 4.8 for myalgia. Risk management plan update recommended.",
             "Pharmacoepidemiology and Drug Safety", 0.84, "pending"),
            ("37001240", "Sertraline-associated insomnia: a systematic review of case reports",
             "Review of 89 published case reports. Insomnia onset within first 2 weeks in 71% of cases. Dose titration strategy discussed.",
             "Journal of Clinical Psychiatry", 0.77, "reviewed"),
        ]
        for pmid, title, abstract, journal, score, status in lit_data:
            la = LiteratureArticle(
                id=_uuid(), pmid=pmid, title=title, abstract=abstract,
                journal=journal, relevance_score=score, status=status,
                publication_date=now() - timedelta(days=30),
                created_at=now() - timedelta(days=20)
            )
            db.add(la)
        print("Literature articles created.")

        # Voice ADR reports — clinician voice memos transcribed by Whisper Large v3
        voice_reports_spec = [
            (cases[0],
             "Patient was a 68-year-old male admitted to the emergency department four hours after his "
             "second dose of Nexarelin 25mg. He developed severe nausea and projectile vomiting that did "
             "not respond to ondansetron. Causality assessment: probable. Considering this is unexpected "
             "and serious, we are filing expedited 15-day report. No prior history of GI conditions.",
             "deepinfra", "openai/whisper-large-v3"),
            (cases[5],
             "Seventy-seven-year-old female on Nexarelin presented with acute confusion and dizziness "
             "after dose four. Admitted to neurology overnight. MRI normal. Possible vestibular event. "
             "We need to escalate this to the QPPV. Adding to signal watchlist.",
             "deepinfra", "openai/whisper-large-v3"),
            (cases[8],
             "Clinical trial subject CT-0047 had an anaphylactic reaction thirty minutes after Cardivex "
             "infusion. Tryptase elevated. SUSAR filing required within seven days. Patient stabilized "
             "with IM epinephrine and IV steroids. Withdrew from study.",
             "deepinfra", "openai/whisper-large-v3"),
            (cases[11],
             "Seventy-two-year-old male on Osteoflex with unexpectedly severe myalgia. Creatine kinase "
             "elevated ten times upper limit of normal. Concerning for drug-induced myopathy slash "
             "rhabdomyolysis. Drug discontinued. Hydration started.",
             "deepinfra", "openai/whisper-large-v3"),
            (cases[12],
             "Thirty-eight-year-old patient on Immuno-Pro developed severe generalized rash with urticaria "
             "after the third infusion. We are treating as serious unexpected drug reaction. Need MedDRA "
             "coding for both skin events. Drug suspended pending dermatology consult.",
             "deepinfra", "openai/whisper-large-v3"),
            (cases[16],
             "Fifty-eight-year-old male on Atorvastatin twenty milligrams for six weeks reporting severe "
             "bilateral leg myalgia. CK levels eight times upper limit. Possible statin-induced myopathy. "
             "Drug held. Lipid alternative being evaluated. Adding to safety signal list.",
             "deepinfra", "openai/whisper-large-v3"),
        ]
        for c, transcript, provider, model in voice_reports_spec:
            vr = VoiceADRReport(
                id=_uuid(),
                case_id=c.id,
                reporter_id=pv_user.id,
                voice_file_url=f"blob://pharmavigai-adr/{c.case_number}.wav",
                voice_transcript=transcript,
                transcript_status="completed",
                provider=provider,
                model=model,
                audio_duration_seconds=42 + len(transcript) // 30,
                created_at=now() - timedelta(days=2, hours=len(transcript) % 12),
            )
            db.add(vr)
        print(f"Voice ADR reports created: {len(voice_reports_spec)}")

        # Audit log entries — populate case timelines + AI activity
        audit_entries = []
        for i, case in enumerate(cases[:12]):
            base = case.created_at + timedelta(hours=2)
            audit_entries.append(AuditLog(
                actor_id=pv_user.id,
                action="CREATE_CASE",
                entity_type="case",
                entity_id=case.id,
                new_value=f"case_number={case.case_number}",
                created_at=base,
            ))
            audit_entries.append(AuditLog(
                actor_id=pv_user.id,
                action="AI_AUTO_CODE",
                entity_type="case",
                entity_id=case.id,
                new_value=f"meddra_terms_extracted=2 confidence_mean=0.92",
                reason_for_change="GPT-4o NER + MedDRA matcher",
                created_at=base + timedelta(hours=3),
            ))
            if case.status in ("submitted", "in_review"):
                audit_entries.append(AuditLog(
                    actor_id=pv_user.id,
                    action="UPDATE_STATUS",
                    entity_type="case",
                    entity_id=case.id,
                    old_value="new",
                    new_value="in_review",
                    reason_for_change="Triage by safety scientist",
                    created_at=base + timedelta(days=1),
                ))
            if case.status == "submitted":
                audit_entries.append(AuditLog(
                    actor_id=users[2].id,
                    action="UPDATE_STATUS",
                    entity_type="case",
                    entity_id=case.id,
                    old_value="in_review",
                    new_value="submitted",
                    reason_for_change="QPPV approved for regulatory submission",
                    created_at=base + timedelta(days=2),
                ))
        for entry in audit_entries:
            db.add(entry)
        print(f"Audit log entries: {len(audit_entries)}")

        await db.commit()
        print("\nAll seed data committed successfully!")
        print(f"  Users: {len(users)}")
        print(f"  Products: {len(products_data)}")
        print(f"  Cases: {len(cases)}")
        print(f"  Signal Alerts: {len(sig_alerts)}")
        print(f"  Submissions: {len(sub_data)}")
        print(f"  Literature: {len(lit_data)}")
        print(f"  Voice ADR: {len(voice_reports_spec)}")
        print(f"  Audit log: {len(audit_entries)}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
