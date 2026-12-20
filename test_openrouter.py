
from app.agents.middleware.model_middleware import get_model

print("Testing OpenRouter connection...")

try:
    llm = get_model("complaint")

    response = llm.invoke(
        "Reply with exactly: Smart City AI connection successful!"
    )

    print("\nModel response:")
    print(response.content)

    print("\nOpenRouter test completed!")

except Exception as error:
    print("\nBoth model attempts failed.")
    print("Error type:", type(error).__name__)
    print("Check your API key, model availability and account credits.")
