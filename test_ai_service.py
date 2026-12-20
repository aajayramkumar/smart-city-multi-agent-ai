
from app.agents.ai_service import ask_ai

print("Testing Smart City AI Service...")

result = ask_ai(
    user_message=(
        "A citizen wants to report water leakage. "
        "Contact number is 9876543210 and "
        "email is citizen@gmail.com. "
        "Explain how to register a complaint."
    ),
    task="complaint"
)

print("\nAI Service Result:")
print(result)
