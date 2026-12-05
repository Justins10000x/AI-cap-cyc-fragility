# A001 procedure: independent reproduction (audit session 2026-12-05)

Data snapshot: **20261202** (`python3 src/snapshot.py verify 20261202` -> intact; tracked manifest
`data_manifests/20261202.json` identical to the snapshot's own `MANIFEST.json`; `snapshot.py current`
-> 20261202 in both the founder's repo and the scratch copy).

Environment: the linked shell (Linux VM), Python 3.10.12, venv `~/auditenv` from `requirements.txt`:
numpy 2.2.6, pandas 2.3.3, scipy 1.15.3, statsmodels 0.15.0, arch 9.0.0, matplotlib 3.10.9, pytest 9.2.0.
(The 2026-12-04 self-audit used pandas 2.3.3 too, so this is not a cross-version test.)

Steps (nothing in the founder's repo is written; everything runs in `~/audit_scratch/repo`):
1. Copy the repo without `data/`; copy `data/snapshots/20261202/` into the copy and also unpack it as
   the copy's `data/` (minus MANIFEST.json). Re-run `snapshot.py verify` and `current` in the copy.
2. `pytest -q -p no:cacheprovider` in the copy.
3. Run every `src/*.py` in README order with `a001_run.sh` (log: `a001_runs.txt`).
   - `oos_realtime.py` exceeds the shell's 3-minute limit, so its frozen `one()` job is run per
     series with `a001_oos_chunk.py` (NVDA; SMH CRWV; SPY; RSP) -> `a001_oos_regen_csv.txt`.
   - `nvda_valuation.py` is also re-run with prices cut at 2026-11-05 (`a001_cut_1105.sh`).
4. Compare every regenerated `results/*.csv` with the committed one: `a001_compare.py`
   (`a001_compare_output.txt`). Files whose script was not re-run keep the committed copy in the
   scratch tree and therefore show "identical"; see `a001_runs.txt` for which those are
   (gsadf_tests_v3, episodes_v3, size_study, window_sensitivity_nvda).
