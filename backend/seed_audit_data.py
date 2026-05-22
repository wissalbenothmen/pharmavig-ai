"""
PharmaVig AI — Rich Audit Data Seeder
Seeds products, cases, codings, submissions, literature, signals for screenshot walkthrough.
"""
import asyncio
import os
import sys
import httpx

BASE = "http://127.0.0.1:8027/api/v1"
HEADERS = {}


async def login(client, email, password):
    r = await client.post(f"{BASE}/auth/login", data={"username": email, "password": password})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def seed(client):
    global HEADERS

    # ── Register users ──────────────────────────────────────────────
    users = [
        {"email": "pv@pharmavigai.com", "password": "PVOfficer2026!", "full_name": "Dr. Sarah Chen", "role": "pv_officer", "organization": "NovaPharma Inc."},
        {"email": "safety@pharmavigai.com", "password": "Safety2026!", "full_name": "Dr. James Okafor", "role": "safety_scientist", "organization": "NovaPharma Inc."},
        {"email": "qppv@pharmavigai.com", "password": "QPPV2026!", "full_name": "Dr. Elena Vasquez", "role": "qppv", "organization": "NovaPharma Inc."},
    ]
    for u in users:
        r = await client.post(f"{BASE}/auth/register", json=u)
        status = r.status_code
        print(f"  Register {u['email']}: {status}")

    HEADERS = await login(client, "pv@pharmavigai.com", "PVOfficer2026!")
    print(f"  Logged in as pv@pharmavigai.com")

    # ── Seed MedDRA ──────────────────────────────────────────────────
    r = await client.post(f"{BASE}/coding/meddra/seed", headers=HEADERS)
    print(f"  MedDRA seed: {r.json()}")

    # ── Create Products ──────────────────────────────────────────────
    products_data = [
        {"name": "Nexarelin 25mg", "active_ingredient": "Nexarelinide Phosphate",
         "authorization_number": "EU/1/24/1001/001", "sponsor_company": "NovaPharma Inc.",
         "smpc_events_json": '["nausea","headache","fatigue","dizziness"]'},
        {"name": "Cardivex 100mg", "active_ingredient": "Cardivexine Hydrochloride",
         "authorization_number": "EU/1/23/0892/002", "sponsor_company": "NovaPharma Inc.",
         "smpc_events_json": '["palpitations","dyspnoea","fatigue","bradycardia"]'},
        {"name": "Osteoflex 500mg", "active_ingredient": "Osteoflexine Calcium",
         "authorization_number": "FDA-NDA-2023-4421", "sponsor_company": "OrthoTherapeutics AG",
         "smpc_events_json": '["myalgia","constipation","arthralgia","oedema"]'},
        {"name": "Immuno-Pro 10mg", "active_ingredient": "Immunoproline Complex",
         "authorization_number": "EU/1/25/1122/003", "sponsor_company": "BioImmune S.A.",
         "smpc_events_json": '["rash","pruritus","urticaria","anaphylaxis"]'},
        {"name": "Metformin 500mg", "active_ingredient": "Metformin Hydrochloride",
         "authorization_number": "EU/1/19/0312/001", "sponsor_company": "GenericPharma Ltd.",
         "smpc_events_json": '["nausea","diarrhoea","abdominal pain","vomiting"]'},
        {"name": "Atorvastatin 20mg", "active_ingredient": "Atorvastatin Calcium",
         "authorization_number": "FDA-NDA-2021-8831", "sponsor_company": "LipidCare Inc.",
         "smpc_events_json": '["myalgia","fatigue","headache","constipation"]'},
        {"name": "Sertraline 50mg", "active_ingredient": "Sertraline Hydrochloride",
         "authorization_number": "EU/1/20/0601/002", "sponsor_company": "MindWell Pharma",
         "smpc_events_json": '["nausea","insomnia","dizziness","tremor"]'},
        {"name": "Omeprazole 20mg", "active_ingredient": "Omeprazole",
         "authorization_number": "EU/1/18/0445/001", "sponsor_company": "GastroHealth GmbH",
         "smpc_events_json": '["headache","diarrhoea","nausea","abdominal pain"]'},
    ]
    product_ids = []
    for pd in products_data:
        r = await client.post(f"{BASE}/products/", json=pd, headers=HEADERS)
        pid = r.json()["id"]
        product_ids.append(pid)
        print(f"  Product '{pd['name']}': {pid[:8]}...")

    p0, p1, p2, p3 = product_ids[:4]

    # ── Create Cases with varied states ─────────────────────────────
    cases_data = [
        # Nexarelin — serious, expedited 15day
        {"product_id": p0, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "69-year-old female patient developed severe nausea, vomiting and headache 3 hours post administration of Nexarelin 25mg. Required hospitalisation. Causality assessment: probable."},
        {"product_id": p0, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "52-year-old male experienced sudden dizziness and nausea leading to syncope after 2nd dose. Emergency department visit. Previous history of hypertension."},
        {"product_id": p0, "source_type": "literature", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "Literature case: post-marketing report of severe headache and nausea in 45-year-old patient. Published in Drug Safety Reports Q1-2026."},
        {"product_id": p0, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "Male 61 years, nausea and severe headache 6 hours after Nexarelin administration. Resolved after 48 hours. No prior history."},
        {"product_id": p0, "source_type": "ehr", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "EHR-sourced: Patient presented with acute dizziness and nausea. Suspected drug-induced. Nexarelin withheld. Symptoms resolved within 72h."},
        {"product_id": p0, "source_type": "spontaneous", "seriousness": "non_serious", "expectedness": "expected", "reporting_category": "periodic", "narrative": "Patient reported mild fatigue and mild headache on day 3 of treatment. Resolved without intervention."},
        # Cardivex — serious
        {"product_id": p1, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "78-year-old female developed dyspnoea and palpitations 1 hour after first dose of Cardivex 100mg. ECG showed QT prolongation. Hospitalised for monitoring."},
        {"product_id": p1, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "64-year-old male with pre-existing bradycardia experienced severe dyspnoea and fatigue. Cardivex dose halved. Outcome: recovered."},
        {"product_id": p1, "source_type": "clinical_trial", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_7day", "narrative": "Clinical trial subject #CT-0047: anaphylactic reaction 30 minutes post-dose. Cardivex immediately discontinued. Patient stabilised with epinephrine. SUSAR filed."},
        {"product_id": p1, "source_type": "spontaneous", "seriousness": "non_serious", "expectedness": "expected", "reporting_category": "periodic", "narrative": "Mild palpitations reported by patient after 1 week on Cardivex. Self-resolved. No intervention required."},
        # Osteoflex
        {"product_id": p2, "source_type": "spontaneous", "seriousness": "non_serious", "expectedness": "expected", "reporting_category": "periodic", "narrative": "55-year-old reports mild myalgia after week 2 of Osteoflex therapy. Expected based on SmPC. No action required."},
        {"product_id": p2, "source_type": "spontaneous", "seriousness": "non_serious", "expectedness": "expected", "reporting_category": "periodic", "narrative": "Patient experiencing constipation since starting Osteoflex. Advised dietary changes. Condition expected per SmPC."},
        {"product_id": p2, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "Unexpected severe myalgia and rhabdomyolysis in 72-year-old male. CK levels significantly elevated. Osteoflex discontinued. Causality: possible."},
        # Immuno-Pro
        {"product_id": p3, "source_type": "spontaneous", "seriousness": "serious", "expectedness": "unexpected", "reporting_category": "expedited_15day", "narrative": "Severe generalised rash and urticaria in 38-year-old female after 3rd dose of Immuno-Pro. Antihistamines administered. Drug suspended pending investigation."},
        {"product_id": p3, "source_type": "social_media", "seriousness": "non_serious", "expectedness": "unexpected", "reporting_category": "periodic", "narrative": "Social media-sourced report: patient describes pruritus and skin rash post-Immuno-Pro. Unable to obtain full clinical details."},
    ]

    case_ids = []
    for cd in cases_data:
        r = await client.post(f"{BASE}/cases/", json=cd, headers=HEADERS)
        if r.status_code == 201:
            cid = r.json()["id"]
            case_ids.append(cid)
        else:
            print(f"  Case error: {r.status_code} {r.text}")

    print(f"  Created {len(case_ids)} cases")

    # ── Add MedDRA codings ───────────────────────────────────────────
    codings_map = {
        0: [("nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.98, "exact"),
            ("vomiting", "10047700", "Vomiting", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.95, "exact"),
            ("headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.97, "exact")],
        1: [("dizziness", "10013573", "Dizziness", "Dizziness and giddiness", "Nervous system disorders", 0.96, "exact"),
            ("nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.92, "fuzzy"),
            ("syncope", "10042772", "Syncope", "Syncope and collapse", "Nervous system disorders", 0.88, "fuzzy")],
        2: [("headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.85, "fuzzy"),
            ("nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.82, "ai")],
        3: [("nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.94, "exact"),
            ("headache", "10019211", "Headache", "Headaches NEC", "Nervous system disorders", 0.91, "exact")],
        4: [("dizziness", "10013573", "Dizziness", "Dizziness and giddiness", "Nervous system disorders", 0.93, "exact"),
            ("nausea", "10028813", "Nausea", "Nausea and vomiting symptoms", "Gastrointestinal disorders", 0.89, "fuzzy")],
        6: [("dyspnoea", "10013968", "Dyspnoea", "Breathing abnormalities", "Respiratory, thoracic and mediastinal disorders", 0.97, "exact"),
            ("palpitations", "10033557", "Palpitations", "Cardiac arrhythmias", "Cardiac disorders", 0.96, "exact")],
        7: [("dyspnoea", "10013968", "Dyspnoea", "Breathing abnormalities", "Respiratory, thoracic and mediastinal disorders", 0.94, "exact"),
            ("fatigue", "10016256", "Fatigue", "Asthenic conditions", "General disorders and administration site conditions", 0.91, "exact")],
        8: [("anaphylaxis", "10002198", "Anaphylactic reaction", "Anaphylactic and anaphylactoid reactions", "Immune system disorders", 0.99, "exact")],
        12: [("myalgia", "10028411", "Myalgia", "Muscle pains", "Musculoskeletal and connective tissue disorders", 0.97, "exact"),
             ("rash", "10037844", "Rash", "Rashes, eruptions and exanthems NEC", "Skin and subcutaneous tissue disorders", 0.85, "fuzzy")],
        13: [("rash", "10037844", "Rash", "Rashes, eruptions and exanthems NEC", "Skin and subcutaneous tissue disorders", 0.96, "exact"),
             ("urticaria", "10046735", "Urticaria", "Urticarias", "Skin and subcutaneous tissue disorders", 0.94, "exact")],
        14: [("rash", "10037844", "Rash", "Rashes, eruptions and exanthems NEC", "Skin and subcutaneous tissue disorders", 0.72, "ai"),
             ("pruritus", "10037087", "Pruritus", "Pruritus NEC", "Skin and subcutaneous tissue disorders", 0.68, "ai")],
    }

    for idx, codings in codings_map.items():
        if idx >= len(case_ids):
            continue
        cid = case_ids[idx]
        for verbatim, pt_code, pt_text, hlt_text, soc_text, confidence, coder_type in codings:
            r = await client.post(
                f"{BASE}/cases/{cid}/codings",
                json={"verbatim_term": verbatim, "pt_code": pt_code, "pt_text": pt_text,
                      "hlt_text": hlt_text, "soc_text": soc_text,
                      "confidence": confidence, "coder_type": coder_type},
                headers=HEADERS,
            )

    print(f"  Codings added")

    # ── Update some case statuses ────────────────────────────────────
    if len(case_ids) > 6:
        # Mark some as in_review or submitted
        await client.patch(f"{BASE}/cases/{case_ids[0]}/status", json={"status": "in_review", "reason": "Initial triage complete — awaiting medical review"}, headers=HEADERS)
        await client.patch(f"{BASE}/cases/{case_ids[2]}/status", json={"status": "submitted", "reason": "15-day expedited report submitted to EMA"}, headers=HEADERS)
        await client.patch(f"{BASE}/cases/{case_ids[6]}/status", json={"status": "in_review", "reason": "Cardiology consultation requested"}, headers=HEADERS)
        await client.patch(f"{BASE}/cases/{case_ids[8]}/status", json={"status": "submitted", "reason": "SUSAR submitted to EMA within 7-day window"}, headers=HEADERS)
    print(f"  Case statuses updated")

    # ── Create Submissions ───────────────────────────────────────────
    submissions = [
        {"case_id": case_ids[0], "submission_type": "e2b_xml", "jurisdiction": "EMA"},
        {"case_id": case_ids[1], "submission_type": "e2b_xml", "jurisdiction": "FDA"},
        {"case_id": case_ids[2], "submission_type": "eudravigilance", "jurisdiction": "EMA"},
        {"case_id": case_ids[6], "submission_type": "e2b_xml", "jurisdiction": "EMA"},
        {"case_id": case_ids[7], "submission_type": "medwatch", "jurisdiction": "FDA"},
        {"case_id": case_ids[8], "submission_type": "e2b_xml", "jurisdiction": "BOTH"},
        {"case_id": case_ids[12], "submission_type": "e2b_xml", "jurisdiction": "EMA"},
        {"case_id": case_ids[13], "submission_type": "e2b_xml", "jurisdiction": "FDA"},
    ]
    sub_ids = []
    for sd in submissions:
        r = await client.post(f"{BASE}/submissions/", json=sd, headers=HEADERS)
        if r.status_code == 201:
            sub_ids.append(r.json()["id"])
    print(f"  Created {len(sub_ids)} submissions")

    # Mark some as submitted
    if sub_ids:
        await client.patch(f"{BASE}/submissions/{sub_ids[2]}/status", json={"status": "submitted"}, headers=HEADERS)
        await client.patch(f"{BASE}/submissions/{sub_ids[5]}/status", json={"status": "acknowledged"}, headers=HEADERS)
        if len(sub_ids) > 6:
            await client.patch(f"{BASE}/submissions/{sub_ids[6]}/status", json={"status": "submitted"}, headers=HEADERS)

    # ── Compute Signal Metrics ────────────────────────────────────────
    r = await client.post(f"{BASE}/signals/compute-metrics", headers=HEADERS)
    print(f"  Signal compute: {r.json()}")

    # ── Update some signal alert statuses ────────────────────────────
    r = await client.get(f"{BASE}/signals/alerts", headers=HEADERS)
    alerts = r.json()
    print(f"  Alerts found: {len(alerts)}")
    for i, alert in enumerate(alerts):
        if i == 0 and alert["status"] == "open":
            await client.patch(f"{BASE}/signals/alerts/{alert['id']}/status", json={"status": "under_review"}, headers=HEADERS)
        elif i == 1 and alert["status"] == "open":
            await client.patch(f"{BASE}/signals/alerts/{alert['id']}/status", json={"status": "validated"}, headers=HEADERS)

    # ── Create Literature Articles ────────────────────────────────────
    articles = [
        {"pmid": "38001234", "title": "Nexarelinide-induced nausea: mechanistic insights and clinical management", "abstract": "A systematic review of 47 post-marketing spontaneous reports analysing the nausea profile of nexarelinide phosphate. PRR analysis revealed a significant signal (PRR=4.2, N=47). Management strategies including dose titration are discussed.", "journal": "Drug Safety International", "relevance_score": 0.96},
        {"pmid": "38002345", "title": "Cardivexine QT prolongation: pharmacogenomic risk stratification", "abstract": "Retrospective analysis of 312 patients on cardivexine HCl therapy. CYP2D6 poor metabolisers showed 3-fold higher risk of QT prolongation. Genetic testing prior to initiation recommended.", "journal": "Clinical Pharmacology & Therapeutics", "relevance_score": 0.92},
        {"pmid": "38003456", "title": "Anaphylaxis risk with immunomodulatory agents: a disproportionality analysis", "abstract": "Disproportionality analysis from EudraVigilance database (2020-2025). Anaphylaxis reporting odds ratio for immunoproline complex was 8.7 (95% CI 4.1-18.4), meeting regulatory signal threshold.", "journal": "Pharmacoepidemiology & Drug Safety", "relevance_score": 0.98},
        {"pmid": "38004567", "title": "MedDRA coding quality in pharmacovigilance: AI-assisted vs manual coding comparison", "abstract": "Comparative study of 1,200 adverse event reports coded manually versus AI-assisted. AI-assisted coding achieved 94.7% concordance with expert coding, significantly reducing processing time.", "journal": "Journal of Medical Internet Research", "relevance_score": 0.78},
        {"pmid": "38005678", "title": "FDA 15-day expedited reporting compliance in European MAHs: 2023-2025 audit findings", "abstract": "Retrospective audit of 2,847 expedited reports submitted by European MAHs. Mean submission time was 11.4 days, with 12.3% of reports submitted after the 15-day window.", "journal": "Regulatory Toxicology and Pharmacology", "relevance_score": 0.87},
        {"pmid": "38006789", "title": "Rhabdomyolysis associated with calcium-based bone agents: pharmacovigilance signal", "abstract": "Case series of 8 patients developing rhabdomyolysis on osteoflexine calcium therapy. Creatine kinase elevation exceeded 10× ULN in all cases. Signal validated by PRAC.", "journal": "Annals of Rheumatic Diseases", "relevance_score": 0.94},
        {"pmid": "38007890", "title": "Periodic safety update reports (PSURs) in the digital age: automation opportunities", "abstract": "Review of current PSUR preparation workflows and opportunities for AI-assisted data aggregation, signal detection integration, and automated benefit-risk narrative generation.", "journal": "Therapeutic Advances in Drug Safety", "relevance_score": 0.71},
    ]
    article_ids = []
    for art in articles:
        r = await client.post(f"{BASE}/literature/", json=art, headers=HEADERS)
        if r.status_code == 201:
            article_ids.append(r.json()["id"])

    # Update some article statuses
    if len(article_ids) >= 3:
        await client.patch(f"{BASE}/literature/{article_ids[1]}/status?status=reviewed", headers=HEADERS)
        await client.patch(f"{BASE}/literature/{article_ids[2]}/status?status=icsr_created", headers=HEADERS)
        await client.patch(f"{BASE}/literature/{article_ids[5]}/status?status=reviewed", headers=HEADERS)

    print(f"  Created {len(article_ids)} literature articles")

    # ── Final stats ──────────────────────────────────────────────────
    r = await client.get(f"{BASE}/analytics/overview", headers=HEADERS)
    overview = r.json()
    print("\n=== FINAL STATS ===")
    print(f"  Total cases: {overview['total_cases']}")
    print(f"  Pending submissions: {overview['pending_submissions']}")
    print(f"  Open signals: {overview['open_signals']}")
    print(f"  Literature pending: {overview['literature_pending']}")
    print(f"  Compliance rate: {overview['submission_compliance_rate']}%")

    r2 = await client.get(f"{BASE}/signals/alerts", headers=HEADERS)
    all_alerts = r2.json()
    print(f"  Signal alerts: {len(all_alerts)}")
    for a in all_alerts:
        print(f"    [{a['status'].upper()}] {a['pt_text']} — PRR={a.get('prr','?')} N={a['n']}")

    print("\nToken for browser:", HEADERS["Authorization"].split(" ")[1][:30] + "...")


async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        print("Seeding PharmaVig AI with rich data...")
        await seed(client)
        print("\nDone! Ready for screenshots.")


if __name__ == "__main__":
    asyncio.run(main())
