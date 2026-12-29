# noteql

Search your notes from different apps in one place. noteql copies your notes into a
Postgres database, then searches them from the command line.

Supported apps: Obsidian (any folder of `.md` files).

## Setup

Python 3.10+ and a Postgres database. A free [Neon](https://neon.tech) database works, and so does Postgres on your own machine.

```bash
git clone https://github.com/amelialii/noteql.git
cd noteql
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Make `.env` in the `noteql` folder with your database's connection string:

```
DATABASE_URL=postgresql://user:password@host/dbname
```

noteql creates its tables the first time you run a command.

## Usage

Register a folder once:

```
$ noteql add obsidian ~/notes
Added source 1 (obsidian). Run noteql sync to load its notes.
```

Load its notes into the database:

```
$ noteql sync
Source 1: updated 127, unchanged 0, deleted 0 (758 sections embedded)
```

Run `noteql sync` again whenever your notes change. It only rewrites notes that changed,
and it removes notes whose files you deleted:

```
$ noteql sync
Source 1: updated 2, unchanged 124, deleted 1 (9 sections embedded)
```

`noteql sync obsidian` syncs only Obsidian sources. If a source's folder is missing (moved,
or on an unplugged drive), sync skips it and keeps its notes.

Search:

```
$ noteql search index
CSE 444 - Indexes
Database design
```

See and remove sources:

```
$ noteql sources
1. obsidian  /Users/you/notes  (127 notes)

$ noteql remove 1
Remove 127 notes from /Users/you/notes? Your files aren't touched. [y/N] y
Removed 127 notes
```

`remove` only deletes noteql's copy in the database, never your files.
