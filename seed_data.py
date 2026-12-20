
from sqlalchemy import select
from app.database.connection import SessionLocal
from app.database.models import Department

departments = [
    {
        "name": "Water Department",
        "description": "Handles water supply, leakage and drainage complaints."
    },
    {
        "name": "Electricity Department",
        "description": "Handles power outages and electricity-related complaints."
    },
    {
        "name": "Road Maintenance Department",
        "description": "Handles damaged roads and pothole complaints."
    },
    {
        "name": "Waste Management Department",
        "description": "Handles garbage collection and waste disposal complaints."
    },
    {
        "name": "Public Transport Department",
        "description": "Handles bus routes, schedules and transport enquiries."
    },
    {
        "name": "Certificate Services Department",
        "description": "Handles information about civic certificates and applications."
    }
]

with SessionLocal() as session:
    for department_data in departments:
        existing = session.scalar(
            select(Department).where(
                Department.name == department_data["name"]
            )
        )

        if existing is None:
            department = Department(**department_data)
            session.add(department)

    session.commit()

print("Departments inserted successfully!")
