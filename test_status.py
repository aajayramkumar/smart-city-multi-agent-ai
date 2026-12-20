
from app.tools.status_tool import update_complaint_status

result = update_complaint_status(
    complaint_number="SC-20261205124446714845",
    new_status="in_progress",
    remarks="Department is investigating the water leakage complaint."
)

print(result)
