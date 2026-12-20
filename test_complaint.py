
from app.tools.complaint_tool import register_complaint

result = register_complaint(
    full_name="Ajay Test",
    phone="9000000001",
    department_name="Water Department",
    title="Water leakage",
    description="Water is leaking near the main road."
)

print(result)
