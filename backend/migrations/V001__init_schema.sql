-- PharmaVig AI — Initial Schema (PostgreSQL)
-- V001__init_schema.sql

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Users
CREATE TABLE IF NOT EXISTS users (
    id            VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    email         VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name     VARCHAR(255) NOT NULL,
    role          VARCHAR(50) NOT NULL DEFAULT 'pv_officer',
    organization  VARCHAR(255),
    account_status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Products
CREATE TABLE IF NOT EXISTS products (
    id                   VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    name                 VARCHAR(255) NOT NULL,
    active_ingredient    VARCHAR(255) NOT NULL,
    authorization_number VARCHAR(100),
    sponsor_company      VARCHAR(255),
    smpc_events_json     TEXT,
    is_active            BOOLEAN NOT NULL DEFAULT TRUE,
    created_at           TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Cases
CREATE TABLE IF NOT EXISTS cases (
    id                  VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    case_number         VARCHAR(50) UNIQUE NOT NULL,
    product_id          VARCHAR(36) NOT NULL REFERENCES products(id),
    source_type         VARCHAR(30) NOT NULL,
    received_date       TIMESTAMP NOT NULL DEFAULT NOW(),
    seriousness         VARCHAR(20) NOT NULL DEFAULT 'non_serious',
    expectedness        VARCHAR(20) NOT NULL DEFAULT 'unexpected',
    reporting_category  VARCHAR(30) NOT NULL DEFAULT 'periodic',
    submission_deadline TIMESTAMP,
    narrative           TEXT,
    status              VARCHAR(20) NOT NULL DEFAULT 'new',
    created_by          VARCHAR(36) NOT NULL REFERENCES users(id),
    created_at          TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Case Codings
CREATE TABLE IF NOT EXISTS case_codings (
    id            VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    case_id       VARCHAR(36) NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    verbatim_term VARCHAR(500) NOT NULL,
    pt_code       VARCHAR(20),
    pt_text       VARCHAR(500),
    hlt_text      VARCHAR(500),
    soc_text      VARCHAR(500),
    confidence    FLOAT,
    coder_type    VARCHAR(10) NOT NULL DEFAULT 'ai',
    coded_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

-- MedDRA Terms
CREATE TABLE IF NOT EXISTS meddra_terms (
    id              VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    pt_code         VARCHAR(20) UNIQUE NOT NULL,
    pt_text         VARCHAR(500) NOT NULL,
    hlt_code        VARCHAR(20),
    hlt_text        VARCHAR(500),
    soc_code        VARCHAR(20),
    soc_text        VARCHAR(500),
    status          VARCHAR(15) NOT NULL DEFAULT 'current',
    meddra_version  VARCHAR(10) NOT NULL DEFAULT '26.1'
);

-- Seed 10 sample MedDRA terms
INSERT INTO meddra_terms (pt_code, pt_text, hlt_code, hlt_text, soc_code, soc_text) VALUES
('10028813', 'Nausea',                 '10028822', 'Nausea and vomiting symptoms',              '10017947', 'Gastrointestinal disorders'),
('10047700', 'Vomiting',              '10028822', 'Nausea and vomiting symptoms',              '10017947', 'Gastrointestinal disorders'),
('10019211', 'Headache',              '10019233', 'Headaches NEC',                             '10029205', 'Nervous system disorders'),
('10013573', 'Dizziness',             '10013578', 'Dizziness and giddiness',                   '10029205', 'Nervous system disorders'),
('10037844', 'Rash',                  '10037871', 'Rashes, eruptions and exanthems NEC',       '10040785', 'Skin and subcutaneous tissue disorders'),
('10016256', 'Fatigue',               '10003366', 'Asthenic conditions',                       '10018065', 'General disorders and administration site conditions'),
('10012735', 'Diarrhoea',             '10012736', 'Diarrhoea (excl infective)',                 '10017947', 'Gastrointestinal disorders'),
('10002198', 'Anaphylactic reaction', '10002218', 'Anaphylactic and anaphylactoid reactions',  '10021428', 'Immune system disorders'),
('10013968', 'Dyspnoea',              '10006474', 'Breathing abnormalities',                   '10038738', 'Respiratory, thoracic and mediastinal disorders'),
('10028411', 'Myalgia',               '10028420', 'Muscle pains',                              '10028395', 'Musculoskeletal and connective tissue disorders')
ON CONFLICT (pt_code) DO NOTHING;

-- Signal Metrics
CREATE TABLE IF NOT EXISTS signal_metrics (
    id           VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    product_id   VARCHAR(36) NOT NULL REFERENCES products(id),
    pt_code      VARCHAR(20) NOT NULL,
    case_count   INTEGER NOT NULL DEFAULT 0,
    prr          FLOAT,
    ror          FLOAT,
    ror_lower_ci FLOAT,
    ror_upper_ci FLOAT,
    threshold_met VARCHAR(5) NOT NULL DEFAULT 'no',
    computed_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Signal Alerts
CREATE TABLE IF NOT EXISTS signal_alerts (
    id             VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    product_id     VARCHAR(36) NOT NULL REFERENCES products(id),
    pt_code        VARCHAR(20) NOT NULL,
    pt_text        VARCHAR(500) NOT NULL,
    first_detected TIMESTAMP NOT NULL DEFAULT NOW(),
    prr            FLOAT,
    ror            FLOAT,
    n              INTEGER NOT NULL DEFAULT 0,
    status         VARCHAR(20) NOT NULL DEFAULT 'open',
    created_at     TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Submission Records
CREATE TABLE IF NOT EXISTS submission_records (
    id               VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    case_id          VARCHAR(36) NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    submission_type  VARCHAR(30) NOT NULL DEFAULT 'e2b_xml',
    jurisdiction     VARCHAR(10) NOT NULL DEFAULT 'FDA',
    submitted_at     TIMESTAMP,
    status           VARCHAR(20) NOT NULL DEFAULT 'pending',
    deadline         TIMESTAMP,
    created_at       TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Literature Articles
CREATE TABLE IF NOT EXISTS literature_articles (
    id               VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    pmid             VARCHAR(50) UNIQUE NOT NULL,
    title            VARCHAR(1000) NOT NULL,
    abstract         TEXT,
    journal          VARCHAR(500),
    publication_date TIMESTAMP,
    relevance_score  FLOAT,
    status           VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at       TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Audit Log
CREATE TABLE IF NOT EXISTS audit_log (
    id               BIGSERIAL PRIMARY KEY,
    actor_id         VARCHAR(36),
    action           VARCHAR(100) NOT NULL,
    entity_type      VARCHAR(100),
    entity_id        VARCHAR(100),
    old_value        TEXT,
    new_value        TEXT,
    reason_for_change TEXT,
    created_at       TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_cases_product      ON cases(product_id);
CREATE INDEX IF NOT EXISTS idx_cases_status        ON cases(status);
CREATE INDEX IF NOT EXISTS idx_codings_case        ON case_codings(case_id);
CREATE INDEX IF NOT EXISTS idx_codings_pt_code     ON case_codings(pt_code);
CREATE INDEX IF NOT EXISTS idx_signal_alerts_prod  ON signal_alerts(product_id);
CREATE INDEX IF NOT EXISTS idx_submissions_case    ON submission_records(case_id);
CREATE INDEX IF NOT EXISTS idx_audit_entity        ON audit_log(entity_type, entity_id);
