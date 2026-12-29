---
name: verify-noteql
description: Drive the noteql CLI (add, sync, search, sources, remove) the way a user does, against a throwaway local Postgres and sample notes, and save the output as proof. Use after changing noteql's commands, sync, or search, or whenever you need to show a noteql change actually works.
---

# Verify noteql

noteql is a Python CLI. A user registers a folder of Obsidian `.md` notes, syncs it into Postgres, then searches it. This skill runs the real `noteql` command from this checkout's `.venv` against a fresh Postgres that lives only for the run, so it never touches the user's real database.

Everything goes through one helper, `.claude/skills/verify-noteql/verify-noteql` (call it `$V` below). It is a `uv` script and installs its own dependencies on first use. Run it from the repo root.

```bash
V=.claude/skills/verify-noteql/verify-noteql
```

## Never drive the real database

The repo's `.env` holds the user's Neon `DATABASE_URL` with their real notes. Never run bare `noteql` while verifying, and never print or copy `.env`. `$V run` sets `DATABASE_URL` to the run's local socket. `db.py` calls `load_dotenv()`, which does not override a variable already set, so `.env` is ignored. `$V doctor` fails if the run's URL is not a local socket.

## Launch

```bash
$V launch
```

Prints `export NOTEQL_VERIFY_RUN=/tmp/noteql-verify/<id>`, the notes folder, then `ready`. `ready` means a query succeeded, not just that a process started. Run the printed `export` in each shell that drives this run. Each launch is a new run folder, so runs can go side by side:

- `pgdata/`: the run's Postgres, reached by a Unix socket only, with no TCP port.
- `notes/`: a copy of `seed/` that the run may edit freely: `Indexes.md`, `Joins.md`, `Trees.md` (frontmatter, headings and a code block, for section splitting), `courses/Grocery list.md`.
- `evidence/`: one numbered `.txt` per command.

noteql creates its tables on the first command, so the database starts empty.

Prerequisite: `.venv/bin/noteql` exists. If doctor says it is missing, run `.venv/bin/pip install -e .` from the repo root.

## Doctor

```bash
$V doctor
```

Read-only. It prints `postgres <version> up`, `noteql code: <repo>/cli.py`, the run folder, and `ok`. It exits 1 with `PROBLEM:` lines if:
- the URL is not a local socket,
- Postgres does not answer,
- `.venv/bin/noteql` is missing,
- or the `.venv` runs code from a checkout other than this one.

Run doctor first, and again whenever output looks wrong.

## Drive

```bash
$V run -- <noteql args>                      # e.g. $V run -- search 'primary key'
$V run --stdin y -- remove 1                 # answers the [y/N] prompt
$V sql 'SELECT external_id, title FROM notes ORDER BY external_id'
```

- `run` executes `.venv/bin/noteql <args>` with the run's `DATABASE_URL`, with the run folder as its working directory. It prints and saves the command, stdout, stderr and exit code, then exits with noteql's exit code.
- `--stdin` supplies typed input for prompts.
- `sql` runs a read-only query (writes fail) and saves the rows. Use it to check side effects in the database. Never use it to set up state: set state up through `noteql` commands or by editing files in `notes/`.

Feature recipes are in [features/README.md](features/README.md).

## Evidence

Proof for a feature means:
- the `run` records of the user commands, in order,
- for any command that changes data, a `sql` record showing the stored rows afterward,
- for sync, the file edits you made in `notes/`, stated in your report next to the `sync` record they explain.

Exercise the real command path. Don't import `db.py` functions or call them directly, because that skips the CLI the user types. Report the run's `evidence/` path with the result.

## Cleanup

```bash
$V cleanup
```

Stops this run's Postgres (only the one in `$NOTEQL_VERIFY_RUN/pgdata`) and deletes `pgdata/` and `notes/`. `evidence/` stays at `/tmp/noteql-verify/<id>/evidence/`. Run cleanup after every run, failed ones too. Never kill Postgres by process name: the user may run their own.
