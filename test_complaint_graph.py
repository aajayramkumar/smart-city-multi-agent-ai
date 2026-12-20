
from app.agents.graph import smart_city_graph

config = {
    "configurable": {
        "thread_id": "complaint-test-001"
    }
}

messages = [
    "I want to register a complaint",
    "Ajay Test",
    "9876543210",
    "Water Department",
    "Water leakage",
    "Water is leaking near the main road.",
    "YES"
]

for index, message in enumerate(messages, start=1):

    print(f"\nStep {index}")
    print("User:", message)

    result = smart_city_graph.invoke(
        {
            "user_message": message
        },
        config=config
    )

    print("Assistant:", result["response"])
