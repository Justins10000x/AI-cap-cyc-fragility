"""A001: re-run src/oos_realtime.py's frozen `one()` job for chosen series, in chunks that fit the
audit shell's 3-minute limit. Does not modify src/. Usage (from scratch repo root):
  python a001_oos_chunk.py OUTCSV SERIES [SERIES ...]"""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "src"))
from multiprocessing import Pool
import pandas as pd
import oos_realtime as o
if __name__ == "__main__":
    out, series = sys.argv[1], sys.argv[2:]
    jobs = []
    for t in series:
        dates = o.weekly(t).index
        jobs += [(t, d) for d in dates[dates >= o.START]]
    with Pool(4) as p:
        rows = p.map(o.one, jobs, chunksize=1)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(len(rows), "rows ->", out)
