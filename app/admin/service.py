
from sqlalchemy.orm import Session

from app.database.models import Admin
from app.admin.security import (
    hash_password,
    verify_password,
    create_admin_access_token
)


def create_admin(
    db: Session,
    full_name: str,
    email: str,
    password: str
):

    email = email.strip().lower()

    existing_admin = (
        db.query(Admin)
        .filter(Admin.email == email)
        .first()
    )

    if existing_admin:
        return {
            "success": False,
            "message": "Admin email already exists."
        }

    admin = Admin(
        full_name=full_name.strip(),
        email=email,
        password_hash=hash_password(password),
        is_active=True
    )

    try:
        db.add(admin)
        db.commit()
        db.refresh(admin)

        return {
            "success": True,
            "admin_id": admin.id,
            "full_name": admin.full_name,
            "email": admin.email,
            "message": "Admin account created successfully."
        }

    except Exception:
        db.rollback()
        raise


def authenticate_admin(
    db: Session,
    email: str,
    password: str
):

    email = email.strip().lower()

    admin = (
        db.query(Admin)
        .filter(Admin.email == email)
        .first()
    )

    if admin is None or not admin.is_active:
        return None

    if not verify_password(
        password,
        admin.password_hash
    ):
        return None

    access_token = create_admin_access_token({
        "admin_id": admin.id
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "admin": {
            "id": admin.id,
            "full_name": admin.full_name,
            "email": admin.email
        }
    }
