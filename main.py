import asyncio
import json
from datetime import datetime

from run import service
from fetch_emails import fetch_emails

from db.init_db import init_db
from db.db_write import (
    email_exists,
    save_email,
    save_job_interview,
    save_rejection,
    save_status_update,
)

from ai_layer.agents import emails_classificator_agent


POLL_INTERVAL_SECONDS = 600
MAX_EMAILS_PER_POLL = 10
GMAIL_QUERY = "is:unread newer_than:7d"


def build_email_input(email: dict) -> str:
    return f"""
Subject: {email.get("subject")}

From: {email.get("sender")}

Date: {email.get("date")}

Body:
{email.get("body")}
""".strip()


def parse_agent_output(output):
    if isinstance(output, dict):
        return output

    if not isinstance(output, str):
        raise ValueError("Agent output is not a string or dict")

    output = output.strip()

    # in case model returns ```json ... ```
    if output.startswith("```"):
        output = output.replace("```json", "").replace("```", "").strip()

    return json.loads(output)


async def process_email(email: dict):
    gmail_message_id = email.get("id")

    if not gmail_message_id:
        print("Skipping email without Gmail message ID")
        return

    if email_exists(gmail_message_id):
        print(f"Skipping already processed email: {gmail_message_id}")
        return

    email_input = build_email_input(email)

    raw_result = await emails_classificator_agent(email_input)
    result = parse_agent_output(raw_result)

    email_id = save_email(email, result)

    email_type = result.get("type")

    if email_type == "job_interview":
        save_job_interview(email_id, result)

    elif email_type == "rejection":
        save_rejection(email_id, result)

    elif email_type == "status_update":
        save_status_update(email_id, result)

    elif email_type == "other":
        pass

    else:
        print(f"Unknown classification type: {email_type}")

    print(f"Processed email: {email.get('subject')} -> {email_type}")


async def poll_once():
    print("\n==============================")
    print(f"Polling Gmail at {datetime.now().isoformat()}")
    print("==============================")

    emails = fetch_emails(
        service=service,
        max_results=MAX_EMAILS_PER_POLL,
        query=GMAIL_QUERY,
    )

    print(f"Fetched {len(emails)} emails")

    for email in emails:
        try:
            await process_email(email)
        except Exception as e:
            print("Failed to process email")
            print("Subject:", email.get("subject"))
            print("Error:", e)


async def main():
    init_db()

    while True:
        await poll_once()
        await asyncio.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    asyncio.run(main())