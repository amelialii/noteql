import hashlib
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is not set. Add it to a .env file in this folder.")
    return psycopg.connect(url)

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                path TEXT NOT NULL,
                title TEXT,
                body TEXT,
                content_hash TEXT
            )
        """)

def insert_note(path, title, body):
    note_id = hashlib.sha256(path.encode()).hexdigest()[:16]
    content_hash = hashlib.sha256(body.encode()).hexdigest()[:16]
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO notes (id, path, title, body, content_hash)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                title = EXCLUDED.title,
                body = EXCLUDED.body,
                content_hash = EXCLUDED.content_hash
            """,
            (note_id, path, title, body, content_hash)
        )

def search_notes(query):
    with connect() as conn:
        return conn.execute(
            "SELECT path, title FROM notes WHERE body ILIKE %s",
            (f"%{query}%",)
        ).fetchall()
