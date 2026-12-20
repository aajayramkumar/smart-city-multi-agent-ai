
from app.agents.supervisor_agent import route_request

messages = [
    "I want to register a complaint about water leakage",
    "I want to track my complaint",
    "Please update the status to resolved",
    "How can I get a birth certificate?"
]

for message in messages:
    agent = route_request(message)

    print("Citizen:", message)
    print("Selected Agent:", agent)
    print("-" * 50)
