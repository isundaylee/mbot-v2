import re


def strip_formatting(text: str) -> str:
    """Strip Slack auto-link markup (e.g. <tel:1297980|129 79 80>) to plain text."""
    return re.sub(r"<[^|>]+\|([^>]+)>", r"\1", text)
