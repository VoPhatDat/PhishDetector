def normalize_text(value: str | None) -> str:
    """Normalize whitespace and empty string values."""
    if not value:
        return ""
    return " ".join(value.split())
