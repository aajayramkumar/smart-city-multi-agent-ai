
from app.agents.graph import smart_city_graph


test_messages = [
    "I want to register a water leakage complaint",
    "I want to track my complaint",
    "Please update the complaint status to resolved",
    "How can I apply for a birth certificate?"
]

print("Testing Smart City LangGraph Workflow...\n")

for message in test_messages:

    result = smart_city_graph.invoke({
        "user_message": message
    })

    print("-" * 60)
    print("User:", message)
    print("Intent:", result["intent"])
    print("Response:", result["response"])

print("\nLangGraph testing completed!")
