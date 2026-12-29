# Sync

`noteql sync` makes the database match the `.md` files in every registered folder. It rewrites only changed notes, adds new ones, removes deleted ones, and prints one line per source. Each changed note is also split into sections at its headings, and each section gets an embedding for search by meaning.

## Sub-features

- `sync-none`: with nothing registered, sync prints a hint and changes nothing.
- `sync-first`: the first sync loads every note.
- `sync-unchanged`: a repeat sync with no file changes rewrites nothing.
- `sync-changes`: editing, deleting and adding files are counted and reflected in the database.
- `sync-app`: `sync obsidian` syncs only Obsidian sources. Any other app is refused.
- `sync-sections`: changed notes are split into sections at markdown headings, skipping frontmatter and `#` lines inside ``` or ~~~ code blocks. A section longer than 400 tokens is cut into several rows with the same heading. Each row stores a 384-number embedding.
- `sync-no-reembed`: unchanged notes keep their sections, and nothing is embedded again.
- `sync-missing-folder`: a source whose folder is gone is skipped, and its notes are kept.

## How to get to it (user POV)

- `noteql sync`
- `noteql sync obsidian`

## Driving it with verify-noteql

Preconditions:

- Baseline run. `sync-none` runs before anything is registered. The rest run after `$V run -- add obsidian $N` (source 1).

- **No sources.** `$V run -- sync` prints `No sources to sync. Run noteql add obsidian <folder> first.`
- **First sync.** `$V run -- sync` prints `Source 1: updated 4, unchanged 0, deleted 0 (6 sections embedded)`. `$V sql 'SELECT external_id, title FROM notes ORDER BY external_id'` shows `Indexes.md`, `Joins.md`, `Trees.md`, `courses/Grocery list.md`.
- **Sections.** `$V sql "SELECT n.external_id, s.position, s.heading, vector_dims(s.embedding) FROM sections s JOIN notes n ON n.id = s.note_id ORDER BY 1, 2"` shows one section each for `Indexes`, `Joins` and `Grocery list`, and three for `Trees.md`: `Trees` (the intro line), `B-trees` (its body still contains `# this is a comment`), `Hash index`. Every row has 384 dimensions. `$V sql "SELECT count(*) FROM sections WHERE body LIKE '%order:%'"` shows `(0,)`.
- **Unchanged.** Note the ids with `$V sql "SELECT string_agg(id::text, ',' ORDER BY id) FROM sections"`. `$V run -- sync` prints `Source 1: updated 0, unchanged 4, deleted 0 (0 sections embedded)`, and the ids are the same.
- **By app.** `$V run -- sync obsidian` prints the same line. `$V run -- sync notion` exits 2 with `invalid choice`.
- **Changes.** Run `echo "edited body" >> "$N/Joins.md"; rm "$N/courses/Grocery list.md"; echo "# New" > "$N/New.md"`, then `$V run -- sync`. It prints `Source 1: updated 2, unchanged 2, deleted 1 (1 sections embedded)`. `New.md` has a heading and no text, so it gets 0 sections. `$V sql` shows `Indexes.md`, `Joins.md`, `New.md`, `Trees.md`, with `edited body` in the body of `Joins.md`, and only `Joins.md` got new section ids.
- **Missing folder.** Make a second folder, `mkdir -p $NOTEQL_VERIFY_RUN/vault2 && echo hi > $NOTEQL_VERIFY_RUN/vault2/a.md`. Then run `$V run -- add obsidian $NOTEQL_VERIFY_RUN/vault2`, `$V run -- sync`, and `rm -r $NOTEQL_VERIFY_RUN/vault2`. Now `$V run -- sync` prints `Skipped source 2: folder not found (...)`, and source 1's line still prints. `$V sql 'SELECT source_id, count(*) FROM notes GROUP BY source_id ORDER BY 1'` shows source 1 with 4 notes and source 2 with 1 note.

## Gotchas

- Renaming a file counts as a delete plus a new note, so it doesn't show up as an update.
- An edit only counts if the file's text actually changes. Saving a file without changing it, or only touching its modified time, gives `unchanged`.
- The first sync on a machine downloads the embedding model (about 65MB, a few seconds). Later runs use the cached copy.
- A note that is only headings, or only frontmatter, has no section text, so it gets 0 sections. It's still found by keyword search.
- `vault2` is outside `notes/`, so cleanup leaves it behind if you don't delete it.
