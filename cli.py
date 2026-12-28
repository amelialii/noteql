"""Reads the noteql command and runs the matching function."""

import argparse
from pathlib import Path
from ingest import ingest
from db import init_db, get_or_create_source, search_notes, list_sources, delete_source

APPS = ["obsidian"]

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

def search(query):
    """Print the notes that contain the query."""
    results = search_notes(query)
    if not results:
        print("No notes found")
        return
    else:
        for path, title in results:
            print(title)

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
        raise SystemExit(f"No source with id {source_id}. Run noteql sources to see them.")
    _, app, root, count = match[0]

    answer = input(f"Remove {count} notes from {root}? Your files aren't touched. [y/N] ")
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

    sync_parser = commands.add_parser("sync", help="update the database from your sources")
    sync_parser.add_argument("app", nargs="?", choices=APPS)

    search_parser = commands.add_parser("search", help="search your notes")
    search_parser.add_argument("query")

    commands.add_parser("sources", help="list synced folders")

    remove_parser = commands.add_parser("remove", help="delete a source's notes from the database")
    remove_parser.add_argument("source_id", type=int)

    args = parser.parse_args()
    init_db()
    if args.command == "add":
        add(args.app, args.folder)
    elif args.command == "sync":
        sync(args.app)
    elif args.command == "search":
        search(args.query)
    elif args.command == "sources":
        sources()
    else:
        remove(args.source_id)
