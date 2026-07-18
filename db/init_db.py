from db.connections import get_connection

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gmail_message_id TEXT UNIQUE NOT NULL,
                sender TEXT,
                subject TEXT,
                received_at TEXT,
                body_preview TEXT,
                classification TEXT,
                processed_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id INTEGER NOT NULL,
                company TEXT,
                role TEXT,
                interview_date TEXT,
                interview_type TEXT,
                contact_person TEXT,
                confidence REAL,
                FOREIGN KEY (email_id) REFERENCES emails(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rejections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id INTEGER NOT NULL,
                company TEXT,
                role TEXT,
                reason TEXT,
                confidence REAL,
                FOREIGN KEY (email_id) REFERENCES emails(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS status_updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id INTEGER NOT NULL,
                company TEXT,
                role TEXT,
                status TEXT,
                confidence REAL,
                FOREIGN KEY (email_id) REFERENCES emails(id)
            )
        """)

        conn.commit()



if __name__ == "__main__":
    init_db()
    print("Database initialized")