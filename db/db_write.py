from db.connections import get_connection
from datetime import datetime




def email_exists(gmail_message_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM emails WHERE gmail_message_id = ?",
            (gmail_message_id,)
        )
        return cursor.fetchone() is not None


def save_email(email, classification):
    """
    email = {
        "id": gmail_message_id,
        "sender": "...",
        "subject": "...",
        "date": "...",
        "body": "..."
    }

    classification = {
        "type": "job_interview" | "rejection" | "status_update" | "other",
        ...
    }
    """

    body = email.get("body") or ""

    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO emails (
                gmail_message_id,
                sender,
                subject,
                received_at,
                body_preview,
                classification,
                processed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            email.get("id"),
            email.get("sender"),
            email.get("subject"),
            email.get("date"),
            body,
            classification.get("type"),
            datetime.utcnow().isoformat()
        ))

        conn.commit()
        return cursor.lastrowid


def save_job_interview(email_id, result):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO job_interviews (
                email_id,
                company,
                role,
                interview_date,
                interview_type,
                contact_person,
                confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            email_id,
            result.get("company"),
            result.get("role"),
            result.get("interview_date"),
            result.get("interview_type"),
            result.get("contact_person"),
            result.get("confidence")
        ))

        conn.commit()


def save_rejection(email_id, result):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO rejections (
                email_id,
                company,
                role,
                reason,
                confidence
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            email_id,
            result.get("company"),
            result.get("role"),
            result.get("reason"),
            result.get("confidence")
        ))

        conn.commit()


def save_status_update(email_id, result):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO status_updates (
                email_id,
                company,
                role,
                status,
                confidence
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            email_id,
            result.get("company"),
            result.get("role"),
            result.get("status"),
            result.get("confidence")
        ))

        conn.commit()