from parser.email_parser import EmailParser

parser = EmailParser()

email = parser.parse("samples/sample.eml")

print(email.sender)
print(email.recipient)
print(email.subject)
print(email.date)

print("=" * 40)

print(email.attachments)

print("=" * 40)

for k, v in email.headers.items():
    print(f"{k}: {v}")