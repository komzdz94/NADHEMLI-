from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.models.models import Activity

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("")
def list_activities(
    regime: Optional[str] = Query(None, description="filter by applicable tax regime, e.g. ifu"),
    kind: Optional[str] = Query(None, description="filter by activity_kind, e.g. profession, auto_entrepreneur"),
    search: Optional[str] = Query(None, description="search activity name (ar/fr/en)"),
    db: Session = Depends(get_db),
):
    q = db.query(Activity)
    if regime:
        q = q.filter(Activity.applicable_regimes.any(regime))
    if kind:
        q = q.filter(Activity.activity_kind == kind)
    if search:
        like = f"%{search}%"
        q = q.filter(
            (Activity.name_ar.ilike(like)) | (Activity.name_fr.ilike(like)) | (Activity.name_en.ilike(like))
        )
    rows = q.order_by(Activity.domain, Activity.category).all()
    return [
        {
            "id": r.id, "code": r.code, "kind": r.activity_kind, "domain": r.domain, "category": r.category,
            "subcategory": r.subcategory, "name_ar": r.name_ar, "name_fr": r.name_fr,
            "name_en": r.name_en, "applicable_regimes": r.applicable_regimes,
            "source": r.source, "verified": r.verified,
        }
        for r in rows
    ]
