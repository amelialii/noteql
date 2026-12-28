# Sync

`noteql sync` makes the database match the `.md` files in every registered folder. It rewrites only changed notes, adds new ones, removes deleted ones, and prints one line per source.

## Sub-features

- `sync-none`: with nothing registered, sync prints a hint and changes nothing.
- `sync-first`: the first sync loads every note.
- `sync-unchanged`: a repeat sync with no file changes rewrites nothing.
- `sync-changes`: editing, deleting and adding files are counted and reflected in the database.
- `sync-app`: `sync obsidian` syncs only Obsidian sources. Any other app is refused.
- `sync-missing-folder`: a source whose folder is gone is skipped, and its notes are kept.

## How to get to it (user POV)

- `noteql sync`
- `noteql sync obsidian`

## Driving it with verify-noteql

Preconditions:

- Baseline run. `sync-none` runs before anything is registered. The rest run after `$V run -- add obsidian $N` (source 1).

- **No sources.** `$V run -- sync` prints `No sources to sync. Run noteql add obsidian <folder> first.`
- **First sync.** `$V run -- sync` prints `Source 1: updated 3, unchanged 0, deleted 0`. `$V sql 'SELECT external_id, title FROM notes ORDER BY external_id'` shows `Indexes.md`, `Joins.md`, `courses/Grocery list.md` with titles `Indexes`, `Joins`, `Grocery list`.
- **Unchanged.** `$V run -- sync` prints `Source 1: updated 0, unchanged 3, deleted 0`.
- **By app.** `$V run -- sync obsidian` prints the same line. `$V run -- sync notion` exits 2 with `invalid choice`.
- **Changes.** Run `echo "edited body" >> "$N/Joins.md"; rm "$N/courses/Grocery list.md"; echo "# New" > "$N/New.md"`, then `$V run -- sync`. It prints `Source 1: updated 2, unchanged 1, deleted 1`. `$V sql` shows `Indexes.md`, `Joins.md`, `New.md`, with `edited body` in the body of `Joins.md`.
- **Missing folder.** Make a second folder, `mkdir -p $NOTEQL_VERIFY_RUN/vault2 && echo hi > $NOTEQL_VERIFY_RUN/vault2/a.md`. Then run `$V run -- add obsidian $NOTEQL_VERIFY_RUN/vault2`, `$V run -- sync`, and `rm -r $NOTEQL_VERIFY_RUN/vault2`. Now `$V run -- sync` prints `Skipped source 2: folder not found (...)`, and source 1's line still prints. `$V sql 'SELECT source_id, count(*) FROM notes GROUP BY source_id ORDER BY 1'` still shows source 2 with 1 note.

## Gotchas

- Renaming a file counts as a delete plus a new note, so it doesn't show up as an update.
- An edit only counts if the file's text actually changes. Saving a file without changing it, or only touching its modified time, gives `unchanged`.
- `vault2` is outside `notes/`, so cleanup leaves it behind if you don't delete it.
