
import re


# Patterns for common personal information
PII_PATTERNS = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "PHONE": re.compile(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
    )
}


def mask_pii(text: str):
    """
    Detect and mask common PII before sending text to an LLM.
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string")

    masked_text = text
    detected_pii = []

    for pii_type, pattern in PII_PATTERNS.items():

        matches = pattern.findall(masked_text)

        if matches:
            detected_pii.extend(
                [pii_type] * len(matches)
            )

            masked_text = pattern.sub(
                f"[{pii_type}_REDACTED]",
                masked_text
            )

    return {
        "masked_text": masked_text,
        "pii_detected": bool(detected_pii),
        "detected_types": list(dict.fromkeys(detected_pii))
    }
