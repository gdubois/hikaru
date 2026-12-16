## Pass 151 (2026-12-14) - docs grill: stale facts fixed, vocabulary home, supersede markers, Resume trimmed and gated

User-initiated grill over the process docs (2026-12-14). Six stale facts were fixed in `5b1b029`
(RE index rebuilt, gate duration aligned). This entry records the rest:

- **Q2 - who binds abbreviation**: decisions #43, surface split - the reviewer-brief ban governs
  drawn graphics labels (escape = wider box, smaller cap, new wording); the glossary fitting ladder
  governs engine-rendered text-table strings. Recorded in the brief's Copy section and the
  glossary Abbreviations bullet.
- **Q4 - fit-data duplication**: the glossary `max` column is the pixel budget of the drawn label;
  the target's address ranges live in `docs/text-index.tsv` (box/ranges columns). Note added above
  the Items table so the two files stop duplicating each other's job.
- **Q5 - supersede status markers**: decisions #9 (blanket no-abbreviation superseded by 32/33's
  fitting ladder), #29 (copy-per-repo superseded by 30), #40 (scene reading of the two classroom
  rows superseded by 41). A decision row that names its superseder now says so in the topic column.
- **Q3 - pipeline vocabulary home**: `docs/re/vocabulary.md`, one line per pipeline noun (stage
  TSV, cell, band, slot, charbase, plate, op stream, pin, falsified, ...); pointers from
  `AGENTS.md`, `tools/README.md` and `docs/re/README.md`. Glossary stays translation terms,
  tools/README stays tools.
- **Q6 - status hygiene**: `docs/status.md` Resume trimmed 306 -> ~35 lines of standing state.
  Release history collapsed to one line (v0.4.3 -> v0.7.11; the v0.7.10 bullet dropped - its facts
  live in `dist/notes-v0.7.10.md` and the tag); known limits merged (a)-(d); standing state
  elsewhere; traps pointer. Dead measurements moved, not deleted: NameDisplay slice facts ->
  `docs/re/name-entry.md`; kifu engine deferral + hook cave -> `docs/re/kifu-name.md`;
  painter-pipeline ruling -> decisions #44; dispatch hazard + history-sweep gotchas ->
  `docs/skill-gotchas.md`.
- **Gate**: `tools/splitstatus.py` resume cap extended - release bullets capped at 1
  (`RESUME_RELEASE_CAP`) and Resume line count capped at 120 (`RESUME_LINE_CAP`) - with two pytest
  cases (release cap fires at 2; line cap fires past 120 and stays quiet at 100).
- No code, no build: docs + gate only.
