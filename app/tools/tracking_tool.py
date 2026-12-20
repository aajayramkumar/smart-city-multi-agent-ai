
import logging
import re

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.database.models import (
    Complaint,
    Department,
    ComplaintStatus
)


logger = logging.getLogger("smart_city.tracking")


def track_complaint(
    complaint_number: str,
    citizen_id: int
):
    """
    Retrieve complaint details only when the complaint
    belongs to the authenticated citizen.
    """

    # ==========================================
    # 1. VALIDATE INPUT
    # ==========================================

    if not isinstance(complaint_number, str):
        raise ValueError("Invalid complaint number.")

    complaint_number = complaint_number.strip()

    if not complaint_number:
        raise ValueError("Complaint number cannot be empty.")

    if not re.fullmatch(r"[A-Za-z0-9-]{1,50}", complaint_number):
        raise ValueError("Invalid complaint number format.")

    if isinstance(citizen_id, bool) or not isinstance(citizen_id, int):
        raise ValueError("Invalid citizen identity.")

    if citizen_id <= 0:
        raise ValueError("Invalid citizen identity.")

    # ==========================================
    # 2. RETRIEVE OWNED COMPLAINT
    # ==========================================

    try:
        with SessionLocal() as session:

            complaint = session.scalar(
                select(Complaint).where(
                    Complaint.complaint_number == complaint_number,
                    Complaint.user_id == citizen_id
                )
            )

            if complaint is None:

                logger.info(
                    "Complaint tracking lookup returned no "
                    "matching complaint for authenticated citizen."
                )

                return {
                    "success": False,
                    "message": (
                        "Complaint not found. Please check your "
                        "complaint number."
                    )
                }

            # ==========================================
            # 3. FIND DEPARTMENT
            # ==========================================

            department = session.get(
                Department,
                complaint.department_id
            )

            # ==========================================
            # 4. RETRIEVE STATUS HISTORY
            # ==========================================

            status_history = session.scalars(
                select(ComplaintStatus)
                .where(
                    ComplaintStatus.complaint_id == complaint.id
                )
                .order_by(
                    ComplaintStatus.updated_at.desc()
                )
            ).all()

            # ==========================================
            # 5. PREPARE RESPONSE
            # ==========================================

            result = {
                "success": True,
                "complaint_number": complaint.complaint_number,
                "title": complaint.title,
                "description": complaint.description,
                "department": (
                    department.name if department else "Unknown"
                ),
                "current_status": complaint.status,
                "status_history": [
                    {
                        "status": item.status,
                        "remarks": item.remarks,
                        "updated_at": (
                            item.updated_at.isoformat()
                            if item.updated_at else None
                        )
                    }
                    for item in status_history
                ]
            }

            logger.info(
                "Complaint tracking information retrieved "
                "for authenticated citizen."
            )

            return result

    except Exception:

        logger.exception(
            "Unexpected error while retrieving complaint tracking information."
        )

        raise
