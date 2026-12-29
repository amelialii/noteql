"""Loads the markdown notes in a folder into the database."""

import hashlib
from pathlib import Path

from db import connect, delete_notes, get_saved_hashes, insert_note


def ingest(source_id, root):
    """Make one source's notes in the database match the .md files in its folder."""
    root = Path(root)
    if not root.is_dir():
        print(f"Skipped source {source_id}: folder not found ({root})")
        return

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

    print(
        f"Source {source_id}: updated {updated}, unchanged {unchanged}, deleted {len(deleted)}"
    )
