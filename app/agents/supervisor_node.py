
import logging

from app.agents.supervisor_agent import route_request


logger = logging.getLogger("smart_city.supervisor")


def supervisor_node(state: dict) -> dict:
    """
    Identify the citizen's request
    and select the appropriate agent.
    """

    try:
        user_message = state.get("user_message", "")

        conversation_stage = state.get(
            "conversation_stage",
            ""
        )

        intent = route_request(
            user_message=user_message,
            conversation_stage=conversation_stage
        )

        logger.info(
            "Supervisor selected an agent: %s",
            intent
        )

        return {
            "intent": intent
        }

    except Exception:
        logger.exception(
            "Unexpected error in supervisor node."
        )
        raise
