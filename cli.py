"""Reads the noteql command and runs the matching function."""

import argparse
import sys
from pathlib import Path

from db import (
    MATCH_END,
    MATCH_START,
    delete_source,
    get_or_create_source,
    init_db,
    list_sources,
)
from ingest import ingest
from search import keyword_search, meaning_search

APPS = ["obsidian"]
SEARCHES = {"keyword": keyword_search, "meaning": meaning_search}


def add(app, folder):
    """Register a folder as a source so sync can load it."""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a folder: {root}")

    existing = [row for row in list_sources() if row[1] == app and row[2] == str(root)]
    source_id = get_or_create_source(app, str(root))
    if existing:
        print(f"Already added as source {source_id}")
    else:
        print(f"Added source {source_id} ({app}). Run noteql sync to load its notes.")


def sync(app):
    """Sync every registered source, or only the ones from this app."""
    rows = [row for row in list_sources() if app is None or row[1] == app]
    if not rows:
        print("No sources to sync. Run noteql add obsidian <folder> first.")
        return
    for source_id, _, root, _ in rows:
        ingest(source_id, root)


def highlight(snippet):
    """Show matched words in bold in a terminal, and plain when the output is saved or piped."""
    bold, plain = ("\033[1m", "\033[0m") if sys.stdout.isatty() else ("", "")
    return snippet.replace(MATCH_START, bold).replace(MATCH_END, plain)


def search(query, limit, mode):
    """Print the best matching notes, each with a snippet."""
    results = SEARCHES[mode](query, limit)
    if not results:
        print("No notes found")
        return
    for _, title, snippet in results:
        print(title)
        print(f"  ...{highlight(snippet)}...")
    print()
    print(f"{len(results)} note" if len(results) == 1 else f"{len(results)} notes")


def sources():
    """Print every synced source and how many notes it has."""
    rows = list_sources()
    if not rows:
        print("No sources yet. Run noteql add obsidian <folder> first.")
    for source_id, app, root, count in rows:
        print(f"{source_id}. {app}  {root}  ({count} notes)")


def remove(source_id):
    """Delete a source's notes from the database."""
    match = [row for row in list_sources() if row[0] == source_id]
    if not match:
        raise SystemExit(
            f"No source with id {source_id}. Run noteql sources to see them."
        )
    _, app, root, count = match[0]

    answer = input(
        f"Remove {count} notes from {root}? Your files aren't touched. [y/N] "
    )
    if answer.strip().lower() != "y":
        print("Cancelled")
        return
    delete_source(source_id)
    print(f"Removed {count} notes")


def main():
    """Read what's typed after noteql."""
    parser = argparse.ArgumentParser(prog="noteql", description="Search your notes.")
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="register a folder of notes")
    add_parser.add_argument("app", choices=APPS)
    add_parser.add_argument("folder")

    sync_parser = commands.add_parser(
        "sync", help="update the database from your sources"
    )
    sync_parser.add_argument("app", nargs="?", choices=APPS)

    search_parser = commands.add_parser("search", help="search your notes")
    search_parser.add_argument("query", nargs="+")
    search_parser.add_argument("--limit", type=int, default=10)
    search_parser.add_argument("--mode", choices=SEARCHES, default="keyword")

    commands.add_parser("sources", help="list synced folders")

    remove_parser = commands.add_parser(
        "remove", help="delete a source's notes from the database"
    )
    remove_parser.add_argument("source_id", type=int)

    args = parser.parse_args()
    init_db()
    if args.command == "add":
        add(args.app, args.folder)
    elif args.command == "sync":
        sync(args.app)
    elif args.command == "search":
        search(" ".join(args.query), args.limit, args.mode)
    elif args.command == "sources":
        sources()
    else:
        remove(args.source_id)
