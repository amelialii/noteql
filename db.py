"""Saves notes to Postgres and searches them."""

import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def connect():
    """Open a connection to the database."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is not set. Add it to a .env file in this folder.")
    return psycopg.connect(url)

def init_db():
    """Create the tables if they don't exist."""
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id SERIAL PRIMARY KEY,
                app TEXT NOT NULL,
                root TEXT NOT NULL,
                UNIQUE (app, root)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id SERIAL PRIMARY KEY,
                source_id INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
                external_id TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                UNIQUE (source_id, external_id)
            )
        """)

def get_or_create_source(app, root):
    """Return the id of this source, adding it first if it's new."""
    with connect() as conn:
        row = conn.execute(
            "SELECT id FROM sources WHERE app = %s AND root = %s",
            (app, root)
        ).fetchone()
        if row:
            return row[0]
        return conn.execute(
            "INSERT INTO sources (app, root) VALUES (%s, %s) RETURNING id",
            (app, root)
        ).fetchone()[0]

def insert_note(source_id, external_id, title, body, content_hash, conn):
    """Save one note, or update it if it's already there."""
    conn.execute(
        """
        INSERT INTO notes (source_id, external_id, title, body, content_hash)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (source_id, external_id) DO UPDATE SET
            title = EXCLUDED.title,
            body = EXCLUDED.body,
            content_hash = EXCLUDED.content_hash
        """,
        (source_id, external_id, title, body, content_hash)
    )

def search_notes(query):
    """Return the path and title of notes containing the query."""
    with connect() as conn:
        return conn.execute(
            "SELECT external_id, title FROM notes WHERE body ILIKE %s",
            (f"%{query}%",)
        ).fetchall()

def list_sources():
    """Return each source's id, app, folder and number of notes."""
    with connect() as conn:
        return conn.execute("""
            SELECT s.id, s.app, s.root, COUNT(n.id)
            FROM sources s
            LEFT JOIN notes n ON n.source_id = s.id
            GROUP BY s.id
            ORDER BY s.id
        """).fetchall()

def delete_source(source_id):
    """Delete a source and all its notes."""
    with connect() as conn:
        conn.execute("DELETE FROM sources WHERE id = %s", (source_id,))

def get_saved_hashes(source_id, conn):
    """Return {external_id: content_hash} for every note in this source."""
    rows = conn.execute("SELECT external_id, content_hash FROM notes WHERE source_id = %s", (source_id,)).fetchall()
    return dict(rows)

def delete_notes(source_id, external_ids, conn):
    """Delete these notes from this source."""
    conn.execute(
        "DELETE FROM notes WHERE source_id = %s AND external_id = ANY(%s)",
        (source_id, external_ids)
    )
