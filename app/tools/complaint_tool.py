
import logging
import re
import uuid
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from app.database.connection import SessionLocal
from app.database.models import (
    User,
    Department,
    Complaint,
    ComplaintStatus
)


logger = logging.getLogger("smart_city.complaints")


def get_existing_complaint(
    session,
    idempotency_key,
    citizen_id=None
):
    """Find an existing complaint using its idempotency key."""

    query = select(Complaint).where(
        Complaint.idempotency_key == idempotency_key
    )

    # Authenticated citizens can only find their own duplicate.
    if citizen_id is not None:
        query = query.where(
            Complaint.user_id == citizen_id
        )

    return session.scalar(query)


def format_existing_result(complaint):
    """Return the existing complaint registration result."""

    return {
        "success": True,
        "complaint_number": complaint.complaint_number,
        "idempotency_key": complaint.idempotency_key,
        "message": "This complaint was already registered."
    }


def register_complaint(
    full_name: str,
    phone: str,
    department_name: str,
    title: str,
    description: str,
    idempotency_key: str | None = None,
    citizen_id: int | None = None
):
    """
    Validate and register a citizen complaint.

    When citizen_id is supplied, the complaint is linked
    to that authenticated citizen account.

    Repeated requests with the same idempotency key
    return the existing complaint only to its owner.
    """

    # 1. Validate and clean input fields

    full_name = full_name.strip() if full_name else ""
    phone = phone.strip() if phone else ""

    department_name = (
        department_name.strip() if department_name else ""
    )

    title = title.strip() if title else ""
    description = description.strip() if description else ""

    if not full_name:
        raise ValueError("Full name cannot be empty.")

    if not re.fullmatch(r"[0-9]{10}", phone):
        raise ValueError(
            "Phone number must contain exactly 10 digits."
        )

    if not department_name:
        raise ValueError("Department name cannot be empty.")

    if not title:
        raise ValueError("Complaint title cannot be empty.")

    if not description:
        raise ValueError("Complaint description cannot be empty.")

    # 2. Validate citizen identity, if supplied

    if citizen_id is not None:
        if (
            isinstance(citizen_id, bool)
            or not isinstance(citizen_id, int)
            or citizen_id <= 0
        ):
            raise ValueError("Invalid citizen identity.")

    # 3. Generate or validate idempotency key

    if idempotency_key is None:
        idempotency_key = uuid.uuid4().hex

    else:
        if not isinstance(idempotency_key, str):
            raise ValueError("Invalid idempotency key.")

        idempotency_key = idempotency_key.strip()

        if not idempotency_key:
            raise ValueError("Idempotency key cannot be empty.")

        if len(idempotency_key) > 100:
            raise ValueError(
                "Idempotency key cannot exceed 100 characters."
            )

    with SessionLocal() as session:

        try:
            # 4. Resolve the citizen account

            if citizen_id is not None:

                user = session.scalar(
                    select(User).where(
                        User.id == citizen_id
                    )
                )

                if user is None or not user.password_hash:
                    raise ValueError(
                        "Authenticated citizen account not found."
                    )

                # Use the name stored in the authenticated account.
                full_name = user.full_name

                # Do not silently change an existing phone number.
                if user.phone and user.phone != phone:
                    raise ValueError(
                        "The phone number does not match your "
                        "citizen account."
                    )

                # If the account has no phone, make sure another
                # account is not already using this phone number.
                if not user.phone:
                    existing_phone_user = session.scalar(
                        select(User).where(
                            User.phone == phone
                        )
                    )

                    if existing_phone_user is not None:
                        raise ValueError(
                            "This phone number is already associated "
                            "with another account."
                        )

                    user.phone = phone
                    session.flush()

            else:
                # Preserve the existing public registration flow.
                user = session.scalar(
                    select(User).where(
                        User.phone == phone
                    )
                )

                if user is None:
                    user = User(
                        full_name=full_name,
                        phone=phone
                    )

                    session.add(user)
                    session.flush()

            # 5. Check for duplicate registration

            existing_complaint = get_existing_complaint(
                session,
                idempotency_key,
                citizen_id=user.id if citizen_id is not None else None
            )

            if existing_complaint is not None:
                logger.info(
                    "Duplicate complaint request detected."
                )

                return format_existing_result(
                    existing_complaint
                )

            # 6. Verify department

            department = session.scalar(
                select(Department).where(
                    func.lower(Department.name)
                    == department_name.lower()
                )
            )

            if department is None:
                raise ValueError(
                    f"Department '{department_name}' not found."
                )

            if not department.is_active:
                raise ValueError(
                    "This department is currently inactive."
                )

            # 7. Generate complaint number

            complaint_number = (
                f"SC-{datetime.now():%Y%m%d%H%M%S%f}"
            )

            # 8. Create complaint linked to the resolved user

            complaint = Complaint(
                complaint_number=complaint_number,
                idempotency_key=idempotency_key,
                user_id=user.id,
                department_id=department.id,
                title=title,
                description=description,
                status="submitted"
            )

            session.add(complaint)
            session.flush()

            # 9. Add initial complaint status

            status_record = ComplaintStatus(
                complaint_id=complaint.id,
                status="submitted",
                remarks="Complaint registered successfully."
            )

            session.add(status_record)

            # 10. Commit transaction

            session.commit()

            logger.info(
                "Complaint registered successfully."
            )

            return {
                "success": True,
                "complaint_number": complaint_number,
                "idempotency_key": idempotency_key,
                "message": "Complaint registered successfully!"
            }

        except IntegrityError:
            session.rollback()

            # Handle simultaneous duplicate requests.
            existing_complaint = get_existing_complaint(
                session,
                idempotency_key,
                citizen_id=citizen_id
            )

            if existing_complaint is not None:
                logger.info(
                    "Concurrent duplicate complaint request detected."
                )

                return format_existing_result(
                    existing_complaint
                )

            logger.exception(
                "Database integrity error during complaint registration."
            )
            raise

        except ValueError:
            session.rollback()
            raise

        except Exception:
            session.rollback()

            logger.exception(
                "Unexpected error during complaint registration."
            )

            raise
