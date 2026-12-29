# Search

`noteql search <words>` prints the best matching notes, best first, each with a snippet around the match, then a count. With no match it prints `No notes found`. `--mode meaning` ranks notes by meaning instead of shared words: each note is scored by its closest section, and that section is the snippet.

## Sub-features

- `search-all-words`: every query word must appear in the note, in any order, ignoring case. No quotes needed.
- `search-word-forms`: different forms of a word match (`keys` finds `key`, `indexing` finds `index`), but different words don't (`rejoin` doesn't find `join`).
- `search-phrase`: a quoted phrase matches only those words, next to each other, in that order.
- `search-exclude`: `-word` drops notes containing that word.
- `search-limit`: `--limit N` shows at most N notes. The default is 10.
- `search-none`: no match prints `No notes found`.
- `search-meaning`: `--mode meaning` finds notes that share no words with the query. Each note appears at most once, even when several of its sections are close.

## How to get to it (user POV)

- `noteql search <words>`
- `noteql search --limit N <words>`
- `noteql search -- <words> -excluded`
- `noteql search --mode meaning <words>`

## Driving it with verify-noteql

Preconditions:

- Baseline run, then `$V run -- add obsidian $N` and `$V run -- sync` (4 notes).

- **All words.** `$V run -- search primary key` prints `Indexes`, then the snippet line `  ...Indexes A primary key uniquely identifies each row, so Postgres builds a B-tree index...`, a blank line, and `1 note`.
- **Case and forms.** `$V run -- search PRIMARY keys` prints `Indexes` and `1 note`. `$V run -- search indexing` prints `Indexes` and `Trees` (its `## Hash index` heading) and `2 notes`.
- **Not a substring.** `$V run -- search rejoin` prints `No notes found`. `$V run -- search join` prints `Joins`.
- **Phrase.** `$V run -- search '"primary key"'` prints `Indexes`. `$V run -- search '"key primary"'` prints `No notes found`.
- **Exclude.** `$V run -- search builds` prints `Indexes` and `Joins` with `2 notes`. `$V run -- search -- builds -hash` prints only `Indexes`.
- **Limit.** `$V run -- search --limit 1 builds` prints one note and `1 note`.
- **None.** `$V run -- search volcano` prints `No notes found`, exit 0.
- **Meaning.** `$V run -- search what to buy at the store` prints `No notes found`. `$V run -- search --mode meaning what to buy at the store` prints `Grocery list` first, with the snippet `  ...- oat milk - apples...`, and `4 notes`. `Trees` appears once although it has 3 sections.
- **Meaning snippet.** `$V run -- search --mode meaning sorted structure for range queries` prints `Trees` first, with a snippet starting `  ...B-trees: Balanced, sorted`. The section heading comes first when it isn't the note title.
- **Meaning limit.** `$V run -- search --mode meaning --limit 2 sorted structure for range queries` prints `Trees`, `Joins` and `2 notes`.

## Gotchas

- Without `--`, a `-word` argument is read as a flag. Worse, `-hash` starts with `-h`, so it prints the help text and exits 0. Always put `--` before a query that contains `-word`.
- Very common words like `a` and `the` are ignored, so `search a` finds nothing.
- Matched words are bold only in a real terminal. Saved `run` output is plain text.
- Search only sees what the last sync loaded.
- Meaning mode always returns the closest notes, up to `--limit`, so `--mode meaning volcano` still lists every note. It never prints `No notes found` unless the database is empty.
- Meaning mode loads the embedding model on each search, about 0.5s.
