
import logging

from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.middleware.model_middleware import get_model
from app.agents.middleware.pii_middleware import mask_pii
from app.agents.middleware.error_middleware import handle_errors


logger = logging.getLogger("smart_city.ai")


SYSTEM_PROMPT = """
You are an AI assistant for a Smart City service platform.

Rules:
1. Give clear, concise and helpful answers.
2. Use the supplied trusted context as the source
   for official Smart City information.
3. Do not invent departments, services, contacts,
   addresses, fees, procedures or response timelines.
4. If the trusted context does not contain an answer,
   clearly say that the information is not available
   in the current database.
5. Do not claim that a portal, mobile app or field
   team exists unless the trusted context confirms it.
6. Never claim that a complaint was registered unless
   the complaint registration tool confirms success.
7. Do not request unnecessary personal information.
8. Be polite and professional.
9. You may explain general concepts, but clearly
   distinguish general guidance from official city
   information.
"""


@handle_errors
def ask_ai(
    user_message: str,
    task: str = "general",
    trusted_context: str = ""
):
    pii_result = mask_pii(user_message)
    safe_message = pii_result["masked_text"]

    if pii_result["pii_detected"]:
        logger.info(
            "PII detected and masked. Types: %s",
            pii_result["detected_types"]
        )

    context_message = trusted_context or (
        "No verified Smart City information was supplied."
    )

    llm = get_model(task)

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"User question:\n{safe_message}\n\n"
                f"Verified database context:\n{context_message}"
            )
        )
    ])

    logger.info(
        "AI request completed successfully. Task: %s",
        task
    )

    return {
        "success": True,
        "response": response.content,
        "pii_protected": pii_result["pii_detected"]
    }
