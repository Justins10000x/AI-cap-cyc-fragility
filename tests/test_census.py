"""src/census.py: Minsky classes on synthetic numbers, and three node-quarters hand-checked against
the raw SEC facts (acceptance test r005 item 2; skipped if data/ isn't present)."""
import os

import numpy as np
import pandas as pd
import pytest

import census as cs


def test_classify_follows_minsky():
    assert cs.classify(10, 2, 5) == "hedge"
    assert cs.classify(6, 2, 5) == "speculative"
    assert cs.classify(1, 2, 5) == "Ponzi"
    assert cs.classify(np.nan, 2, 5) == "n/t"


def test_headline_weights_by_debt_and_counts_untagged():
    p = pd.DataFrame([dict(node="a", quarter_end="2026-09-30", minsky="hedge", debt_incl_finance_leases=300.0),
                      dict(node="b", quarter_end="2026-09-30", minsky="speculative", debt_incl_finance_leases=50.0),
                      dict(node="c", quarter_end="2026-09-30", minsky="Ponzi", debt_incl_finance_leases=50.0),
                      dict(node="d", quarter_end="2026-09-30", minsky="n/t", debt_incl_finance_leases=999.0)])
    h = cs.headline(p).iloc[0]
    assert h.share_debt_speculative_or_ponzi == pytest.approx(0.25) and h.not_tagged == 1 and h.weak_nodes == "b, c"


# Hand-checked on 9 Dec 2026 from the raw company facts: trailing four quarters = last fiscal year
# - year-to-date a year ago + year-to-date now; principal due as tagged at the quarter-end.
# CoreWeave's due corrected 24 Dec: the two current debt lines of its 10-Q, 9,183 + 1,389 (AS013, A046).
HAND = {("crwv", "2026-09-30"): dict(ocf_4q=7_196_949_000, interest_cash_4q=1_650_876_000, principal_due=10_572_000_000, minsky="speculative",
                                     # A013 (12 Dec): expense 2,105,051,000 + capitalised 313,958,000; prepayments 6,263,836,000
                                     interest_4q=2_419_009_000, ocf_ex_deferred_revenue_4q=933_113_000, minsky_ex_prepayments="Ponzi"),
        ("meta", "2026-09-30"): dict(ocf_4q=133_087_000_000, interest_4q=1_461_000_000, principal_due=2_747_000_000, minsky="hedge"),
        ("orcl", "2026-08-31"): dict(ocf_4q=46_940_000_000, interest_4q=5_104_000_000, principal_due=7_625_000_000, minsky="hedge")}


@pytest.mark.skipif(not all(os.path.exists(os.path.join(cs.DATA, f"{c}_companyfacts.json")) for c in ("crwv", "meta", "orcl")),
                    reason="needs data/ (fetch_data.py)")
def test_three_hand_checked_node_quarters():
    for (co, q), want in HAND.items():
        p = cs.node_quarters(co)
        r = p[p.quarter_end.astype(str) == q].iloc[0]
        for k, v in want.items():
            assert (r[k] == v) if isinstance(v, str) else r[k] == pytest.approx(v, abs=1e6), (co, q, k)
