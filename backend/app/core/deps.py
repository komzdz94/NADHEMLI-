from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import User, CompanyMember, CompanyRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return user


def require_company_role(allowed: set[CompanyRole]):
    """Real, server-side permission check. This is what actually blocks an
    unauthorized user from editing a company's profile -- not a hidden button.
    `company_id` below is deliberately a plain parameter (not a default): FastAPI
    binds it from the route's own {company_id} path segment at request time,
    so this works correctly no matter which endpoint path includes it."""
    def _check(
        company_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> CompanyMember:
        membership = (
            db.query(CompanyMember)
            .filter_by(company_id=company_id, user_id=current_user.id)
            .filter(CompanyMember.accepted_at.isnot(None))
            .first()
        )
        if not membership or membership.role not in allowed:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "You do not have permission to perform this action on this company.",
            )
        return membership
    return _check
