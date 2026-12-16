import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Text, Enum, Numeric,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
from app.core.database import Base


def _uuid():
    return str(uuid.uuid4())


def _now():
    return datetime.now(timezone.utc)


class LegalForm(str, enum.Enum):
    natural_person = "natural_person"      # شخص طبيعي
    eurl = "eurl"
    sarl = "sarl"
    spa = "spa"
    snc = "snc"
    scs = "scs"
    civil_company = "civil_company"        # شركة مدنية مهنية
    cooperative = "cooperative"            # تعاونية


class TaxRegime(str, enum.Enum):
    ifu = "ifu"
    bnc_simplifie = "bnc_simplifie"
    reel = "reel"


class CompanyRole(str, enum.Enum):
    owner = "owner"
    manager = "manager"
    member = "member"


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_now)

    memberships = relationship("CompanyMember", back_populates="user")


class Company(Base):
    __tablename__ = "companies"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    legal_form = Column(Enum(LegalForm), nullable=False)
    tax_regime = Column(Enum(TaxRegime), nullable=False)
    nif = Column(String, nullable=True)           # رقم التعريف الجبائي
    rc_number = Column(String, nullable=True)      # السجل التجاري
    address = Column(String, nullable=True)
    capital = Column(Numeric, nullable=True)
    # Path-specific fields that do not apply to every company (e.g. BNC
    # profession/specialty/license number, or Réel legal-entity partners and
    # worker counts). Kept flexible on purpose instead of many nullable
    # columns, since which fields matter depends entirely on the path/legal
    # form -- exactly the "don't make every field required for everyone" rule.
    extra_info = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=_now)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now)

    members = relationship("CompanyMember", back_populates="company", cascade="all, delete-orphan")
    activities = relationship("CompanyActivity", back_populates="company", cascade="all, delete-orphan")


class CompanyMember(Base):
    """The real, server-enforced permission table: who can act on which company."""
    __tablename__ = "company_members"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    company_id = Column(UUID(as_uuid=False), ForeignKey("companies.id"), nullable=False)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    role = Column(Enum(CompanyRole), nullable=False)
    invited_at = Column(DateTime(timezone=True), default=_now)
    accepted_at = Column(DateTime(timezone=True), nullable=True)

    company = relationship("Company", back_populates="members")
    user = relationship("User", back_populates="memberships")
    __table_args__ = (UniqueConstraint("company_id", "user_id", name="uq_company_user"),)


class Activity(Base):
    """Activity taxonomy: Tax Regime(s) -> Domain -> Category -> Specific Activity -> Code.
    Seeded from the official ANAE auto-entrepreneur list (activities.anae.dz) where
    an official code exists; other domains/categories are added the same way once
    their own official source is verified (see docs/activity-sources.md)."""
    __tablename__ = "activities"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    code = Column(String, nullable=True, index=True)     # official code, if one exists
    # 'commerce' | 'industrial' | 'service' | 'contracting' | 'mixed' | 'other'
    # | 'profession' (BNC) | 'auto_entrepreneur' (ANAE) -- lets each onboarding
    # path show only the activities meant for it, from one shared table.
    activity_kind = Column(String, nullable=False, default="commerce")
    domain = Column(String, nullable=False)
    category = Column(String, nullable=True)
    subcategory = Column(String, nullable=True)
    name_ar = Column(String, nullable=False)
    name_fr = Column(String, nullable=True)
    name_en = Column(String, nullable=True)
    applicable_regimes = Column(ARRAY(String), nullable=False, default=list)  # e.g. ['ifu','reel']
    source = Column(String, nullable=True)   # citation, e.g. "activities.anae.dz, domaine 020000"
    verified = Column(Boolean, default=False)  # False = needs accountant/legal review before relying on it


class CompanyActivity(Base):
    __tablename__ = "company_activities"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    company_id = Column(UUID(as_uuid=False), ForeignKey("companies.id"), nullable=False)
    activity_id = Column(UUID(as_uuid=False), ForeignKey("activities.id"), nullable=False)
    is_primary = Column(Boolean, default=False)

    company = relationship("Company", back_populates="activities")
    activity = relationship("Activity")
    __table_args__ = (UniqueConstraint("company_id", "activity_id", name="uq_company_activity"),)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    company_id = Column(UUID(as_uuid=False), ForeignKey("companies.id"), nullable=True)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    entity = Column(String, nullable=False)       # e.g. "company"
    field = Column(String, nullable=False)        # e.g. "tax_regime"
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    reason = Column(Text, nullable=True)
    effective_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_now)
