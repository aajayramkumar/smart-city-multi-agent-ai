
import logging
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Complaint, ComplaintStatus


logger = logging.getLogger("smart_city.staff")


ALLOWED_STATUSES = {
    "submitted",
    "in_progress",
    "resolved"
}


def get_department_complaints(
    db: Session,
    department_id: int
):
    """Retrieve complaints assigned to a staff member's department."""

    try:
        complaints = db.scalars(
            select(Complaint)
            .where(Complaint.department_id == department_id)
            .order_by(Complaint.created_at.desc())
            .limit(100)
        ).all()

        result = {
            "success": True,
            "total_complaints": len(complaints),
            "complaints": [
                {
                    "complaint_number": complaint.complaint_number,
                    "title": complaint.title,
                    "description": complaint.description,
                    "status": complaint.status,
                    "created_at": (
                        complaint.created_at.isoformat()
                        if complaint.created_at else None
                    )
                }
                for complaint in complaints
            ]
        }

        logger.info(
            "Department complaint list retrieved successfully."
        )

        return result

    except Exception:
        logger.exception(
            "Unexpected error while retrieving department complaints."
        )
        raise


def update_department_complaint_status(
    db: Session,
    department_id: int,
    complaint_number: str,
    new_status: str,
    remarks: str | None = None
):
    """Update a complaint only if it belongs to the staff department."""

    if not isinstance(complaint_number, str):
        raise ValueError("Invalid complaint number.")

    complaint_number = complaint_number.strip()

    if not re.fullmatch(r"[A-Za-z0-9-]{1,50}", complaint_number):
        raise ValueError("Invalid complaint number format.")

    if not isinstance(new_status, str):
        return {
            "success": False,
            "message": "Invalid complaint status."
        }

    new_status = new_status.strip().lower()

    if new_status not in ALLOWED_STATUSES:
        return {
            "success": False,
            "message": "Invalid complaint status."
        }

    if remarks is not None:
        if not isinstance(remarks, str):
            raise ValueError("Remarks must be text.")

        remarks = remarks.strip()

        if not remarks:
            remarks = None

    try:
        complaint = db.scalar(
            select(Complaint).where(
                Complaint.complaint_number == complaint_number,
                Complaint.department_id == department_id
            )
        )

        if complaint is None:
            logger.warning(
                "Department complaint update lookup returned no result."
            )

            return {
                "success": False,
                "message": "Complaint not found in your department."
            }

        complaint.status = new_status

        status_record = ComplaintStatus(
            complaint_id=complaint.id,
            status=new_status,
            remarks=remarks
        )

        db.add(status_record)
        db.commit()

        logger.info(
            "Department complaint status updated successfully."
        )

        return {
            "success": True,
            "complaint_number": complaint.complaint_number,
            "new_status": complaint.status,
            "message": "Complaint status updated successfully."
        }

    except Exception:
        db.rollback()

        logger.exception(
            "Unexpected error while updating department complaint status."
        )
        raise


def get_complaint_status_history(
    db: Session,
    department_id: int,
    complaint_number: str
):
    """Retrieve status history for a complaint in the staff member's department."""

    if not isinstance(complaint_number, str):
        raise ValueError("Invalid complaint number.")

    complaint_number = complaint_number.strip()

    if not re.fullmatch(r"[A-Za-z0-9-]{1,50}", complaint_number):
        raise ValueError("Invalid complaint number format.")

    try:
        complaint = db.scalar(
            select(Complaint).where(
                Complaint.complaint_number == complaint_number,
                Complaint.department_id == department_id
            )
        )

        if complaint is None:
            logger.info(
                "Department complaint history lookup returned no result."
            )

            return {
                "success": False,
                "message": "Complaint not found in your department."
            }

        history = db.execute(
            select(
                ComplaintStatus.status,
                ComplaintStatus.remarks,
                ComplaintStatus.updated_at
            )
            .where(ComplaintStatus.complaint_id == complaint.id)
            .order_by(ComplaintStatus.updated_at.asc())
        ).all()

        result = {
            "success": True,
            "complaint_number": complaint_number,
            "history": [
                {
                    "status": item.status,
                    "remarks": item.remarks,
                    "updated_at": (
                        item.updated_at.isoformat()
                        if item.updated_at else None
                    )
                }
                for item in history
            ]
        }

        logger.info(
            "Department complaint status history retrieved successfully."
        )

        return result

    except Exception:
        logger.exception(
            "Unexpected error while retrieving department complaint history."
        )
        raise
