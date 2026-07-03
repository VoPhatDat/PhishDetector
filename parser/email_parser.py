from email import policy
from email.parser import BytesParser

from .models import EmailData


class EmailParser:

    def parse(self, filepath: str) -> EmailData:

        with open(filepath, "rb") as f:
            msg = BytesParser(policy=policy.default).parse(f)

        headers = dict(msg.items())
        body_text = ""
        body_html = ""
        attachments = []

        if msg.is_multipart():

            for part in msg.walk():

                content_type = part.get_content_type()
                disposition = part.get_content_disposition()

                if disposition == "attachment":
                    filename = part.get_filename()
                    if filename:
                        attachments.append(filename)

                elif content_type == "text/plain":
                    body_text += part.get_content()

                elif content_type == "text/html":
                    body_html += part.get_content()

        else:

            if msg.get_content_type() == "text/plain":
                body_text = msg.get_content()

            elif msg.get_content_type() == "text/html":
                body_html = msg.get_content()

        return EmailData(
            headers=headers,
            subject=msg.get("Subject"),
            sender=msg.get("From"),
            recipient=msg.get("To"),
            date=msg.get("Date"),
            body_text=body_text,
            body_html=body_html,
            attachments=attachments
        )