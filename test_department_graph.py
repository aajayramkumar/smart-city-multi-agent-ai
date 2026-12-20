
from app.agents.graph import smart_city_graph

config = {
    "configurable": {
        "thread_id": "department-test-001"
    }
}

result = smart_city_graph.invoke(
    {
        "user_message": "Please update the complaint status to resolved",
        "complaint_number": "SC-20261205132848656288",
        "new_status": "resolved",
        "staff_authorized": True
    },
    config=config
)

print("\nDepartment Agent Result:")
print(result["response"])

print("\nTool Result:")
print(result.get("tool_result"))
