# noteql verification map

This directory is the maintained source for verifying noteql's user-facing behavior. Read this index, then use the matching feature file as the recipe.

## Baseline preconditions

- A run started with `$V launch`, with its `export NOTEQL_VERIFY_RUN=...` applied, and `$V doctor` printing `ok`.
- `N=$NOTEQL_VERIFY_RUN/notes` holds the seed notes: `Indexes.md` (contains `primary key`), `Joins.md` (contains `hash join`), `Trees.md` (frontmatter, an intro line, `## B-trees` with a code block containing `# this is a comment`, `## Hash index`), `courses/Grocery list.md`.
- The database starts empty: no sources, no notes.

## Driving conventions

- `V=.claude/skills/verify-noteql/verify-noteql`, run from the repo root.
- Run every noteql command as `$V run -- <args>`. Never run bare `noteql`, because it reads the user's real database from `.env`.
- Change notes only by editing files in `$N`. Check stored rows with `$V sql`.
- Commands are literal. Keep quotes, so `search 'primary key'` is one argument.
- Recipes that build on registration start by running [Register and list sources](./sources.md) first.

## Proof and skip reporting

- CLI proof is the saved `run` record: command, stdout, stderr, exit code.
- Proof for a change to data adds a `sql` record of the stored rows.
- Name the feature ID with each record you cite.
- If a journey can't run, report the command you tried and the precondition that wasn't met. Don't report it as verified through a different command.

## Feature entry contract

Each feature file starts with an H1 and one paragraph on the user-visible behavior, then exactly these H2s in order: `Sub-features`, `How to get to it (user POV)`, `Driving it with verify-noteql` (starting with `Preconditions:`), `Gotchas`.

## Features

- [Register and list sources](./sources.md): `add` and `sources`, including repeats and bad folders.
- [Sync](./sync.md): first load, unchanged, edit, delete, add, by app, missing folder.
- [Search](./search.md): hybrid ranking, word and meaning matches, limit.
- [Remove a source](./remove.md): confirm, cancel, unknown id.
