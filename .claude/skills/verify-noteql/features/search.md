# Search

`noteql search <query>` prints the title of every note whose body contains the query text, or `No notes found`.

## Sub-features

- `search-match`: a query found in a note body prints that note's title.
- `search-phrase`: a quoted multi-word query is one argument and matches that exact text.
- `search-case`: matching ignores case.
- `search-none`: a query found nowhere prints `No notes found`.

## How to get to it (user POV)

- `noteql search <query>`

## Driving it with verify-noteql

Preconditions:

- Baseline run, then `$V run -- add obsidian $N` and `$V run -- sync` (3 notes).

- **Match.** `$V run -- search 'primary key'` prints `Indexes` only, exit 0.
- **Case.** `$V run -- search 'HASH JOIN'` prints `Joins` only.
- **No match.** `$V run -- search volcano` prints `No notes found`, exit 0.

## Gotchas

- Today search matches any substring, so `join` would also match `rejoin`. That's current behavior, not a bug in the run.
- Search only sees what the last sync loaded. A file edited after syncing doesn't show up until you sync again.
- README.md's "Planned: better search" section (full-text search with snippets, ranking and a count) is not built yet. When it lands, rewrite this file to match README.md.
