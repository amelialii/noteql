"""Searches the saved notes; shared by the CLI and the future search page."""

from db import keyword_search_rows


def keyword_search(query, limit=10):
    """Return (note id, title, snippet) for notes containing every query word, best first."""
    rows = keyword_search_rows(query, limit)
    return [
        (note_id, title, " ".join(snippet.split())) for note_id, title, snippet in rows
    ]
