"""src/policy_watch.py on synthetic filing text, including Oracle's Q2 FY27 wording."""
import os

import policy_watch as pw

ORACLE = ("<p>Remaining performance obligations were $638.0 billion. In November 2026, the U.S. government issued a "
          "rule restricting the provision of certain advanced computing services to customers headquartered or with "
          "an ultimate parent company headquartered in designated locations. As a result, we cancelled certain "
          "contracts and will refund customer prepayments of $13.3 billion.</p>")
RISK = ("<p>Export controls may affect us. The U.S. Department of Commerce's rule, Addressing Remote Access to "
        "Advanced Semiconductors, may require licenses. We continue to evaluate it.</p>")
NOISE = "<p>In November 2026 we opened an office. Advanced computing is our business. We are headquartered in Texas.</p>"


def test_mentions_and_effect_candidates():
    p = pw.passages(pw.to_text(ORACLE))
    assert len(p) == 1 and p[0][2]                    # the next sentence speaks of cancelled contracts
    r = pw.passages(pw.to_text(RISK))
    assert len(r) == 1 and not r[0][2]                # named, but only "may require": not an effect
    assert pw.passages(pw.to_text(NOISE)) == []       # November 2026 and the topic in different sentences


def test_scan_reads_the_filings_folder(tmp_path):
    d = tmp_path / "filings"
    d.mkdir()
    (d / "orcl_10-Q_2026-12-15.htm").write_text(ORACLE)
    (d / "msft_10-Q_2026-10-29.htm").write_text(NOISE)
    rows = {r["company"]: r for r in pw.scan(str(tmp_path))}
    assert rows["orcl"]["mentions"] == 1 and rows["orcl"]["effect_candidates"] == 1 and rows["orcl"]["after_rule"]
    assert rows["msft"]["mentions"] == 0 and not rows["msft"]["after_rule"]
