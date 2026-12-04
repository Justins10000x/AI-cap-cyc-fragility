# Data manifests

One JSON file per frozen data snapshot. Each lists every file's SHA-256 hash and size. The data
itself stays on the Mac in `data/snapshots/<label>/` (git-ignored). These manifests are tracked,
so git history proves what data each result used.

- **Making a snapshot:** `fetch_data.py` makes one automatically after every download. To make
  one by hand: `python src/snapshot.py make --note "..."`.
- **Checking a snapshot is intact:** `python src/snapshot.py verify <label>`.
- **Which snapshot `data/` matches now:** `python src/snapshot.py current`.
- **Running an analysis on an older snapshot:** `DATA_DIR=data/snapshots/<label> python src/<script>.py`.

A snapshot is never edited; a fix is a new download and a new snapshot. Old snapshots can be
deleted to save space unless a write-up cites them. The manifest stays in git either way.

| label | what |
|---|---|
| `20261109-partial` | Recovered 2026-12-04 from the research chat's workspace: Nvidia and CoreWeave company facts, Nvidia revenue, NVDA/SMH/SPY/RSP/CRWV prices and the FRED rate and spread series, as downloaded 9 Nov 2026. The hyperscalers' files from that period were not preserved. |
| `20261202` | The 2 Dec 2026 download, as used by Market v1, History v1, Contagion v1 and the 2026-12-04 audit. |
