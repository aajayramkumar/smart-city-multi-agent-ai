
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt

from app.database.connection import SessionLocal
from app.database.models import Staff, User
from app.auth.security import decode_access_token


# ==========================================
# OAUTH2 SCHEMES
# ==========================================

staff_oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/staff/login",
    scheme_name="StaffOAuth2"
)

citizen_oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/citizen/login",
    scheme_name="CitizenOAuth2"
)


# Keep the existing name for compatibility.
oauth2_scheme = staff_oauth2_scheme


# ==========================================
# DATABASE SESSION
# ==========================================

def get_db():
    """Create and close a database session."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ==========================================
# STAFF AUTHENTICATION
# ==========================================

def get_current_staff(
    token: str = Depends(staff_oauth2_scheme),
    db: Session = Depends(get_db)
):
    """Verify JWT and retrieve authenticated staff."""

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)

        if payload.get("role") != "staff":
            raise credentials_exception

        staff_id = payload.get("staff_id")

        if staff_id is None:
            raise credentials_exception

        staff_id = int(staff_id)

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise credentials_exception

    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if staff is None or not staff.is_active:
        raise credentials_exception

    return staff


# ==========================================
# CITIZEN AUTHENTICATION
# ==========================================

def get_current_citizen(
    token: str = Depends(citizen_oauth2_scheme),
    db: Session = Depends(get_db)
):
    """Verify JWT and retrieve authenticated citizen."""

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)

        if payload.get("role") != "citizen":
            raise credentials_exception

        citizen_id = payload.get("user_id")

        if citizen_id is None:
            raise credentials_exception

        citizen_id = int(citizen_id)

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise credentials_exception

    citizen = db.query(User).filter(
        User.id == citizen_id
    ).first()

    if citizen is None or not citizen.password_hash:
        raise credentials_exception

    return citizen
