"""Loads the markdown notes in a folder into the database."""

from pathlib import Path
from db import get_or_create_source, insert_note

def ingest(folder):
    """Load every .md file in the folder, including subfolders."""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a folder: {root}")

    source_id = get_or_create_source("obsidian", str(root))
    count = 0

    for md_file in root.rglob("*.md"):
        body = md_file.read_text(errors="ignore")
        title = md_file.stem
        external_id = md_file.relative_to(root).as_posix()
        insert_note(source_id, external_id, title, body)
        count += 1

    print(f"Ingested {count} notes")
