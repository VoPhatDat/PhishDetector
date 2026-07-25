from email.message import Message
from typing import List


class AttachmentParser:
    """Extract attachment metadata from a parsed MIME message."""

    def parse(self, message: Message) -> List[dict]:
        attachments: List[dict] = []

        if message.is_multipart():
            for part in message.walk():
                content_disposition = part.get_content_disposition()
                filename = part.get_filename()
                if content_disposition == "attachment" and filename:
                    attachments.append(
                        {
                            "filename": filename,
                            "content_type": part.get_content_type(),
                            "size": len(part.get_payload(decode=True) or b""),
                        }
                    )

        return attachments
