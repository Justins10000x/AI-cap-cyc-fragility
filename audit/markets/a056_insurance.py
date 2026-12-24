"""
a056_insurance.py -- X063's third source: does CoreWeave's default insurance put event K at 0.29? It depends on how much dearer insurance is than the average loss.
X063 divides by 1.2 to 2.0, from memory of Hull, Predescu and White (2005), which compared bond prices with past default rates. Berndt, Douglas, Duffie and Ferguson (NBER 24213, 2002-2015, 505 US firms)
measured it on default insurance itself: the price above expected loss, over expected loss, has a median of 4.0 for Ba, 3.4 for B, 2.5 for Caa and 2.1 for Ca-C. Price over expected loss is one more: 5.0, 4.4, 3.5, 3.1.
In calm 2004 the median over all firms was 2.3; in 2008, 6.2. Which way I lean: a higher ratio lowers K, away from my registered 0.30 and towards research's 0.25.

    ~/auditenv2/bin/python -B audit/markets/a056_insurance.py
"""
from pathlib import Path
import itertools
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/markets")]
from a041_prediction_markets import either  # noqa: E402

out = []; say = lambda s="": (out.append(s), print(s))
S, T = .1180, 2.02
def run(name, ratios):
    c = [1 - np.exp(-S / (1 - r) / q * T) for r in (.30, .35, .40) for q in ratios]
    k = np.array([either(x, o, z) for x, o, z in itertools.product(c, (.08, .13, .20), (.3, .5, .7))])
    say(f"   {name:52s} CoreWeave {np.median(c):.2f} ({min(c):.2f} to {max(c):.2f}); K middle {np.median(k):.2f}, middle half {np.quantile(k, .25):.2f} to {np.quantile(k, .75):.2f}"); return k
say("CoreWeave's 5-year insurance at 1,180bp (17 December), held flat to the end of 2028; Oracle and the link as in A052")
run("X063: 1.2, 1.5, 2.0", (1.2, 1.5, 2.0)); a = run("Berndt and others, by rating: 3.5 (Caa), 4.4 (B), 5.0 (Ba)", (3.5, 4.4, 5.0)); run("the same paper, calm to crisis: 2.3, 3.9, 6.2", (2.3, 3.9, 6.2)); b = run("both papers together: 1.2, 1.5, 2.0, 3.5, 4.4", (1.2, 1.5, 2.0, 3.5, 4.4))
say(f"   Oracle alone, at 0.08 to 0.20, sets a floor under all of these: with CoreWeave at zero K would be {np.median([.08, .13, .20]):.2f}")
say("   A flat curve is a guess too. When a company looks close to trouble, short insurance often costs more a year than long, which would raise every line")
open(ROOT / "audit/markets/a056_output.txt", "w").write("\n".join(out) + "\n")
