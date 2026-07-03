from dataclasses import dataclass, field
from typing import List, Dict, Optional

# Tạo một data struct dùng chung cho Email
@dataclass
class EmailData:
    headers: Dict[str, str]
    subject: Optional[str]
    sender: Optional[str]
    recipient: Optional[str]
    date: Optional[str]
    body_text: str
    body_html: str
    attachments: List[str] = field(default_factory=list)