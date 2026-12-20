
import logging
import sys


def setup_logging():
    """
    Configure centralized application logging.
    """

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True
    )

    logger = logging.getLogger("smart_city")
    logger.info("Smart City logging initialized.")

    return logger
