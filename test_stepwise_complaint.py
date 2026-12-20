
from app.agents.graph import smart_city_graph

config = {
    "configurable": {
        "thread_id": "complaint_test_001"
    }
}


def chat(message):

    result = smart_city_graph.invoke(
        {
            "user_message": message
        },
        config=config
    )

    print("\nCitizen:", message)
    print("Assistant:", result["response"])


chat("I want to register a complaint")
chat("Ajay")
chat("9999999999")
chat("Water Department")
chat("Water leakage")
chat("Water is leaking near the main road")
chat("YES")
