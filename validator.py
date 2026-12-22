"""Layer 4: make sure the AI output is complete and uses allowed values."""
ALLOWED = {
    "category": {"Bug Report", "Feature Request", "Billing Issue", "General Inquiry", "Feedback"},
    "priority": {"Low", "Medium", "High", "Urgent"},
    "sentiment": {"Positive", "Neutral", "Negative"},
}
REQUIRED = ["category", "priority", "sentiment", "product", "auto_reply"]


def validate(result: dict) -> dict:
    for key in REQUIRED:
        if key not in result or not str(result[key]).strip():
            raise ValueError(f"missing field: {key}")
    for key, allowed in ALLOWED.items():
        if result[key] not in allowed:
            raise ValueError(f"invalid {key}: {result[key]!r}")
    return {k: str(result[k]).strip() for k in REQUIRED}
