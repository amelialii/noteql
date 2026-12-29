# Register and list sources

A user registers a folder of notes once with `noteql add obsidian <folder>`, and lists registered folders and their note counts with `noteql sources`.

## Sub-features

- `sources-empty`: with nothing registered, `sources` prints a hint to run `add`.
- `add-new`: registering a folder prints its new source id.
- `add-repeat`: registering the same folder again, even written differently, finds the existing source.
- `add-bad-folder`: a path that isn't a folder is refused, and nothing is saved.
- `add-bad-app`: an app other than `obsidian` is refused by argument parsing.
- `sources-list`: `sources` lists each source with its app, folder and note count.

## How to get to it (user POV)

- `noteql add obsidian <folder>`
- `noteql sources`

## Driving it with verify-noteql

Preconditions:

- Baseline run, database empty.

- **Empty list.** `$V run -- sources` prints `No sources yet. Run noteql add obsidian <folder> first.`, exit 0.
- **Add.** `$V run -- add obsidian $N` prints `Added source 1 (obsidian). Run noteql sync to load its notes.`, exit 0.
- **Add again.** `$V run -- add obsidian $N/` (trailing slash) prints `Already added as source 1`.
- **Bad folder.** `$V run -- add obsidian $N/missing` prints `Not a folder: ...` on stderr, exit 1. `$V sql 'SELECT count(*) FROM sources'` shows `(1,)`.
- **Bad app.** `$V run -- add notion $N` exits 2 with `invalid choice: 'notion'` on stderr.
- **List.** `$V run -- sources` prints `1. obsidian  /private/tmp/noteql-verify/<id>/notes  (0 notes)`. The count becomes 4 after [sync](./sync.md).

## Gotchas

- Folders are saved fully resolved, so `/tmp/...` shows as `/private/tmp/...` on macOS. Compare resolved paths.
- `add` does not load notes. A count of 0 right after `add` is correct.
