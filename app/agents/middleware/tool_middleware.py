
import logging
from functools import wraps

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from sqlalchemy.exc import OperationalError, TimeoutError as SQLAlchemyTimeoutError


logger = logging.getLogger("smart_city.tools")


RETRYABLE_ERRORS = (
    OperationalError,
    SQLAlchemyTimeoutError,
    ConnectionError,
    TimeoutError
)


def tool_retry(func):
    """
    Retry a tool only when a temporary connection error occurs.
    """

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(
            multiplier=1,
            min=1,
            max=5
        ),
        retry=retry_if_exception_type(RETRYABLE_ERRORS),
        before_sleep=lambda retry_state: logger.warning(
            "Temporary tool error. Retrying %s (attempt %s).",
            func.__name__,
            retry_state.attempt_number
        ),
        reraise=True
    )
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper
