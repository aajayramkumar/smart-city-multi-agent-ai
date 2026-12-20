
import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError
)


logger = logging.getLogger("smart_city.model")


BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")


API_KEY = os.getenv("OPENROUTER_API_KEY")

BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL",
    "https://openrouter.ai/api/v1"
)

PRIMARY_MODEL = os.getenv("PRIMARY_MODEL")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL")


if not API_KEY:
    logger.error("OpenRouter API key is missing.")
    raise ValueError("OpenRouter API key is missing!")

if not PRIMARY_MODEL or not FALLBACK_MODEL:
    logger.error("Primary or fallback model configuration is missing.")
    raise ValueError("Model configuration is missing!")


def create_model(model_name: str):
    """Create a configured ChatOpenAI model."""

    try:
        model = ChatOpenAI(
            model=model_name,
            api_key=API_KEY,
            base_url=BASE_URL,
            temperature=0
        )

        logger.info("Chat model initialized successfully.")

        return model

    except Exception:
        logger.exception("Failed to initialize chat model.")
        raise


primary_llm = create_model(PRIMARY_MODEL)
fallback_llm = create_model(FALLBACK_MODEL)


def get_model(task: str = "general"):
    """Select a model with controlled retries and fallback."""

    simple_tasks = {"information", "faq", "greeting"}

    if task.lower() in simple_tasks:
        selected_model = fallback_llm
        backup_model = primary_llm
    else:
        selected_model = primary_llm
        backup_model = fallback_llm

    logger.info("Selecting AI model for task: %s", task)

    retryable_errors = (
        APIConnectionError,
        APITimeoutError,
        RateLimitError,
        InternalServerError
    )

    selected_model = selected_model.with_retry(
        retry_if_exception_type=retryable_errors,
        stop_after_attempt=3,
        wait_exponential_jitter=True
    )

    backup_model = backup_model.with_retry(
        retry_if_exception_type=retryable_errors,
        stop_after_attempt=2,
        wait_exponential_jitter=True
    )

    return selected_model.with_fallbacks([backup_model])
