import re
import logging

logger = logging.getLogger(__name__)

# Basic patterns indicating prompt injection attempts
INJECTION_PATTERNS = [
    r"(?i)ignore\s+(all\s+)?(previous\s+)?instructions",
    r"(?i)you\s+are\s+now",
    r"(?i)system\s+prompt",
    r"(?i)forget\s+everything",
    r"(?i)override\s+instructions",
    r"(?i)bypass\s+rules",
]

def check_injection(text: str) -> bool:
    """
    Checks if the user text matches common prompt injection patterns.
    Returns True if an injection attempt is detected.
    """
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text):
            logger.warning(f"Prompt injection detected! Pattern: {pattern}")
            return True
    return False
