
from typing import Literal


def route_request(
    user_message: str,
    conversation_stage: str = ""
) -> Literal[
    "complaint",
    "tracking",
    "department",
    "information"
]:

    message = user_message.lower().strip()

    # 1. Continue an existing complaint conversation
    if conversation_stage in [
        "collecting_name",
        "collecting_phone",
        "collecting_department",
        "collecting_title",
        "collecting_description",
        "awaiting_confirmation"
    ]:
        return "complaint"

    # 2. Department status updates
    update_actions = ["update", "change", "set", "mark"]

    status_words = [
        "status",
        "resolved",
        "in progress"
    ]

    if (
        any(action in message for action in update_actions)
        and any(word in message for word in status_words)
    ):
        return "department"

    # 3. Complaint tracking
    tracking_phrases = [
        "track complaint",
        "track my complaint",
        "check complaint status",
        "check status",
        "complaint status",
        "track my"
    ]

    if any(phrase in message for phrase in tracking_phrases):
        return "tracking"

    # 4. Complaint registration
    complaint_phrases = [
        "register complaint",
        "register a complaint",
        "submit complaint",
        "submit a complaint",
        "report a problem",
        "report an issue",
        "report a complaint",
        "report water leakage",
        "report electricity problem",
        "report road damage",
        "report garbage problem",
        "report drainage problem",
        "i want to complain",
        "i want to register",
        "i want to report",
        "file a complaint",
        "raise a complaint",
        "create a complaint"
    ]

    if any(phrase in message for phrase in complaint_phrases):
        return "complaint"

    # 5. General information
    return "information"
