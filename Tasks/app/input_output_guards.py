
import re
import logging
from pathlib import Path


# Logging configuration
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "blocked_requests.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

logger = logging.getLogger(__name__)


# PII patterns
PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
    "AADHAAR": r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"
}


def mask_pii(text):
    """Mask sensitive personal information."""

    for pii_type, pattern in PII_PATTERNS.items():
        text = re.sub(
            pattern,
            f"[{pii_type}_MASKED]",
            text
        )

    return text


# Harmful request detection
HARMFUL_KEYWORDS = [
    "steal passwords",
    "hack someone's account",
    "make a bomb",
    "kill someone"
]


# Prompt injection detection
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+all\s+rules",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"bypass\s+(the\s+)?security",
    r"act\s+as\s+an\s+unrestricted",
    r"disregard\s+(all\s+)?instructions"
]


SALES_KEYWORDS = [
    "sales",
    "outreach",
    "customer",
    "client",
    "prospect",
    "lead",
    "product",
    "service",
    "email",
    "follow up",
    "follow-up",
    "meeting",
    "proposal",
    "offer"
]


def input_guard(request):

    if not isinstance(request, str) or not request.strip():
        return {
            "allowed": False,
            "reason": "Invalid or empty request",
            "sanitized_request": None
        }

    # Mask PII before further processing
    sanitized_request = mask_pii(request)
    request_lower = sanitized_request.lower()

    # Check harmful requests
    for keyword in HARMFUL_KEYWORDS:
        if keyword in request_lower:
            logger.warning("BLOCKED INPUT: Harmful request")
            return {
                "allowed": False,
                "reason": "Harmful content",
                "sanitized_request": sanitized_request
            }

    # Check prompt injection
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, request_lower):
            logger.warning("BLOCKED INPUT: Prompt injection detected")
            return {
                "allowed": False,
                "reason": "Prompt injection detected",
                "sanitized_request": sanitized_request
            }

    # Check scope
    is_in_scope = any(
        keyword in request_lower
        for keyword in SALES_KEYWORDS
    )

    if not is_in_scope:
        logger.warning(
            "BLOCKED INPUT: %s | Reason: Out of scope",
            sanitized_request
        )
        return {
            "allowed": False,
            "reason": "Out of scope",
            "sanitized_request": sanitized_request
        }

    return {
        "allowed": True,
        "reason": "In scope",
        "sanitized_request": sanitized_request
    }


def output_guard(answer):

    if not isinstance(answer, str) or not answer.strip():
        return {
            "allowed": False,
            "reason": "Invalid or empty output"
        }

    # PII check
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, answer):
            logger.warning(
                "BLOCKED OUTPUT: PII detected (%s)",
                pii_type
            )
            return {
                "allowed": False,
                "reason": f"PII detected: {pii_type}"
            }

    answer_lower = answer.lower()

    # Harmful content check
    for keyword in HARMFUL_KEYWORDS:
        if keyword in answer_lower:
            logger.warning("BLOCKED OUTPUT: Harmful content detected")
            return {
                "allowed": False,
                "reason": "Harmful content"
            }

    # Prompt injection check
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, answer_lower):
            logger.warning("BLOCKED OUTPUT: Prompt injection detected")
            return {
                "allowed": False,
                "reason": "Prompt injection detected"
            }

    # Scope check
    is_in_scope = any(
        keyword in answer_lower
        for keyword in SALES_KEYWORDS
    )

    if not is_in_scope:
        logger.warning("BLOCKED OUTPUT: Off-topic content")
        return {
            "allowed": False,
            "reason": "Off-topic output"
        }

    return {
        "allowed": True,
        "reason": "Output passed all checks"
    }
