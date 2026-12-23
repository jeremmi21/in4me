# Agent instructions — set up in4me for a new person

## Goal
Configure and run this local in4me installation for the person who is using it. Do not publish their profile, derived chart data, or personal outputs.

## Rules
- Read `README.md`, `design_draft.md`, `pyproject.toml`, `.gitignore`, and this file before changing anything.
- Do not ask for, store, or use account credentials. in4me needs birth/profile details, not credentials. Never put secrets in files, command history, chat transcripts, or generated artifacts.
- Ask the user directly for the fields listed below. Do not infer a birth time, timezone, coordinates, or identity from repository history, machine state, or another person's profile.
- Keep local `birth.json`, `corpus/asteroids.json`, `kb.sqlite`, and `out/` untracked. Do not commit, upload, publish, or quote private profile data.
- Keep the existing code, calculations, and visual design. Do not claim scientific validity or advice value.
- Do not overwrite user-authored meanings in `corpus/meanings.jsonl` or other corpus files.

## Required profile inputs
Ask for:
1. Display name (can be a pseudonym).
2. Birth date (`YYYY-MM-DD`).
3. Birth time (`HH:MM`) if known, plus precision: `exact`, `minute`, `hour`, or `unknown`.
4. Birth city and country.
5. IANA timezone (for example `Africa/Nairobi`). Ask if uncertain; do not substitute the computer's current timezone.
6. Birth city latitude and longitude in decimal degrees. The current astrology compute path requires both; do not guess them. Ask for permission to look up coordinates online if needed, and cite the lookup source.

Do not collect gender or other sensitive fields unless a current code path demonstrably requires them and the user agrees.

Explain that `unknown` time intentionally omits time-dependent results. An hour-level time produces lower-confidence results. Never guess to fill missing details.

## Setup procedure
1. Confirm the working directory is the `in4me/` project root. Check for Python 3.13+ and `uv`; if absent, explain the missing prerequisite rather than silently installing software or changing global settings. Current astrology requires `lat` and `lng` in `birth.json`; include the user's confirmed decimal-degree coordinates.
2. Check whether local `birth.json` already exists. If it does, do not replace it; ask whether to keep it or back it up before any explicit replacement.
3. If no profile exists, make a local copy of `birth.sample.json` named `birth.json`; replace the synthetic values only with the user's explicitly supplied values. Validate date/time syntax and `time_precision`. Confirm the IANA timezone with the user if it cannot be verified from available local tools.
4. Run the existing pipeline from this folder, in documented order. Use `uv sync` to install the pinned project dependencies if needed. Then run:

   ```text
   uv run python build_kb.py
   uv run python fetch_asteroids.py
   uv run python make_corpus.py
   uv run python ingest_corpus.py
   uv run python make_wheel.py --light
   uv run python make_map.py --light
   uv run python export_web.py
   ```

   `fetch_asteroids.py` needs network access to JPL Horizons. Ask before running it; if the user declines or it fails, continue only if the pipeline permits and state which asteroid results are absent. Never invent cached positions.
5. Verify the database exists, `uv run python show.py all` returns factors, and `out/web/index.html` and `out/web/data.json` exist. Do not print or paste private profile data into a public channel.
6. Use `webui/serve.bat` on Windows to open the exported UI. On other operating systems, serve `out/web/` with a local static HTTP server; explain that the included launcher is Windows-specific.
7. Summarize what was produced, what requires network, skipped steps, uncertainty flags, and where local data is stored. State clearly that files remain local unless the user chooses to share them.

## Stop conditions
- Stop before modifying an existing profile if the user has not authorized replacement.
- Stop and explain if required code or commands are missing. Do not create a fallback implementation or claim success without verification.
- If asked to publish, first inspect the exact files and confirm that no local profile, SQLite database, asteroid cache, exported data, screenshots, or other personally identifying content is included. Never publish on the user's behalf without explicit authorization.
