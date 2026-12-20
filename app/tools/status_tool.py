
import logging
import re

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.database.models import Complaint, ComplaintStatus


logger = logging.getLogger("smart_city.status")


def update_complaint_status(
    complaint_number: str,
    new_status: str,
    remarks: str = None
):
    """Update complaint status and save its status history."""

    # 1. Validate complaint number

    if not isinstance(complaint_number, str):
        raise ValueError("Invalid complaint number.")

    complaint_number = complaint_number.strip()

    if not re.fullmatch(r"[A-Za-z0-9-]{1,50}", complaint_number):
        raise ValueError("Invalid complaint number format.")

    # 2. Validate status

    if not isinstance(new_status, str):
        return {
            "success": False,
            "message": "Invalid status!"
        }

    new_status = new_status.strip().lower()

    allowed_statuses = {
        "submitted",
        "in_progress",
        "resolved"
    }

    if new_status not in allowed_statuses:
        return {
            "success": False,
            "message": "Invalid status!"
        }

    # 3. Validate remarks

    if remarks is not None:
        if not isinstance(remarks, str):
            raise ValueError("Remarks must be text.")

        remarks = remarks.strip()

        if not remarks:
            remarks = None

    # 4. Update database

    with SessionLocal() as session:

        try:
            complaint = session.scalar(
                select(Complaint).where(
                    Complaint.complaint_number == complaint_number
                )
            )

            if complaint is None:
                logger.warning(
                    "Status update requested for a non-existent complaint."
                )

                return {
                    "success": False,
                    "message": "Complaint not found!"
                }

            complaint.status = new_status

            status_record = ComplaintStatus(
                complaint_id=complaint.id,
                status=new_status,
                remarks=remarks
            )

            session.add(status_record)
            session.commit()

            logger.info(
                "Complaint status updated successfully."
            )

            return {
                "success": True,
                "complaint_number": complaint_number,
                "new_status": new_status,
                "message": "Complaint status updated successfully!"
            }

        except Exception:
            session.rollback()

            logger.exception(
                "Unexpected error while updating complaint status."
            )

            raise
