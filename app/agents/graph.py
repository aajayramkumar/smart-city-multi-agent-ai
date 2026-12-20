
import logging

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from langchain_core.messages import HumanMessage, AIMessage

from app.agents.graph_state import SmartCityState
from app.agents.supervisor_node import supervisor_node
from app.agents.ai_service import ask_ai

from app.tools.information_tool import get_department_information
from app.tools.status_tool import update_complaint_status


# ==========================================
# LOGGING
# ==========================================

logger = logging.getLogger("smart_city.graph")


# ==========================================
# 1. COMPLAINT AGENT
# ==========================================

def complaint_node(state: SmartCityState):

    logger.info(
        "Anonymous complaint registration through AI chat blocked."
    )

    return {
        "pending_complaint": {},
        "conversation_stage": "",
        "idempotency_key": "",
        "response": (
            "To register a complaint securely, please log in "
            "to your Citizen Account and use the Register Complaint "
            "service in the Citizen Dashboard.\n\n"
            "This ensures that your complaint is linked to your "
            "account and your personal information is protected."
        )
    }


# ==========================================
# 2. TRACKING AGENT
# ==========================================

def tracking_node(state: SmartCityState):

    logger.info(
        "Public complaint tracking request blocked. "
        "Citizen authentication is required."
    )

    return {
        "response": (
            "For privacy and security, complaint details "
            "can only be viewed after signing in to your "
            "citizen account.\n\n"
            "Please use the authenticated citizen complaint "
            "tracking service in the Citizen Dashboard."
        )
    }


# ==========================================
# 3. DEPARTMENT AGENT
# ==========================================

def department_node(state: SmartCityState):

    # Authorization must come from trusted backend authentication.
    if state.get("staff_authorized") is not True:

        logger.warning(
            "Unauthorized department status update attempt."
        )

        return {
            "response": (
                "Access denied. Only authorized department "
                "staff can update complaint statuses."
            )
        }

    required_fields = [
        "complaint_number",
        "new_status"
    ]

    missing_fields = [
        field for field in required_fields
        if not state.get(field)
    ]

    if missing_fields:

        return {
            "response": (
                "Please provide: "
                + ", ".join(missing_fields)
            )
        }

    try:

        result = update_complaint_status(
            complaint_number=state["complaint_number"],
            new_status=state["new_status"],
            remarks=state.get("remarks")
        )

        if result.get("success"):

            logger.info(
                "Department status update completed through graph."
            )

            return {
                "tool_result": result,
                "response": (
                    "Complaint status updated successfully!\n"
                    f"Complaint Number: {result['complaint_number']}\n"
                    f"New Status: {result['new_status']}"
                )
            }

        return {
            "tool_result": result,
            "response": result.get(
                "message",
                "Complaint status update failed."
            )
        }

    except Exception:

        logger.exception(
            "Unexpected error in department agent."
        )

        return {
            "error": "Status update failed.",
            "response": (
                "Sorry, the complaint status could not be updated."
            )
        }


# ==========================================
# 4. INFORMATION AGENT
# ==========================================

def information_node(state: SmartCityState):

    user_message = state.get("user_message", "")

    try:

        # Retrieve verified department information
        db_result = get_department_information()

        if not db_result.get("success"):

            return {
                "response": (
                    "Sorry, department information "
                    "is currently unavailable."
                )
            }

        departments = db_result.get("departments", [])

        if not departments:

            return {
                "response": (
                    "No department information is currently "
                    "available in the database."
                )
            }

        # Prepare trusted database context
        context_lines = []

        for department in departments:

            context_lines.append(
                f"Department: {department['name']}\n"
                f"Responsibilities: "
                f"{department['description'] or 'Not provided'}"
            )

        trusted_context = "\n\n".join(context_lines)

        # Retrieve previous conversation messages
        messages = state.get("messages", [])

        previous_messages = messages[:-1]

        conversation_history = "\n".join(
            f"{'Citizen' if msg.type == 'human' else 'Assistant'}: "
            f"{msg.content}"
            for msg in previous_messages
            if msg.type in ("human", "ai")
        )

        contextual_question = (
            f"Previous conversation:\n"
            f"{conversation_history or 'No previous conversation.'}\n\n"
            f"Current question:\n{user_message}"
        )

        # Generate grounded AI response
        result = ask_ai(
            user_message=contextual_question,
            task="information",
            trusted_context=trusted_context
        )

        if not result.get("success"):

            logger.warning(
                "Information AI service returned an unsuccessful result."
            )

            return {
                "error": "Information service failed.",
                "response": (
                    "Sorry, I could not process your request. "
                    "Please try again."
                )
            }

        logger.info(
            "Information agent completed successfully."
        )

        return {
            "tool_result": db_result,
            "response": result["response"]
        }

    except Exception:

        logger.exception(
            "Unexpected error in information agent."
        )

        return {
            "error": "Information agent failed.",
            "response": (
                "Sorry, the information service is temporarily "
                "unavailable."
            )
        }


# ==========================================
# 5. CONVERSATION MEMORY
# ==========================================

def record_user_message(state: SmartCityState):

    user_message = state.get("user_message", "")

    return {
        "messages": [
            HumanMessage(content=user_message)
        ]
    }


def save_assistant_message(state: SmartCityState):

    assistant_response = state.get("response", "")

    return {
        "messages": [
            AIMessage(content=assistant_response)
        ]
    }


# ==========================================
# 6. SUPERVISOR ROUTING
# ==========================================

def route_to_agent(state: SmartCityState):

    return state["intent"]


# ==========================================
# 7. CREATE LANGGRAPH WORKFLOW
# ==========================================

workflow = StateGraph(SmartCityState)

# Register conversation nodes
workflow.add_node(
    "record_user_message",
    record_user_message
)

workflow.add_node(
    "save_assistant_message",
    save_assistant_message
)

# Register supervisor
workflow.add_node(
    "supervisor",
    supervisor_node
)

# Register specialist agents
workflow.add_node("complaint", complaint_node)
workflow.add_node("tracking", tracking_node)
workflow.add_node("department", department_node)
workflow.add_node("information", information_node)


# ==========================================
# 8. DEFINE WORKFLOW EDGES
# ==========================================

workflow.add_edge(
    START,
    "record_user_message"
)

workflow.add_edge(
    "record_user_message",
    "supervisor"
)

workflow.add_conditional_edges(
    "supervisor",
    route_to_agent,
    {
        "complaint": "complaint",
        "tracking": "tracking",
        "department": "department",
        "information": "information"
    }
)

# Every specialist agent saves its response
workflow.add_edge(
    "complaint",
    "save_assistant_message"
)

workflow.add_edge(
    "tracking",
    "save_assistant_message"
)

workflow.add_edge(
    "department",
    "save_assistant_message"
)

workflow.add_edge(
    "information",
    "save_assistant_message"
)

workflow.add_edge(
    "save_assistant_message",
    END
)


# ==========================================
# 9. ENABLE CONVERSATION MEMORY
# ==========================================

memory = MemorySaver()

smart_city_graph = workflow.compile(
    checkpointer=memory
)
