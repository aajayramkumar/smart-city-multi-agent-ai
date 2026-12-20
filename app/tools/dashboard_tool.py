
import logging

from sqlalchemy import select, func, extract

from app.database.connection import SessionLocal
from app.database.models import Complaint, Department


logger = logging.getLogger("smart_city.dashboard")


def get_dashboard_statistics(department_id=None):
    """Retrieve city-wide or department-specific dashboard statistics."""

    try:
        with SessionLocal() as session:

            # =====================================
            # VALIDATE DEPARTMENT
            # =====================================

            if department_id is not None:

                department_exists = session.scalar(
                    select(Department.id).where(
                        Department.id == department_id
                    )
                )

                if department_exists is None:
                    raise ValueError(
                        f"Department ID {department_id} does not exist."
                    )

            # =====================================
            # BASE QUERY FILTER
            # =====================================

            complaint_filter = []

            if department_id is not None:
                complaint_filter.append(
                    Complaint.department_id == department_id
                )

            # =====================================
            # TOTAL COMPLAINTS
            # =====================================

            total_query = select(
                func.count(Complaint.id)
            )

            if complaint_filter:
                total_query = total_query.where(
                    *complaint_filter
                )

            total_complaints = session.scalar(
                total_query
            ) or 0

            # =====================================
            # STATUS COUNTS
            # =====================================

            status_query = select(
                Complaint.status,
                func.count(Complaint.id)
            ).group_by(
                Complaint.status
            )

            if complaint_filter:
                status_query = status_query.where(
                    *complaint_filter
                )

            status_results = session.execute(
                status_query
            ).all()

            status_counts = {
                "submitted": 0,
                "in_progress": 0,
                "resolved": 0
            }

            for complaint_status, count in status_results:

                if complaint_status in status_counts:
                    status_counts[complaint_status] = count

            # =====================================
            # DEPARTMENT-WISE COUNTS
            # =====================================

            department_query = select(
                Department.name,
                func.count(Complaint.id)
            ).outerjoin(
                Complaint,
                Complaint.department_id == Department.id
            ).group_by(
                Department.id,
                Department.name
            ).order_by(
                Department.id
            )

            if department_id is not None:
                department_query = department_query.where(
                    Department.id == department_id
                )

            department_results = session.execute(
                department_query
            ).all()

            department_counts = [
                {
                    "department": name,
                    "complaints": count
                }
                for name, count in department_results
            ]

            # =====================================
            # MONTHLY COMPLAINT STATISTICS
            # =====================================

            monthly_query = select(
                extract("month", Complaint.created_at),
                func.count(Complaint.id)
            ).where(
                extract("year", Complaint.created_at)
                == extract("year", func.current_date())
            ).group_by(
                extract("month", Complaint.created_at)
            ).order_by(
                extract("month", Complaint.created_at)
            )

            if complaint_filter:
                monthly_query = monthly_query.where(
                    *complaint_filter
                )

            monthly_results = session.execute(
                monthly_query
            ).all()

            monthly_counts = [
                {
                    "month": int(month),
                    "complaints": count
                }
                for month, count in monthly_results
            ]

            # =====================================
            # RESOLUTION PERCENTAGE
            # =====================================

            resolved_count = status_counts["resolved"]

            resolution_percentage = (
                round(
                    (resolved_count / total_complaints) * 100,
                    2
                )
                if total_complaints > 0
                else 0
            )

            # =====================================
            # FINAL RESPONSE
            # =====================================

            result = {
                "success": True,
                "scope": (
                    "department"
                    if department_id is not None
                    else "city"
                ),
                "department_id": department_id,
                "total_complaints": total_complaints,
                "status_counts": status_counts,
                "department_counts": department_counts,
                "monthly_counts": monthly_counts,
                "resolution_percentage": resolution_percentage
            }

            logger.info(
                "Dashboard statistics retrieved successfully. Scope: %s",
                result["scope"]
            )

            return result

    except ValueError:
        raise

    except Exception:
        logger.exception(
            "Unexpected error while retrieving dashboard statistics."
        )
        raise
