"""Searches the saved notes; shared by the CLI and the future search page."""

from db import keyword_search_rows, meaning_search_rows
from embed import embed_query

SNIPPET_WORDS = 30
RRF_K = 60
MAX_DISTANCE = 0.35


def keyword_search(query):
    """Return (note id, title, snippet) for notes containing every query word, best first."""
    rows = keyword_search_rows(query)
    return [
        (note_id, title, " ".join(snippet.split())) for note_id, title, snippet in rows
    ]


def meaning_search(query):
    """Return (note id, title, snippet) for the notes whose best section is close in meaning, closest first."""
    results = []
    for note_id, title, heading, body in meaning_search_rows(
        embed_query(query), MAX_DISTANCE
    ):
        snippet = " ".join(body.split()[:SNIPPET_WORDS])
        if heading != title:
            snippet = f"{heading}: {snippet}"
        results.append((note_id, title, snippet))
    return results


def hybrid_search(query, limit=None):
    """Return (note id, title, snippet) for notes matching by keyword or close in meaning, ranked by both."""
    keyword = {
        note_id: (title, snippet) for note_id, title, snippet in keyword_search(query)
    }
    meaning = {
        note_id: (title, snippet) for note_id, title, snippet in meaning_search(query)
    }
    scores = {}
    for ranking in (keyword, meaning):
        for rank, note_id in enumerate(ranking, start=1):
            scores[note_id] = scores.get(note_id, 0) + 1 / (RRF_K + rank)
    best = sorted(scores, key=lambda note_id: (-scores[note_id], note_id))[:limit]
    return [(note_id, *(keyword.get(note_id) or meaning[note_id])) for note_id in best]
