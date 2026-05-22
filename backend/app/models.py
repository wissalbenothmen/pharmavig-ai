import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey,
    Integer, String, Text, UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(
        String(50),
        nullable=False,
        default="pv_officer",
    )  # pv_officer|safety_scientist|regulatory_affairs|medical_monitor|qppv|db_manager|lit_analyst|it_admin
    organization = Column(String(255), nullable=True)
    account_status = Column(String(20), nullable=False, default="active")  # active|suspended
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    cases = relationship("Case", back_populates="creator", foreign_keys="Case.created_by")


class Product(Base):
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(255), nullable=False)
    active_ingredient = Column(String(255), nullable=False)
    authorization_number = Column(String(100), nullable=True)
    sponsor_company = Column(String(255), nullable=True)
    smpc_events_json = Column(Text, nullable=True)  # JSON list of expected events
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    cases = relationship("Case", back_populates="product")
    signal_metrics = relationship("SignalMetric", back_populates="product")
    signal_alerts = relationship("SignalAlert", back_populates="product")


class Case(Base):
    __tablename__ = "cases"

    id = Column(String(36), primary_key=True, default=_uuid)
    case_number = Column(String(50), unique=True, nullable=False, index=True)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    source_type = Column(String(30), nullable=False)  # spontaneous|literature|social_media|ehr|clinical_trial
    received_date = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    seriousness = Column(String(20), nullable=False, default="non_serious")  # serious|non_serious
    expectedness = Column(String(20), nullable=False, default="unexpected")  # expected|unexpected
    reporting_category = Column(String(30), nullable=False, default="periodic")  # expedited_7day|expedited_15day|periodic
    submission_deadline = Column(DateTime, nullable=True)
    narrative = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="new")  # new|in_review|submitted|closed
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    product = relationship("Product", back_populates="cases")
    creator = relationship("User", back_populates="cases", foreign_keys=[created_by])
    codings = relationship("CaseCoding", back_populates="case", cascade="all, delete-orphan")
    submissions = relationship("SubmissionRecord", back_populates="case", cascade="all, delete-orphan")


class CaseCoding(Base):
    __tablename__ = "case_codings"

    id = Column(String(36), primary_key=True, default=_uuid)
    case_id = Column(String(36), ForeignKey("cases.id"), nullable=False)
    verbatim_term = Column(String(500), nullable=False)
    pt_code = Column(String(20), nullable=True)
    pt_text = Column(String(500), nullable=True)
    hlt_text = Column(String(500), nullable=True)
    soc_text = Column(String(500), nullable=True)
    confidence = Column(Float, nullable=True)
    coder_type = Column(String(10), nullable=False, default="ai")  # exact|fuzzy|ai
    coded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    case = relationship("Case", back_populates="codings")


class MedDRATerm(Base):
    __tablename__ = "meddra_terms"

    id = Column(String(36), primary_key=True, default=_uuid)
    pt_code = Column(String(20), unique=True, nullable=False, index=True)
    pt_text = Column(String(500), nullable=False)
    hlt_code = Column(String(20), nullable=True)
    hlt_text = Column(String(500), nullable=True)
    soc_code = Column(String(20), nullable=True)
    soc_text = Column(String(500), nullable=True)
    status = Column(String(15), nullable=False, default="current")  # current|non_current
    meddra_version = Column(String(10), nullable=False, default="26.1")


class SignalMetric(Base):
    __tablename__ = "signal_metrics"

    id = Column(String(36), primary_key=True, default=_uuid)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    pt_code = Column(String(20), nullable=False)
    case_count = Column(Integer, nullable=False, default=0)
    prr = Column(Float, nullable=True)
    ror = Column(Float, nullable=True)
    ror_lower_ci = Column(Float, nullable=True)
    ror_upper_ci = Column(Float, nullable=True)
    threshold_met = Column(String(5), nullable=False, default="no")  # yes|no
    computed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    product = relationship("Product", back_populates="signal_metrics")


class SignalAlert(Base):
    __tablename__ = "signal_alerts"

    id = Column(String(36), primary_key=True, default=_uuid)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    pt_code = Column(String(20), nullable=False)
    pt_text = Column(String(500), nullable=False)
    first_detected = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    prr = Column(Float, nullable=True)
    ror = Column(Float, nullable=True)
    n = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="open")  # open|under_review|validated|refuted|closed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    product = relationship("Product", back_populates="signal_alerts")


class SubmissionRecord(Base):
    __tablename__ = "submission_records"

    id = Column(String(36), primary_key=True, default=_uuid)
    case_id = Column(String(36), ForeignKey("cases.id"), nullable=False)
    submission_type = Column(String(30), nullable=False, default="e2b_xml")  # e2b_xml|medwatch|eudravigilance
    jurisdiction = Column(String(10), nullable=False, default="FDA")  # FDA|EMA|BOTH
    submitted_at = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="pending")  # pending|submitted|acknowledged|failed
    deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    case = relationship("Case", back_populates="submissions")


class LiteratureArticle(Base):
    __tablename__ = "literature_articles"

    id = Column(String(36), primary_key=True, default=_uuid)
    pmid = Column(String(50), unique=True, nullable=False)
    title = Column(String(1000), nullable=False)
    abstract = Column(Text, nullable=True)
    journal = Column(String(500), nullable=True)
    publication_date = Column(DateTime, nullable=True)
    relevance_score = Column(Float, nullable=True)
    status = Column(String(20), nullable=False, default="pending")  # pending|reviewed|icsr_created|irrelevant
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    actor_id = Column(String(36), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=True)
    entity_id = Column(String(100), nullable=True)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    reason_for_change = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))


class VoiceADRReport(Base):
    """Phase A — clinician voice ADR (adverse drug reaction) report tied to a Case.

    Voice description of an adverse event the case worker is recording; transcribed
    by Whisper Large v3 so MedDRA coding + signal detection can be cross-validated
    against the case's existing CaseCoding rows and the product's signal metrics.
    """
    __tablename__ = "voice_adr_reports"

    id = Column(String(36), primary_key=True, default=_uuid)
    case_id = Column(String(36), ForeignKey("cases.id"), nullable=False, index=True)
    reporter_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    voice_file_url = Column(String(500), nullable=True)
    voice_transcript = Column(Text, nullable=True)
    transcript_status = Column(String(50), nullable=False, default="pending")
    provider = Column(String(50), nullable=True)
    model = Column(String(100), nullable=True)
    audio_duration_seconds = Column(Integer, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), index=True)
