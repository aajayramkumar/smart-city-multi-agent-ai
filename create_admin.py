
from getpass import getpass

from app.database.connection import SessionLocal
from app.database.models import Admin
from app.auth.security import hash_password


def main():

    print("\n===== SMART CITY ADMIN SETUP =====\n")

    full_name = input("Enter admin full name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    if not full_name or not email:
        print("Name and email are required.")
        return

    password = getpass("Create admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with SessionLocal() as db:

        existing_admin = (
            db.query(Admin)
            .filter(Admin.email == email)
            .first()
        )

        if existing_admin:
            print("An admin account with this email already exists.")
            return

        admin = Admin(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            is_active=True
        )

        try:
            db.add(admin)
            db.commit()

            print("\nAdmin account created successfully!")

        except Exception:
            db.rollback()
            print("Admin account creation failed.")
            raise


if __name__ == "__main__":
    main()
