
from app.agents.graph import smart_city_graph

config = {
    "configurable": {
        "thread_id": "tracking-test-001"
    }
}

result = smart_city_graph.invoke(
    {
        "user_message": "Track my complaint",
        "complaint_number": "SC-20261205141422763953"
    },
    config=config
)

print("\nTracking Agent Response:")
print(result["response"])
