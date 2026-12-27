# noteql

## what it is

noteql searches my notes from different apps.

a terminal command loads notes into one cloud database. i search them
from the terminal, and later from a search page on my notes website.

## principles

- **notes stay where they are.** the database holds a searchable copy;
  nothing is moved or edited in the source apps.
- **measure it.** search quality is a number, not a claim.
- **small and finished** beats big and half-built.

## final product shape

```
   obsidian      notion / onedrive (later)
        \            /
      noteql sync (only process what changed)
              ↓
      cloud postgres (neon)
              ↑
        shared search code
        /            \
  noteql search    search page on notes website
```

- the cli loads data. the website only searches, with a read-only
  database login.
- the search logic lives in one place, so the cli and website give the
  same results.

## schema

v1:

```sql
sources (
  id           SERIAL PRIMARY KEY,
  app          TEXT NOT NULL,   -- 'obsidian', 'notion', 'onedrive'
  account      TEXT,            -- 'personal', 'school'
  root         TEXT NOT NULL,   -- the vault or folder being synced
  UNIQUE (app, root)
);

notes (
  id            SERIAL PRIMARY KEY,
  source_id     INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  external_id   TEXT NOT NULL,  -- id inside the source app
  title         TEXT NOT NULL,
  body          TEXT NOT NULL,
  url           TEXT,           -- link back to the original, if any
  tags          TEXT[],
  content_hash  TEXT NOT NULL,  -- fingerprint of the original content
  modified_at   TIMESTAMPTZ,
  synced_at     TIMESTAMPTZ NOT NULL,
  deleted_at    TIMESTAMPTZ,    -- set when the note is gone from the source
  UNIQUE (source_id, external_id)
);
```

added in v2:

```sql
sections (
  id         SERIAL PRIMARY KEY,
  note_id    INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
  position   INTEGER NOT NULL,  -- order inside the note
  heading    TEXT,
  text       TEXT NOT NULL,
  embedding  VECTOR(n)          -- pgvector; n depends on the model
);
```

- one source has many notes. one note has many sections.
- removing a source deletes its notes too (`ON DELETE CASCADE`).
- every app's notes go in the same `notes` table. each source's code
  turns its own format into these columns, so search never cares where
  a note came from.
- sections exist because one embedding for a long note blurs all its
  topics together.

## sync

```bash
noteql sync ~/my-vault      # load a folder of notes
noteql sources              # list synced folders and their note counts
noteql remove 1             # delete source 1's notes from the database (asks first)
```

- `remove` only touches the database, never the files. syncing the
  folder again brings the notes back.
- later: syncing a vault straight from a github repo.

- an obsidian vault is just a folder of markdown files. `external_id` is
  the path inside the vault, so moving the vault doesn't change ids.
- running sync twice updates rows instead of adding new ones
  (`UNIQUE (source_id, external_id)`).
- if `content_hash` hasn't changed, skip the note. in v2 this also
  avoids recomputing its embeddings.
- notes missing from the source get `deleted_at` set and drop out of
  search.
- renaming or moving a note looks like a delete plus a new note. fine
  for now.
- `modified_at` for a vault in git is the last commit date, because
  cloning resets file dates. use the file date if git has none or the
  file has uncommitted changes.

## search

| kind | good at | how |
|---|---|---|
| keyword | exact terms: "CSE 444", function names | postgres full-text search |
| meaning | half-remembered ideas, different wording | embeddings + pgvector |
| combined | both | merge the two ranked lists |

an embedding is a list of numbers for a piece of text. texts with similar
meanings get nearby numbers, so search finds the sections closest to the
query. results are shown per note, with the best section as the snippet.

to merge the lists, start with reciprocal rank fusion: score each note by
its position in each list. it avoids comparing keyword scores with
embedding distances, which are on different scales.

## evaluation

write ~30 realistic searches, each with the note it should find. include
different kinds: exact terms, different wording, and vague ones. write
them before looking at any results, so they aren't picked to look good.

| | right note is 1st | right note in top 5 |
|---|---|---|
| keyword | [ ] / 30 | [ ] / 30 |
| meaning | [ ] / 30 | [ ] / 30 |
| combined | [ ] / 30 | [ ] / 30 |

also write down which searches failed and why. 30 is small, so a gap of
one or two searches doesn't mean much.

## build order

each step has to work end-to-end before the next.

- v1: `noteql sync obsidian --path` into postgres, and keyword
  `noteql search`.
- v2: sections, embeddings, search by meaning, combined search.
- v3: evaluation. fill in the table above.
- v4: search page on my notes website.
- later: notion or onedrive if there are notes there worth adding,
  `--repo` with scheduled sync, mcp server.

## decisions

- **postgres on neon, not sqlite.** the website has to reach the
  database, and i don't want the data only on my laptop.
- **postgres full-text search, not my own index.** the interesting part
  is search by meaning and measuring it. at ~130 notes a custom index
  wouldn't be noticeably faster.
- **no matching of copies across apps.** this was the original idea,
  but i don't actually keep the same note in several apps.

## open questions

- **embedding model:** an api (easy, but sends note text to another
  company) or a local model (free and private, but harder to run for the
  website, which has to embed each search too). decide at v2.
- **splitting notes:** by heading, by length, or both? look at real notes
  first.
- **what's public:** the website has no login, so anything it can search
  is public. decide which folders to include before v4.

## non-goals

- being a note-taking app
- moving, editing or deleting anything in the source apps
- multi-user
- real-time sync
