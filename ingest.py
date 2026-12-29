"""Loads the markdown notes in a folder into the database."""

import hashlib
import re
from pathlib import Path

from db import connect, delete_notes, get_saved_hashes, insert_note, replace_sections
from embed import count_tokens, embed_passages

HEADING = re.compile(r"#{1,6} (.*)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
LINE_BREAK = re.compile(r"\r\n?|\n")
MAX_TOKENS = 400


def skip_frontmatter(lines):
    """Drop a leading --- ... --- block, if the note has one."""
    if not lines or lines[0].strip() != "---":
        return lines
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return lines[index + 1 :]
    return lines


def next_fence(fence, line):
    """Return the code fence that is open after this line, or None outside code."""
    match = FENCE.match(line)
    if not match:
        return fence
    marker, rest = match.groups()
    if fence is None:
        is_inline_code = marker[0] == "`" and "`" in rest
        return None if is_inline_code else marker
    if marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
        return None
    return fence


def chunk_text(text, separator="\n"):
    """Cut text into chunks of at most MAX_TOKENS tokens, breaking between lines, then words, then characters."""
    chunks = []
    current = ""
    for piece in text.split(separator):
        candidate = f"{current}{separator}{piece}" if current else piece
        if count_tokens(candidate) <= MAX_TOKENS:
            current = candidate
            continue
        if current:
            chunks.append(current)
        if count_tokens(piece) <= MAX_TOKENS:
            current = piece
            continue
        if separator == "\n":
            *full_chunks, current = chunk_text(piece, " ")
        else:
            *full_chunks, current = [
                piece[start : start + MAX_TOKENS]
                for start in range(0, len(piece), MAX_TOKENS)
            ]
        chunks.extend(full_chunks)
    chunks.append(current)
    return [chunk.strip() for chunk in chunks if chunk.strip()]


def split_sections(title, body):
    """Split a note into (heading, text) sections at its markdown headings."""
    sections = []
    heading = title
    section_lines = []
    fence = None

    for line in skip_frontmatter(LINE_BREAK.split(body)):
        in_code = fence is not None
        fence = next_fence(fence, line)
        match = None if in_code or fence else HEADING.match(line)
        if match:
            sections.append((heading, "\n".join(section_lines).strip()))
            heading = match.group(1).strip() or title
            section_lines = []
        else:
            section_lines.append(line)
    sections.append((heading, "\n".join(section_lines).strip()))

    return [(heading, text) for heading, text in sections if text]


def ingest(source_id, root):
    """Make one source's notes in the database match the .md files in its folder."""
    root = Path(root)
    if not root.is_dir():
        print(f"Skipped source {source_id}: folder not found ({root})")
        return

    updated = 0
    unchanged = 0
    embedded = 0
    seen = set()

    with connect() as conn:
        saved = get_saved_hashes(source_id, conn)

        for md_file in root.rglob("*.md"):
            body = md_file.read_text(encoding="utf-8-sig", errors="ignore")
            title = md_file.stem
            external_id = md_file.relative_to(root).as_posix()
            content_hash = hashlib.sha256(body.encode()).hexdigest()[:16]
            seen.add(external_id)

            if saved.get(external_id) == content_hash:
                unchanged += 1
                continue
            note_id = insert_note(
                source_id, external_id, title, body, content_hash, conn
            )
            sections = [
                (heading, chunk)
                for heading, text in split_sections(title, body)
                for chunk in chunk_text(text)
            ]
            embeddings = embed_passages(
                [f"{title} > {heading}\n{text}" for heading, text in sections]
            )
            replace_sections(note_id, sections, embeddings, conn)
            updated += 1
            embedded += len(sections)

        deleted = [external_id for external_id in saved if external_id not in seen]
        if deleted:
            delete_notes(source_id, deleted, conn)

    print(
        f"Source {source_id}: updated {updated}, unchanged {unchanged}, deleted {len(deleted)} ({embedded} sections embedded)"
    )
