# Remove a source

`noteql remove <id>` asks for confirmation, then deletes the source and all its notes from the database. The note files on disk are never touched.

## Sub-features

- `remove-cancel`: any answer but `y` cancels, and nothing is deleted.
- `remove-confirm`: `y` deletes the source and its notes, and the files stay.
- `remove-unknown`: an id with no source is refused.

## How to get to it (user POV)

- `noteql remove <id>`, with ids from `noteql sources`.

## Driving it with verify-noteql

Preconditions:

- Baseline run, then `$V run -- add obsidian $N` and `$V run -- sync` (source 1, 4 notes).

- **Cancel.** `$V run --stdin n -- remove 1` prints `Remove 4 notes from ...? Your files aren't touched. [y/N] Cancelled`. `$V sql 'SELECT count(*) FROM notes'` shows `(4,)`.
- **Confirm.** `$V run --stdin y -- remove 1` ends with `Removed 4 notes`. `$V sql 'SELECT count(*) FROM notes'` shows `(0,)`, `$V sql 'SELECT count(*) FROM sections'` shows `(0,)`, `$V sql 'SELECT count(*) FROM sources'` shows `(0,)`, and `ls $N` still lists the four notes.
- **Unknown id.** `$V run -- remove 9` prints `No source with id 9. Run noteql sources to see them.` on stderr, exit 1.

## Gotchas

- Without `--stdin`, the prompt reads end of input and crashes with `EOFError`. Always pass `--stdin`.
