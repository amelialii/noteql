"""Reads the noteql command and runs the matching function."""

import argparse
from ingest import ingest
from db import init_db, search_notes, list_sources, delete_source

def sync(folder):
    """Load every note in the folder into the database."""
    ingest(folder)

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
        print("No sources yet. Run noteql sync <folder> first.")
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

    sync_parser = commands.add_parser("sync", help="load notes from a folder")
    sync_parser.add_argument("folder")

    search_parser = commands.add_parser("search", help="search your notes")
    search_parser.add_argument("query")

    commands.add_parser("sources", help="list synced folders")

    remove_parser = commands.add_parser("remove", help="delete a source's notes from the database")
    remove_parser.add_argument("source_id", type=int)

    args = parser.parse_args()
    init_db()
    if args.command == "sync":
        sync(args.folder)
    elif args.command == "search":
        search(args.query)
    elif args.command == "sources":
        sources()
    else:
        remove(args.source_id)
