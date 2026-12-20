
from app.tools.complaint_tool import register_complaint

test_cases = [
    {
        "name": "Empty name",
        "data": ("", "9876543210", "Water Department",
                 "Water leakage", "Water is leaking.")
    },
    {
        "name": "Invalid phone",
        "data": ("Ajay", "12345", "Water Department",
                 "Water leakage", "Water is leaking.")
    },
    {
        "name": "Invalid department",
        "data": ("Ajay", "9876543210", "Unknown Department",
                 "Water leakage", "Water is leaking.")
    },
    {
        "name": "Empty title",
        "data": ("Ajay", "9876543210", "Water Department",
                 "", "Water is leaking.")
    },
    {
        "name": "Empty description",
        "data": ("Ajay", "9876543210", "Water Department",
                 "Water leakage", "")
    }
]

for test in test_cases:
    print(f"\nTesting: {test['name']}")

    try:
        result = register_complaint(*test["data"])
        print("Unexpected success:", result)

    except ValueError as error:
        print("Validation passed:", error)

    except Exception as error:
        print("Unexpected error:", error)
