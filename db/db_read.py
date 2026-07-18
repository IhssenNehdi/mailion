from db.connections import get_connection


def rows_to_dicts(rows):
    return [dict(row) for row in rows]


def _build_where(filters):
    clauses = []
    values = []

    for column, operator, value in filters:
        if value is None:
            continue

        if operator == "LIKE":
            clauses.append(f"{column} LIKE ?")
            values.append(f"%{value}%")
        else:
            clauses.append(f"{column} {operator} ?")
            values.append(value)

    where_sql = ""
    if clauses:
        where_sql = "WHERE " + " AND ".join(clauses)

    return where_sql, values


def _validate_order_by(order_by, allowed_columns):
    if order_by not in allowed_columns:
        raise ValueError(f"Invalid order_by column: {order_by}")


def read_from_emails(
    limit=50000,
    gmail_message_id=None,
    classification=None,
    sender=None,
    subject_contains=None,
    received_after=None,
    received_before=None,
    processed_after=None,
    processed_before=None,
    order_by="processed_at",
    descending=True,
):
    allowed_order_columns = {
        "id",
        "received_at",
        "processed_at",
        "classification",
        "sender",
        "subject",
    }

    _validate_order_by(order_by, allowed_order_columns)

    filters = [
        ("gmail_message_id", "=", gmail_message_id),
        ("classification", "=", classification),
        ("sender", "LIKE", sender),
        ("subject", "LIKE", subject_contains),
        ("received_at", ">=", received_after),
        ("received_at", "<=", received_before),
        ("processed_at", ">=", processed_after),
        ("processed_at", "<=", processed_before),
    ]

    where_sql, values = _build_where(filters)
    direction = "DESC" if descending else "ASC"

    query = f"""
        SELECT *
        FROM emails
        {where_sql}
        ORDER BY {order_by} {direction}
        LIMIT ?
    """

    values.append(limit)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        return rows_to_dicts(cursor.fetchall())


def read_from_interviews(
    limit=50000,
    company=None,
    role=None,
    interview_after=None,
    interview_before=None,
    interview_type=None,
    received_after=None,
    received_before=None,
    min_confidence=None,
    order_by="processed_at",
    descending=True,
):
    allowed_order_columns = {
        "id",
        "company",
        "role",
        "interview_date",
        "interview_type",
        "confidence",
        "received_at",
        "processed_at",
    }

    _validate_order_by(order_by, allowed_order_columns)

    filters = [
        ("ji.company", "LIKE", company),
        ("ji.role", "LIKE", role),
        ("ji.interview_date", ">=", interview_after),
        ("ji.interview_date", "<=", interview_before),
        ("ji.interview_type", "=", interview_type),
        ("e.received_at", ">=", received_after),
        ("e.received_at", "<=", received_before),
        ("ji.confidence", ">=", min_confidence),
    ]

    where_sql, values = _build_where(filters)
    direction = "DESC" if descending else "ASC"

    order_column = {
        "id": "ji.id",
        "company": "ji.company",
        "role": "ji.role",
        "interview_date": "ji.interview_date",
        "interview_type": "ji.interview_type",
        "confidence": "ji.confidence",
        "received_at": "e.received_at",
        "processed_at": "e.processed_at",
    }[order_by]

    query = f"""
        SELECT
            ji.id,
            ji.email_id,
            ji.company,
            ji.role,
            ji.interview_date,
            ji.interview_type,
            ji.contact_person,
            ji.confidence,
            e.gmail_message_id,
            e.sender,
            e.subject,
            e.received_at,
            e.body_preview,
            e.processed_at
        FROM job_interviews ji
        JOIN emails e ON ji.email_id = e.id
        {where_sql}
        ORDER BY {order_column} {direction}
        LIMIT ?
    """

    values.append(limit)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        return rows_to_dicts(cursor.fetchall())


def read_from_rejections(
    limit=50000,
    company=None,
    role=None,
    reason_contains=None,
    received_after=None,
    received_before=None,
    min_confidence=None,
    order_by="processed_at",
    descending=True,
):
    allowed_order_columns = {
        "id",
        "company",
        "role",
        "reason",
        "confidence",
        "received_at",
        "processed_at",
    }

    _validate_order_by(order_by, allowed_order_columns)

    filters = [
        ("r.company", "LIKE", company),
        ("r.role", "LIKE", role),
        ("r.reason", "LIKE", reason_contains),
        ("e.received_at", ">=", received_after),
        ("e.received_at", "<=", received_before),
        ("r.confidence", ">=", min_confidence),
    ]

    where_sql, values = _build_where(filters)
    direction = "DESC" if descending else "ASC"

    order_column = {
        "id": "r.id",
        "company": "r.company",
        "role": "r.role",
        "reason": "r.reason",
        "confidence": "r.confidence",
        "received_at": "e.received_at",
        "processed_at": "e.processed_at",
    }[order_by]

    query = f"""
        SELECT
            r.id,
            r.email_id,
            r.company,
            r.role,
            r.reason,
            r.confidence,
            e.gmail_message_id,
            e.sender,
            e.subject,
            e.received_at,
            e.body_preview,
            e.processed_at
        FROM rejections r
        JOIN emails e ON r.email_id = e.id
        {where_sql}
        ORDER BY {order_column} {direction}
        LIMIT ?
    """

    values.append(limit)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        return rows_to_dicts(cursor.fetchall())


def read_from_status_updates(
    limit=50000,
    company=None,
    role=None,
    status=None,
    status_contains=None,
    received_after=None,
    received_before=None,
    min_confidence=None,
    order_by="processed_at",
    descending=True,
):
    allowed_order_columns = {
        "id",
        "company",
        "role",
        "status",
        "confidence",
        "received_at",
        "processed_at",
    }

    _validate_order_by(order_by, allowed_order_columns)

    filters = [
        ("su.company", "LIKE", company),
        ("su.role", "LIKE", role),
        ("su.status", "=", status),
        ("su.status", "LIKE", status_contains),
        ("e.received_at", ">=", received_after),
        ("e.received_at", "<=", received_before),
        ("su.confidence", ">=", min_confidence),
    ]

    where_sql, values = _build_where(filters)
    direction = "DESC" if descending else "ASC"

    order_column = {
        "id": "su.id",
        "company": "su.company",
        "role": "su.role",
        "status": "su.status",
        "confidence": "su.confidence",
        "received_at": "e.received_at",
        "processed_at": "e.processed_at",
    }[order_by]

    query = f"""
        SELECT
            su.id,
            su.email_id,
            su.company,
            su.role,
            su.status,
            su.confidence,
            e.gmail_message_id,
            e.sender,
            e.subject,
            e.received_at,
            e.body_preview,
            e.processed_at
        FROM status_updates su
        JOIN emails e ON su.email_id = e.id
        {where_sql}
        ORDER BY {order_column} {direction}
        LIMIT ?
    """

    values.append(limit)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        return rows_to_dicts(cursor.fetchall())