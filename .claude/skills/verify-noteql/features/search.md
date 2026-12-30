# Search

`noteql search <words>` shows every note that contains every query word, plus every note whose closest section is within cosine distance 0.35 of the query (`MAX_DISTANCE` in `search.py`; 0 is the same meaning, larger is further apart). It prints them best first, each with a snippet, then a count. The order comes from RRF: keyword search and meaning search each rank their notes, and a note's score is `1/(60 + rank)`, summed over each list it appears in. Without `--limit`, the score only orders the notes. With `--limit N`, it also picks which N are shown. The snippet is the keyword match when there is one, and otherwise the note's closest section.

## Sub-features

- `search-words-first`: a note that contains every query word, in any order and ignoring case, always appears (unless `--limit` cuts it). It scores in both lists when it is also close in meaning, so it usually ranks above notes that only meaning search found. No quotes needed.
- `search-word-forms`: different forms of a word count as a match. For example, `keys` finds `key`, and `indexing` finds `index`.
- `search-meaning`: a query that shares no words with any note still finds the notes close in meaning. Its snippet is the note's closest section, with the section heading in front when it isn't the note title.
- `search-cutoff`: a note that doesn't contain every query word, and is further than 0.35 in meaning, doesn't appear.
- `search-none`: when nothing matches either way, search prints `No notes found`.
- `search-limit`: by default every matching note is shown. `--limit N` shows only the first N.
- `search-once`: each note appears at most once, even when several of its sections are close.

## How to get to it (user POV)

- `noteql search <words>`
- `noteql search --limit N <words>`

## Driving it with verify-noteql

Preconditions:

- Baseline run, then `$V run -- add obsidian $N` and `$V run -- sync`, which loads 4 notes.

- **Words first, and the cutoff.** `$V run -- search primary key` prints only `Indexes`, with the snippet line `  ...Indexes A primary key uniquely identifies each row, so Postgres builds a B-tree index...`, a blank line, and `1 note`. `Trees` is left out: it has no `primary`, and its closest section is at 0.374.
- **Case and forms.** `$V run -- search PRIMARY keys` prints `Indexes` first, then `Trees` (`keys` is close in meaning), and `2 notes`. `$V run -- search indexing` prints `Indexes`, then `Trees`, both with keyword snippets, then `Joins` (meaning only, 0.348), and `3 notes`. `Trees` matches through its `## Hash index` heading.
- **Meaning.** `$V run -- search dairy and fruit` prints only `Grocery list`, with the snippet `  ...- oat milk - apples...`, and `1 note`. No note contains these words.
- **Meaning snippet.** `$V run -- search sorted structure for range queries` prints `Trees` first, with a snippet starting `  ...B-trees: Balanced, sorted`, then `Joins`, `Indexes`, and `3 notes`. `Grocery list`, at 0.504, is left out.
- **None.** `$V run -- search volcano` prints `No notes found` and exits 0.
- **Limit.** `$V run -- search builds` prints `Indexes`, `Joins`, and `2 notes`. Both match by keyword, and neither is within 0.35 in meaning. `$V run -- search --limit 1 builds` prints only `Indexes` and `1 note`.
- **Once.** In every check above, `Trees` appears at most once, although it has 3 sections.
- **No mode flag.** `$V run -- search --mode meaning x` exits 2 with `unrecognized arguments: --mode`.

To see the distances behind a check, embed the query and compute `MIN(embedding <=> query)` per note in a throwaway Python probe against the run's `database_url`. `$V sql` can't embed a query.

## Gotchas

- 0.35 is a starting value, picked from 7 queries on a real vault: real matches were at 0.18–0.33, and nonsense at 0.44 or more. The v3 evaluation tunes it. Tiny seed notes sit further away than real notes, which is why `what to buy at the store` (Grocery list at 0.373) finds nothing here.
- Postgres lets the keyword half read `"exact phrase"` and `-word`, which excludes notes containing that word. Neither one filters notes that meaning search found.
- A `-word` argument needs `--` before it, or argparse reads it as a flag. For example, `-hash` prints the help text, because it starts with `-h`.
- The keyword half ignores very common words like `a` and `the`.
- Matched words are bold only in a real terminal, and only in keyword snippets. Saved `run` output is plain text.
- Search only sees what the last sync loaded.
- Each search loads the embedding model, which takes about 0.6s.
