from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class SignupIn(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CompanyIn(BaseModel):
    name: str
    legal_form: str
    tax_regime: str
    nif: Optional[str] = None
    rc_number: Optional[str] = None
    address: Optional[str] = None
    capital: Optional[float] = None
    # Path-specific, all optional: e.g. for BNC {"profession":"محامٍ","specialty":"...",
    # "license_number":"..."}; for a Réel legal entity {"partners":[...],"workers_count":5}.
    extra_info: Optional[dict] = None


class CompanyUpdateIn(BaseModel):
    name: Optional[str] = None
    tax_regime: Optional[str] = None
    nif: Optional[str] = None
    rc_number: Optional[str] = None
    address: Optional[str] = None
    capital: Optional[float] = None
    extra_info: Optional[dict] = None
    reason: Optional[str] = None  # why this change was made, stored in the audit log


class CompanyOut(BaseModel):
    id: str
    name: str
    legal_form: str
    tax_regime: str
    nif: Optional[str]
    rc_number: Optional[str]
    address: Optional[str]
    extra_info: dict
    created_at: datetime

    class Config:
        from_attributes = True
