"""Loads the markdown notes in a folder into the database."""

import hashlib
from pathlib import Path
from db import connect, get_or_create_source, get_saved_hashes, insert_note, delete_notes

def ingest(folder):
    """Make the database match the .md files in the folder, including subfolders."""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a folder: {root}")

    source_id = get_or_create_source("obsidian", str(root))
    updated = 0
    unchanged = 0
    seen = set()

    with connect() as conn:
        saved = get_saved_hashes(source_id, conn)

        for md_file in root.rglob("*.md"):
            body = md_file.read_text(errors="ignore")
            title = md_file.stem
            external_id = md_file.relative_to(root).as_posix()
            content_hash = hashlib.sha256(body.encode()).hexdigest()[:16]
            seen.add(external_id)

            if saved.get(external_id) == content_hash:
                unchanged += 1
                continue
            insert_note(source_id, external_id, title, body, content_hash, conn)
            updated += 1

        deleted = [external_id for external_id in saved if external_id not in seen]
        if deleted:
            delete_notes(source_id, deleted, conn)

    print(f"Updated {updated}, unchanged {unchanged}, deleted {len(deleted)}")
