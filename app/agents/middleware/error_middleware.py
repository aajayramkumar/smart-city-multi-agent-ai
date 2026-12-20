import logging
from functools import wraps

logger = logging.getLogger("smart_city.errors")


def handle_errors(func):
    """
    Centralized error handling for agents and tools.
    """

    @wraps(func)
    def wrapper(*args, **kwargs):

        try:
            return func(*args, **kwargs)

        except Exception:
            logger.exception(
                "Execution failed in %s",
                func.__name__
            )

            return {
                "success": False,
                "message": "Something went wrong. Please try again."
            }

    return wrapper
