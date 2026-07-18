import base64
import sys

sys.stdout.reconfigure(encoding="utf-8")


def extract_body(payload):
    plain_text = None
    html_text = None

    if "parts" in payload:
        for part in payload["parts"]:
            mime = part.get("mimeType")
            data = part.get("body", {}).get("data")

            if data:
                decoded = base64.urlsafe_b64decode(data).decode(
                    "utf-8",
                    errors="ignore"
                )

                if mime == "text/plain" and not plain_text:
                    plain_text = decoded

                elif mime == "text/html" and not html_text:
                    html_text = decoded

            nested = extract_body(part)

            if nested and not plain_text:
                plain_text = nested

        return plain_text or html_text or ""

    data = payload.get("body", {}).get("data")

    if data:
        return base64.urlsafe_b64decode(data).decode(
            "utf-8",
            errors="ignore"
        )

    return ""


def parse_email(msg):
    headers = msg.get("payload", {}).get("headers", [])

    def get_header(name):
        return next(
            (
                h["value"]
                for h in headers
                if h.get("name", "").lower() == name.lower()
            ),
            ""
        )

    return {
        "id": msg.get("id"),
        "thread_id": msg.get("threadId"),
        "subject": get_header("Subject"),
        "sender": get_header("From"),
        "date": get_header("Date"),
        "snippet": msg.get("snippet", ""),
        "body": extract_body(msg.get("payload", {})),
    }


def fetch_emails(service, max_results=5, query="is:unread"):
    results = service.users().messages().list(
        userId="me",
        maxResults=max_results,
        q=query
    ).execute()

    messages = results.get("messages", [])
    clean_emails = []

    for message in messages:
        msg = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        clean_emails.append(parse_email(msg))

    return clean_emails


if __name__ == "__main__":
    from run import service

    emails = fetch_emails(
        service=service,
        max_results=3,
        query="is:unread newer_than:7d"
    )

    for email in emails:
        print("\n====================")
        print("Subject:", email["subject"])
        print("From:", email["sender"])
        print("Date:", email["date"])
        print("Snippet:", email["snippet"])
        print("Body preview:\n", email["body"])