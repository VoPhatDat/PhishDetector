from email import policy
from email.parser import BytesParser
from email.message import Message
from typing import List

from .models import AttachmentData, EmailData


class EmailParser:
    """Parse .eml content into a structured EmailData model."""

    def _decode_body(self, part: Message) -> str:
        payload = part.get_payload(decode=True)
        if payload is None:
            return ""

        charset = part.get_content_charset() or "utf-8"
        try:
            return payload.decode(charset, errors="replace")
        except LookupError:
            return payload.decode("utf-8", errors="replace")

    def parse(self, filepath: str) -> EmailData:
        with open(filepath, "rb") as f:
            msg = BytesParser(policy=policy.default).parse(f)

        headers = {key: value for key, value in msg.items()}
        body_text = ""
        body_html = ""
        attachments: List[AttachmentData] = []

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = part.get_content_disposition()
                filename = part.get_filename()

                if disposition == "attachment" and filename:
                    payload = part.get_payload(decode=True) or b""
                    attachments.append(
                        AttachmentData(
                            filename=filename,
                            content_type=content_type,
                            size=len(payload),
                        )
                    )
                elif content_type == "text/plain":
                    body_text += self._decode_body(part)
                elif content_type == "text/html":
                    body_html += self._decode_body(part)
        else:
            content_type = msg.get_content_type()
            if content_type == "text/plain":
                body_text = self._decode_body(msg)
            elif content_type == "text/html":
                body_html = self._decode_body(msg)

        return EmailData(
            headers=headers,
            subject=msg.get("Subject"),
            sender=msg.get("From"),
            recipient=msg.get("To"),
            date=msg.get("Date"),
            body_text=body_text,
            body_html=body_html,
            attachments=attachments,
            raw_message=msg,
        )