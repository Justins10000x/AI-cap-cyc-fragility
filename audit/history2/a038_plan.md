# A038 plan, written before the numbers (23 Dec 2026)

**Suspicion.** `history.py`'s null test slides a signal's history by 24 months or more and never by less. A warning window is 24 months wide, so near slides, the ones most likely to score as well as the real signal, are left out of the comparison.
That makes p too small. In a short sample a signal with one lucky warning gets p = 0.0005.

**Check.** Under "the timing is random" every slide is equally likely, including small ones and none. So:
1. for each signal and event, take every slide in turn as if it were the real one, apply the published rule, and count how often p is 0.05 or less. An honest test gives about 5%.
2. the exact p: the share of ALL slides (including zero) that score at least as well as the real one. Then Benjamini-Hochberg over the same 21 pairs.

**What I'll do with it, decided now.** My ruling of today said a light whose best q on Y034 is above 0.10 gives block B8 no reading on 7 February. I'll apply that line to the corrected q, whichever way it falls, and ask research to agree or object before 7 February.
