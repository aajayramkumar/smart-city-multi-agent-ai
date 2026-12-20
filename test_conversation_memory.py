
from app.agents.graph import smart_city_graph


# Same thread ID means the same conversation
config = {
    "configurable": {
        "thread_id": "citizen_001"
    }
}


# First message
result1 = smart_city_graph.invoke(
    {
        "user_message": "Which department handles water leakage?"
    },
    config=config
)

print("\nFirst Response:")
print(result1["response"])


# Second message in the same conversation
result2 = smart_city_graph.invoke(
    {
        "user_message": "What is its responsibility?"
    },
    config=config
)

print("\nSecond Response:")
print(result2["response"])


# Check stored messages
print("\nConversation History:")

for message in result2["messages"]:
    print(f"{message.type}: {message.content}")
