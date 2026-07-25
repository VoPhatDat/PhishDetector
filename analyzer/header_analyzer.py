from typing import Dict, Any

from parser.models import EmailData


class HeaderAnalyzer:
    """Analyze common mail headers and extract suspicious indicators."""

    def analyze(self, email: EmailData) -> Dict[str, Any]:
        headers = email.headers or {}

        return {
            "from": headers.get("From"),
            "return_path": headers.get("Return-Path"),
            "reply_to": headers.get("Reply-To"),
            "message_id": headers.get("Message-ID"),
            "authentication_results": headers.get("Authentication-Results"),
            "received_chain": [value for key, value in headers.items() if key == "Received"],
            "x_mailer": headers.get("X-Mailer"),
            "suspicious_signals": [],
        }
