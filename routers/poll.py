import json
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from run import service
from fetch_emails import fetch_emails

from db.db_write import (
    email_exists,
    save_email,
    save_job_interview,
    save_rejection,
    save_status_update,
)

from ai_layer.agents import emails_classificator_agent


router = APIRouter()


class PollRequest(BaseModel):
    max_results: int = 10
    query: Optional[str] = None
    unread: bool = True
    newer_than_days: Optional[int] = 7
    older_than_days: Optional[int] = None
    after: Optional[str] = None      # format: YYYY/MM/DD
    before: Optional[str] = None     # format: YYYY/MM/DD
    from_sender: Optional[str] = None
    label: Optional[str] = None


def build_gmail_query(req: PollRequest) -> str:
    if req.query:
        return req.query

    parts = []

    if req.unread:
        parts.append("is:unread")

    if req.newer_than_days:
        parts.append(f"newer_than:{req.newer_than_days}d")

    if req.older_than_days:
        parts.append(f"older_than:{req.older_than_days}d")

    if req.after:
        parts.append(f"after:{req.after}")

    if req.before:
        parts.append(f"before:{req.before}")

    if req.from_sender:
        parts.append(f"from:{req.from_sender}")

    if req.label:
        parts.append(f"label:{req.label}")

    return " ".join(parts)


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

    output = str(output).strip()

    if output.startswith("```"):
        output = output.replace("```json", "").replace("```", "").strip()

    return json.loads(output)


@router.post("/")
async def poll_gmail(req: PollRequest):
    gmail_query = build_gmail_query(req)

    emails = fetch_emails(
        service=service,
        max_results=req.max_results,
        query=gmail_query,
    )

    summary = {
        "query": gmail_query,
        "fetched": len(emails),
        "processed": 0,
        "skipped": 0,
        "failed": 0,
        "job_interviews": 0,
        "rejections": 0,
        "status_updates": 0,
        "others": 0,
        "errors": [],
    }

    for email in emails:
        gmail_message_id = email.get("id")

        try:
            if email_exists(gmail_message_id):
                summary["skipped"] += 1
                continue

            email_input = build_email_input(email)

            raw_result = await emails_classificator_agent(email_input)
            result = parse_agent_output(raw_result)

            email_id = save_email(email, result)

            email_type = result.get("type")

            if email_type == "job_interview":
                save_job_interview(email_id, result)
                summary["job_interviews"] += 1

            elif email_type == "rejection":
                save_rejection(email_id, result)
                summary["rejections"] += 1

            elif email_type == "status_update":
                save_status_update(email_id, result)
                summary["status_updates"] += 1

            else:
                summary["others"] += 1

            summary["processed"] += 1

        except Exception as e:
            summary["failed"] += 1
            summary["errors"].append({
                "gmail_message_id": gmail_message_id,
                "subject": email.get("subject"),
                "error": str(e),
            })

    return summary