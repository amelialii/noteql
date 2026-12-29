"""Saves notes to Postgres and searches them."""

import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from embed import DIMENSIONS

load_dotenv()

MATCH_START = "\x02"
MATCH_END = "\x03"


def connect(register_vectors=True):
    """Open a connection to the database, ready for embeddings unless register_vectors is False."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit(
            "DATABASE_URL is not set. Add it to a .env file in this folder."
        )
    conn = psycopg.connect(url)
    if register_vectors:
        register_vector(conn)
    return conn


def init_db():
    """Create the vector extension and the tables if they don't exist."""
    with connect(register_vectors=False) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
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
                search_vector tsvector GENERATED ALWAYS AS (
                    setweight(to_tsvector('english', title), 'A') ||
                    setweight(to_tsvector('english', body), 'B')
                ) STORED,
                UNIQUE (source_id, external_id)
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS notes_search_idx ON notes USING GIN (search_vector)"
        )
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS sections (
                id SERIAL PRIMARY KEY,
                note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
                position INTEGER NOT NULL,
                heading TEXT NOT NULL,
                body TEXT NOT NULL,
                embedding vector({DIMENSIONS}) NOT NULL
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS sections_note_id_idx ON sections (note_id)"
        )


def get_or_create_source(app, root):
    """Return the id of this source, adding it first if it's new."""
    with connect() as conn:
        row = conn.execute(
            "SELECT id FROM sources WHERE app = %s AND root = %s", (app, root)
        ).fetchone()
        if row:
            return row[0]
        return conn.execute(
            "INSERT INTO sources (app, root) VALUES (%s, %s) RETURNING id", (app, root)
        ).fetchone()[0]


def insert_note(source_id, external_id, title, body, content_hash, conn):
    """Save one note, or update it if it's already there, and return its id."""
    return conn.execute(
        """
        INSERT INTO notes (source_id, external_id, title, body, content_hash)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (source_id, external_id) DO UPDATE SET
            title = EXCLUDED.title,
            body = EXCLUDED.body,
            content_hash = EXCLUDED.content_hash
        RETURNING id
        """,
        (source_id, external_id, title, body, content_hash),
    ).fetchone()[0]


def replace_sections(note_id, sections, embeddings, conn):
    """Replace a note's sections with these (heading, text) pairs and their embeddings."""
    conn.execute("DELETE FROM sections WHERE note_id = %s", (note_id,))
    with conn.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO sections (note_id, position, heading, body, embedding)
            VALUES (%s, %s, %s, %s, %s)
            """,
            [
                (note_id, position, heading, text, embedding)
                for position, ((heading, text), embedding) in enumerate(
                    zip(sections, embeddings, strict=True)
                )
            ],
        )


def keyword_search_rows(query, limit):
    """Return (note id, title, snippet) for notes matching every query word, best first."""
    with connect() as conn:
        return conn.execute(
            """
            SELECT n.id, n.title,
                   ts_headline('english', n.body, q, %s)
            FROM notes n, websearch_to_tsquery('english', %s) q
            WHERE n.search_vector @@ q
            ORDER BY ts_rank(n.search_vector, q) DESC, n.id
            LIMIT %s
            """,
            (
                f"MaxFragments=1, MaxWords=30, MinWords=15, StartSel={MATCH_START}, StopSel={MATCH_END}",
                query,
                limit,
            ),
        ).fetchall()


def meaning_search_rows(query_embedding, limit):
    """Return (note id, title, heading, text) for each note's closest section, closest notes first."""
    with connect() as conn:
        return conn.execute(
            """
            SELECT note_id, title, heading, body
            FROM (
                SELECT DISTINCT ON (s.note_id)
                       s.note_id, n.title, s.heading, s.body,
                       s.embedding <=> %s AS distance
                FROM sections s
                JOIN notes n ON n.id = s.note_id
                ORDER BY s.note_id, distance, s.position
            ) best
            ORDER BY distance, note_id
            LIMIT %s
            """,
            (query_embedding, limit),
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
    rows = conn.execute(
        "SELECT external_id, content_hash FROM notes WHERE source_id = %s", (source_id,)
    ).fetchall()
    return dict(rows)


def delete_notes(source_id, external_ids, conn):
    """Delete these notes from this source."""
    conn.execute(
        "DELETE FROM notes WHERE source_id = %s AND external_id = ANY(%s)",
        (source_id, external_ids),
    )
