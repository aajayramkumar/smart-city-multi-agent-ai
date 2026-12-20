
from sqlalchemy.orm import Session

from app.database.models import Staff, Department, User
from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token
)


# ==========================================
# STAFF AUTHENTICATION
# ==========================================

def create_staff(
    db: Session,
    full_name: str,
    email: str,
    password: str,
    department_id: int
):
    """Create a staff account."""

    email = email.strip().lower()

    existing_staff = db.query(Staff).filter(
        Staff.email == email
    ).first()

    if existing_staff:
        return {
            "success": False,
            "message": "Staff email already exists."
        }

    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if department is None:
        return {
            "success": False,
            "message": "Invalid department ID."
        }

    staff = Staff(
        full_name=full_name.strip(),
        email=email,
        password_hash=hash_password(password),
        department_id=department_id,
        is_active=True
    )

    try:
        db.add(staff)
        db.commit()
        db.refresh(staff)

        return {
            "success": True,
            "staff_id": staff.id,
            "full_name": staff.full_name,
            "email": staff.email,
            "department_id": staff.department_id
        }

    except Exception:
        db.rollback()
        raise


def authenticate_staff(
    db: Session,
    email: str,
    password: str
):
    """Authenticate staff and generate JWT."""

    email = email.strip().lower()

    staff = db.query(Staff).filter(
        Staff.email == email
    ).first()

    if staff is None:
        return None

    if not staff.is_active:
        return None

    if not verify_password(
        password,
        staff.password_hash
    ):
        return None

    access_token = create_access_token({
        "staff_id": staff.id,
        "role": "staff",
        "department_id": staff.department_id
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "staff": {
            "id": staff.id,
            "full_name": staff.full_name,
            "email": staff.email,
            "department_id": staff.department_id
        }
    }


# ==========================================
# CITIZEN REGISTRATION
# ==========================================

def create_citizen(
    db: Session,
    full_name: str,
    email: str,
    password: str
):
    """Register a new citizen account."""

    full_name = full_name.strip()
    email = email.strip().lower()

    existing_citizen = db.query(User).filter(
        User.email == email
    ).first()

    if existing_citizen:
        return {
            "success": False,
            "message": "Citizen email already exists."
        }

    citizen = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password)
    )

    try:
        db.add(citizen)
        db.commit()
        db.refresh(citizen)

        return {
            "success": True,
            "message": "Citizen registered successfully.",
            "citizen": {
                "id": citizen.id,
                "full_name": citizen.full_name,
                "email": citizen.email
            }
        }

    except Exception:
        db.rollback()
        raise


# ==========================================
# CITIZEN LOGIN
# ==========================================

def authenticate_citizen(
    db: Session,
    email: str,
    password: str
):
    """Authenticate citizen and generate JWT."""

    email = email.strip().lower()

    citizen = db.query(User).filter(
        User.email == email
    ).first()

    if citizen is None:
        return None

    # Existing legacy accounts may not have passwords
    if not citizen.password_hash:
        return None

    if not verify_password(
        password,
        citizen.password_hash
    ):
        return None

    access_token = create_access_token({
        "user_id": citizen.id,
        "role": "citizen"
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "citizen": {
            "id": citizen.id,
            "full_name": citizen.full_name,
            "email": citizen.email
        }
    }
