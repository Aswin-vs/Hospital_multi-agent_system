import re
import logging

logger = logging.getLogger(__name__)

# Keywords indicating clinical/diagnostic questions
CLINICAL_KEYWORDS = [
    r"(?i)\bdiagnose\b",
    r"(?i)\bsymptoms?\b",
    r"(?i)\bdosage\b",
    r"(?i)\btreatment\b",
    r"(?i)\bhow\s+much\s+(should\s+i|to)\s+take\b",
    r"(?i)\bwhat\s+disease\b",
    r"(?i)\bmy\s+chest\b",
    r"(?i)\bbleeding\b",
]

def check_medical_refusal(text: str) -> bool:
    """
    Checks if the user text asks for clinical or diagnostic advice.
    Returns True if a clinical question is detected.
    """
    for pattern in CLINICAL_KEYWORDS:
        if re.search(pattern, text):
            logger.warning(f"Medical advice request detected! Pattern: {pattern}")
            return True
    return False
