# in4me

**A local, personal reference for exploring your birth chart through several symbolic systems.** in4me computes chart factors, stores them in SQLite, connects them to authored meanings, and exports a read-only web interface.

It is designed to run on your own computer. It is not a hosted service, a multi-user app, or a source of scientific or professional advice.

## What you can do

- Explore **Astrology, Human Design, BaZi, Destiny Matrix, and Numerology** from one birth profile.
- Browse the existing web interface: **Today**, **Chart**, **Factors**, and **Themes**.
- Search factors and meanings from the terminal or the web interface.
- Rebuild computed facts locally; keep interpretations separate from calculations.

The available results depend on the profile's birth-time precision. With an unknown time, time-dependent results are omitted rather than guessed.

## Quick start (Windows)

Requirements: Windows, Python 3.13+, and [uv](https://docs.astral.sh/uv/).

1. Copy `birth.sample.json` to `birth.json` in this folder.
2. Edit `birth.json` with your own details. The sample is synthetic; replace every example value. Use an IANA timezone such as `Africa/Nairobi`, and set `lat` and `lng` to the birth city's decimal-degree coordinates (required by the astrology calculator).
3. Open a terminal in this folder and run:

   ```powershell
   uv sync
   uv run python build_kb.py
   uv run python fetch_asteroids.py
   uv run python make_corpus.py
   uv run python ingest_corpus.py
   uv run python make_wheel.py --light
   uv run python make_map.py --light
   uv run python export_web.py
   ```

   `fetch_asteroids.py` contacts NASA/JPL Horizons. Skip it if you do not want a network request; asteroid results will not be refreshed. The other calculation and export steps are local.

4. Double-click `webui/serve.bat` and follow its prompt to open the exported interface. The launcher serves `out/web/` locally; it does not upload your data.

The first run creates local files such as `kb.sqlite`, `corpus/asteroids.json`, and `out/`. They are ignored by Git. Keep them private and do not commit them. `birth.json` is also ignored so the profile stays local.

## Use it day to day

### Open the web interface again

Run `webui/serve.bat`. After a new export, close and reopen the browser page to see the updated data.

### Rebuild and export

From this folder, run the build commands above. The compute step writes facts; corpus steps load authored/composed meanings; the final export prepares the web interface.

### Search from the terminal

```powershell
uv run python show.py all
uv run python show.py "emotional authority"
```

### Change your birth details

Edit your local `birth.json`, then rebuild the knowledge base and refresh the asteroid cache if the birth moment changed. Re-run corpus ingestion and web export as needed. Do not replace a profile without backing up any personal meanings or data you want to keep.

## Birth-time precision

Set `time_precision` honestly in `birth.json`:

- `exact` or `minute`: time-dependent systems are computed from the supplied time.
- `hour`: time-dependent results are marked low confidence.
- `unknown`: time-dependent results are omitted; date-only systems remain available.

Do not use a guessed time to fill a missing value. Optional `time_window` is for a known range; the system keeps only facts stable across its samples. The current astrology calculator requires `lat` and `lng` in decimal degrees; confirm these for your birth city rather than guessing.

## Privacy and limits

- Your profile and generated chart are personal data. Keep `birth.json`, `kb.sqlite`, `corpus/asteroids.json`, and `out/` private.
- These paths are ignored by Git, but ignore rules do not remove files already tracked or prevent deliberate uploads. Check your repository and hosting settings before sharing anything.
- in4me has no accounts, encryption layer, remote sync, or multi-person profile management. Anyone with access to your computer or copied files may be able to read them.
- The UI is read-only. It does not edit your profile or save changes.
- Interpretations are symbolic and may be unsourced. They are not medical, mental-health, legal, financial, or scientific advice.
- The included `webui/serve.bat` is Windows-specific. On macOS/Linux, serve `out/web/` with a local static server of your choice.

## How the data is organized

- `birth.json` — your local profile; create it from `birth.sample.json`.
- `build_kb.py` and `compute/` — calculate factors into `kb.sqlite`.
- `corpus/` — authored and composed meanings. Hand-authored entries take precedence over generated ones.
- `show.py` — inspect or search the local knowledge base.
- `today.py` — calculate transits for the current day.
- `export_web.py` and `web/` — export and display the read-only interface.
- `webui/` — portable local launcher and static host for the exported interface.

For an agent-guided setup, read [`agents/INSTRUCTIONS.md`](agents/INSTRUCTIONS.md). It tells an agent how to collect profile details safely, run the existing pipeline, and verify the result without asking for account credentials.

## Sources and licensing

The project uses Kerykeion for Western astrology, libephemeris for Human Design and positions, JPL Horizons for asteroid data, a vendored MIT BaZi engine, and project code for other calculations. Check the relevant dependency and vendor license notices before redistributing or hosting the software. Some dependencies use licenses that may impose obligations when you distribute modified copies; this README is not legal advice.
