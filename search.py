"""Searches the saved notes; shared by the CLI and the future search page."""

from db import keyword_search_rows, meaning_search_rows
from embed import embed_query

SNIPPET_WORDS = 30


def keyword_search(query, limit=10):
    """Return (note id, title, snippet) for notes containing every query word, best first."""
    rows = keyword_search_rows(query, limit)
    return [
        (note_id, title, " ".join(snippet.split())) for note_id, title, snippet in rows
    ]


def meaning_search(query, limit=10):
    """Return (note id, title, snippet) for the notes whose best section is closest in meaning, best first."""
    results = []
    for note_id, title, heading, body in meaning_search_rows(embed_query(query), limit):
        snippet = " ".join(body.split()[:SNIPPET_WORDS])
        if heading != title:
            snippet = f"{heading}: {snippet}"
        results.append((note_id, title, snippet))
    return results
