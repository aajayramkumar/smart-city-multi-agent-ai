
from app.tools.complaint_tool import register_complaint

test_key = "smart-city-test-001"

complaint_data = {
    "full_name": "Test Citizen",
    "phone": "9876543210",
    "department_name": "Water Department",
    "title": "Water leakage test",
    "description": "Testing duplicate submission protection.",
    "idempotency_key": test_key
}

print("First submission:")

first_result = register_complaint(**complaint_data)
print(first_result)

print("\nSecond submission with the same key:")

second_result = register_complaint(**complaint_data)
print(second_result)

print("\nChecking results:")

if (
    first_result["complaint_number"]
    == second_result["complaint_number"]
):
    print("SUCCESS: Duplicate complaint was prevented!")
else:
    print("FAILED: Different complaint numbers were generated!")
