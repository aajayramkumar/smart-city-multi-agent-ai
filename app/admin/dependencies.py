
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt

from app.auth.dependencies import get_db
from app.database.models import Admin
from app.admin.security import decode_admin_access_token


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/admin/login",
    scheme_name="AdminOAuth2"
)


def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired admin authentication token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_admin_access_token(token)

        admin_id = payload.get("admin_id")

        if admin_id is None:
            raise credentials_exception

        admin_id = int(admin_id)

    except (
        jwt.InvalidTokenError,
        TypeError,
        ValueError
    ):
        raise credentials_exception

    admin = (
        db.query(Admin)
        .filter(Admin.id == admin_id)
        .first()
    )

    if admin is None or not admin.is_active:
        raise credentials_exception

    return admin
