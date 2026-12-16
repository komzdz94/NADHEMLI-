from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.core.deps import get_current_user, require_company_role
from app.core.eligibility import check_eligibility
from app.models.models import (
    Company, CompanyMember, CompanyRole, User, AuditLog, LegalForm, TaxRegime,
    Activity, CompanyActivity,
)
from app.schemas import CompanyIn, CompanyUpdateIn, CompanyOut

router = APIRouter(prefix="/companies", tags=["companies"])


def _clean(value):
    """Unwrap Enum members to their plain string value for clean audit-log rows."""
    if value is None:
        return None
    return str(getattr(value, "value", value))


@router.post("", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ok, error = check_eligibility(LegalForm(payload.legal_form), TaxRegime(payload.tax_regime))
    if not ok:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, error)

    company = Company(**payload.model_dump())
    db.add(company)
    db.flush()  # get company.id before commit
    # The creator is the owner and needs no invitation acceptance step.
    db.add(CompanyMember(
        company_id=company.id, user_id=current_user.id,
        role=CompanyRole.owner, accepted_at=datetime.now(timezone.utc),
    ))
    db.commit()
    db.refresh(company)
    return company


@router.get("/{company_id}", response_model=CompanyOut)
def get_company(
    company_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = (
        db.query(CompanyMember)
        .filter_by(company_id=company_id, user_id=current_user.id)
        .filter(CompanyMember.accepted_at.isnot(None))
        .first()
    )
    if not membership:
        # Same response for "doesn't exist", "not yours" and "invitation still
        # pending" -- do not leak which one it is.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company not found")
    return db.get(Company, company_id)


@router.patch("/{company_id}", response_model=CompanyOut)
def update_company(
    company_id: str,
    payload: CompanyUpdateIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _membership: CompanyMember = Depends(require_company_role(
        allowed={CompanyRole.owner, CompanyRole.manager}
    )),
):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company not found")

    if payload.tax_regime is not None:
        ok, error = check_eligibility(company.legal_form, TaxRegime(payload.tax_regime))
        if not ok:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, error)

    changes = payload.model_dump(exclude_unset=True, exclude={"reason"})
    for field, new_value in changes.items():
        old_value = getattr(company, field)
        if _clean(old_value) != _clean(new_value):
            db.add(AuditLog(
                company_id=company.id, user_id=current_user.id, entity="company",
                field=field, old_value=_clean(old_value), new_value=_clean(new_value),
                reason=payload.reason,
            ))
            setattr(company, field, new_value)

    db.commit()
    db.refresh(company)
    return company


# ---- a company's own activities: one primary, any number of secondary ----

class SetActivitiesIn(BaseModel):
    primary_activity_id: str
    secondary_activity_ids: list[str] = []


@router.put("/{company_id}/activities")
def set_company_activities(
    company_id: str,
    payload: SetActivitiesIn,
    db: Session = Depends(get_db),
    _membership: CompanyMember = Depends(require_company_role(
        allowed={CompanyRole.owner, CompanyRole.manager}
    )),
):
    import uuid as uuid_mod
    all_ids = [payload.primary_activity_id] + payload.secondary_activity_ids
    for aid in all_ids:
        try:
            uuid_mod.UUID(aid)
        except (ValueError, AttributeError, TypeError):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"'{aid}' is not a valid activity id")
    found = db.query(Activity).filter(Activity.id.in_(all_ids)).count()
    if found != len(set(all_ids)):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "One or more activity ids do not exist")

    db.query(CompanyActivity).filter_by(company_id=company_id).delete()
    db.add(CompanyActivity(company_id=company_id, activity_id=payload.primary_activity_id, is_primary=True))
    for aid in payload.secondary_activity_ids:
        if aid != payload.primary_activity_id:
            db.add(CompanyActivity(company_id=company_id, activity_id=aid, is_primary=False))
    db.commit()
    return {"status": "saved"}


@router.get("/{company_id}/activities")
def get_company_activities(
    company_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = (
        db.query(CompanyMember).filter_by(company_id=company_id, user_id=current_user.id)
        .filter(CompanyMember.accepted_at.isnot(None)).first()
    )
    if not membership:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company not found")
    rows = db.query(CompanyActivity).filter_by(company_id=company_id).all()
    return [
        {
            "activity_id": r.activity_id, "is_primary": r.is_primary,
            "name_ar": r.activity.name_ar, "name_fr": r.activity.name_fr,
            "code": r.activity.code,
        }
        for r in rows
    ]


# ---- multi-user companies: real invite / accept flow ----

class InviteIn(BaseModel):
    email: EmailStr
    role: str  # "manager" or "member" -- inviting as "owner" is not allowed here


@router.post("/{company_id}/invite", status_code=status.HTTP_201_CREATED)
def invite_member(
    company_id: str,
    payload: InviteIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _membership: CompanyMember = Depends(require_company_role(
        allowed={CompanyRole.owner, CompanyRole.manager}
    )),
):
    if payload.role not in ("manager", "member"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "role must be 'manager' or 'member'")
    invited_user = db.query(User).filter_by(email=payload.email.lower()).first()
    if not invited_user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No NADHEMLI account with this email yet")
    existing = db.query(CompanyMember).filter_by(company_id=company_id, user_id=invited_user.id).first()
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "This user is already a member or already invited")

    member = CompanyMember(
        company_id=company_id, user_id=invited_user.id,
        role=CompanyRole(payload.role), accepted_at=None,  # pending until they accept
    )
    db.add(member)
    db.commit()
    return {"status": "invited", "company_id": company_id, "email": invited_user.email, "role": payload.role}


@router.post("/{company_id}/accept-invite")
def accept_invite(
    company_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = (
        db.query(CompanyMember)
        .filter_by(company_id=company_id, user_id=current_user.id, accepted_at=None)
        .first()
    )
    if not membership:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No pending invitation for you on this company")
    membership.accepted_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "accepted", "company_id": company_id, "role": membership.role.value}
