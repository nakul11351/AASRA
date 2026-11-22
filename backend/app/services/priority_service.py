PRIORITY_MAPPING = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "LOW": 4
}

def calculate_priority(severity: str) -> int:
    return PRIORITY_MAPPING[severity.upper()]
