
import getpass

from app.database.connection import SessionLocal
from app.auth.service import create_staff


def main():
    print("\n===== Smart City Staff Account Creation =====\n")

    full_name = input("Enter staff full name: ").strip()
    email = input("Enter staff email: ").strip()
    password = getpass.getpass("Enter staff password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if not full_name or not email or not password:
        print("Error: All fields are required.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if len(password) < 12:
        print("Error: Use a password with at least 12 characters.")
        return

    print("\nAvailable Departments:")
    print("1. Water Department")
    print("2. Electricity Department")
    print("3. Road Maintenance Department")
    print("4. Waste Management Department")
    print("5. Public Transport Department")
    print("6. Certificate Services Department")

    try:
        department_id = int(input("\nEnter department ID: "))
    except ValueError:
        print("Error: Enter a valid department ID.")
        return

    db = SessionLocal()

    try:
        result = create_staff(
            db=db,
            full_name=full_name,
            email=email,
            password=password,
            department_id=department_id
        )

        if result["success"]:
            print("\nStaff account created successfully!")
            print("Staff ID:", result["staff_id"])
            print("Name:", result["full_name"])
            print("Email:", result["email"])
            print("Department ID:", result["department_id"])
        else:
            print("\n", result["message"])

    except Exception:
        print("Unable to create staff account.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
