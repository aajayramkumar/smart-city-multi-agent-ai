
from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class SmartCityState(TypedDict, total=False):

    # Authorization
    staff_authorized: bool

    # Citizen request
    user_message: str

    # Supervisor
    intent: str

    # Agent response
    response: str

    # Tool result
    tool_result: dict

    # Citizen information
    full_name: str
    phone: str

    # Complaint information
    complaint_number: str
    department_name: str
    title: str
    description: str

    # Complaint conversation
    conversation_stage: str
    pending_complaint: dict

    # Idempotency protection
    idempotency_key: str

    # Department information
    new_status: str
    remarks: str

    # Conversation memory
    messages: Annotated[list[AnyMessage], add_messages]

    # Error handling
    error: str
