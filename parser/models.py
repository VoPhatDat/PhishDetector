from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any


@dataclass
class AttachmentData:
    filename: Optional[str] = None
    content_type: Optional[str] = None
    size: int = 0


@dataclass
class EmailData:
    headers: Dict[str, str]
    subject: Optional[str]
    sender: Optional[str]
    recipient: Optional[str]
    date: Optional[str]
    body_text: str
    body_html: str
    attachments: List[AttachmentData] = field(default_factory=list)
    raw_message: Any = None