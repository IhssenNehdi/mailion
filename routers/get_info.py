from typing import Optional

from fastapi import APIRouter

from db.db_read import (
    read_from_emails,
    read_from_interviews,
    read_from_rejections,
    read_from_status_updates,
)


router = APIRouter()


@router.get("/emails")
def get_emails(
    limit: int = 5000,
    classification: Optional[str] = None,
    sender: Optional[str] = None,
    subject_contains: Optional[str] = None,
):
    return read_from_emails(
        limit=limit,
        classification=classification,
        sender=sender,
        subject_contains=subject_contains,
    )


@router.get("/interviews")
def get_interviews(
    limit: int = 5000,
    company: Optional[str] = None,
    role: Optional[str] = None,
):
    return read_from_interviews(
        limit=limit,
        company=company,
        role=role,
    )


@router.get("/rejections")
def get_rejections(
    limit: int = 5000,
    company: Optional[str] = None,
    role: Optional[str] = None,
):
    return read_from_rejections(
        limit=limit,
        company=company,
        role=role,
    )


@router.get("/status-updates")
def get_status_updates(
    limit: int = 5000,
    company: Optional[str] = None,
    role: Optional[str] = None,
    status: Optional[str] = None,
):
    return read_from_status_updates(
        limit=limit,
        company=company,
        role=role,
        status=status,
    )