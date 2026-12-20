
import logging

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.database.models import Department


logger = logging.getLogger("smart_city.information")


def get_department_information():
    """Retrieve information about active city departments."""

    try:
        with SessionLocal() as session:

            departments = session.scalars(
                select(Department)
                .where(Department.is_active.is_(True))
                .order_by(Department.id)
            ).all()

            result = {
                "success": True,
                "departments": [
                    {
                        "id": department.id,
                        "name": department.name,
                        "description": department.description
                    }
                    for department in departments
                ]
            }

            logger.info(
                "Active department information retrieved successfully."
            )

            return result

    except Exception:
        logger.exception(
            "Unexpected error while retrieving department information."
        )
        raise
