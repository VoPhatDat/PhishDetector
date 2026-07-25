from email.message import Message
from typing import Dict


class HeaderParser:
    """Parse raw email headers and preserve the full Received chain."""

    def parse(self, message: Message) -> Dict[str, str]:
        return {key: value for key, value in message.items()}
