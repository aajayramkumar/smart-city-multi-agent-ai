
from app.agents.middleware.pii_middleware import mask_pii
from app.agents.middleware.tool_middleware import tool_retry
from app.agents.middleware.error_middleware import handle_errors


# Test 1: PII protection
print("\n--- PII TEST ---")

result = mask_pii(
    "My phone is 9876543210 and email is ravi@gmail.com"
)

print(result)


# Test 2: Tool retry
print("\n--- TOOL RETRY TEST ---")

attempts = {"count": 0}


@tool_retry
def sample_tool():
    attempts["count"] += 1

    if attempts["count"] < 3:
        raise RuntimeError("Temporary tool failure")

    return "Tool executed successfully!"


print(sample_tool())
print("Total attempts:", attempts["count"])


# Test 3: Error handling
print("\n--- ERROR HANDLING TEST ---")


@handle_errors
def sample_failure():
    raise ValueError("Test error")


print(sample_failure())
