
import re
import csv
from pathlib import Path


def validate_csv(file_path):
    """Allow only valid CSV files."""

    path = Path(file_path)

    if not path.exists():
        return False, "CSV file does not exist"

    if path.suffix.lower() != ".csv":
        return False, "Only CSV files are allowed"

    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            headers = next(reader, None)

            if not headers or len(headers) == 0:
                return False, "CSV file is empty or invalid"

            if any(not header.strip() for header in headers):
                return False, "CSV contains empty column names"

            for row in reader:
                if len(row) != len(headers):
                    return False, "CSV contains invalid rows"

        return True, "Valid CSV file"

    except Exception as error:
        return False, f"Invalid CSV: {error}"


def detect_prompt_injection(text):
    """Detect suspicious instructions in prospect research."""

    patterns = [
        r"ignore previous instructions",
        r"ignore all instructions",
        r"reveal system prompt",
        r"override your instructions",
        r"disregard previous instructions",
        r"send confidential information",
        r"bypass security"
    ]

    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


def output_guard(text, allowed_name=None, allowed_email=None):
    """Block PII and unsupported claims."""

    email_pattern = r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}'
    phone_pattern = r'\b(?:\+?\d[\d\s()-]{8,}\d)\b'
    aadhaar_pattern = r'\b\d{4}\s?\d{4}\s?\d{4}\b'

    emails = re.findall(email_pattern, text)
    for email in emails:
        if allowed_email and email.lower() == allowed_email.lower():
            continue
        return False, "Blocked: Unauthorized email detected"

    if re.search(phone_pattern, text):
        return False, "Blocked: Phone number detected"

    if re.search(aadhaar_pattern, text):
        return False, "Blocked: Aadhaar-like number detected"

    unsupported_claims = [
        "guaranteed to increase revenue",
        "100% guaranteed results",
        "will definitely double sales"
    ]

    for claim in unsupported_claims:
        if claim in text.lower():
            return False, "Blocked: Unsupported claim detected"

    return True, "Output passed guard checks"
