"""Reads the noteql command and runs the matching function."""

import argparse
from db import search_notes

def sync(folder):
    """Load every note in the folder into the database."""
    raise SystemExit("sync isn't built yet")

def search(query):
    """Print the notes that contain the query."""
    results = search_notes(query)
    for path, title in results:
        print(title)

def main():
    """Read what was typed after noteql."""
    parser = argparse.ArgumentParser(prog="noteql", description="Search your notes.")
    commands = parser.add_subparsers(dest="command", required=True)

    sync_parser = commands.add_parser("sync", help="load notes from a folder")
    sync_parser.add_argument("folder")

    search_parser = commands.add_parser("search", help="search your notes")
    search_parser.add_argument("query")

    args = parser.parse_args()
    if args.command == "sync":
        sync(args.folder)
    else:
        search(args.query)
