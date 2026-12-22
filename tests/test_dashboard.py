"""R022 item 6: the page's numbers equal the tables' values. Item 3: red only where the stress rule holds."""
from html.parser import HTMLParser
import re

import pandas as pd
import pytest

import dashboard as d


class Page(HTMLParser):
    """Collects the marked cells, and the visible text that is outside them."""
    VOID = {"meta", "link", "br", "img"}

    def __init__(self):
        super().__init__()
        self.cells, self.loose, self.stack, self.tiles = [], [], [], {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in self.VOID:
            self.stack.append((tag, a))
        if "data-v" in a:
            self.cells.append([a, ""])
        if tag == "li" and re.match(r"B\d+$", a.get("id", "")):
            self.tiles[a["id"]] = a["class"].split()

    def handle_endtag(self, tag):
        self.stack.pop()

    def handle_data(self, s):
        if any(t in ("style", "script", "title") for t, _ in self.stack):
            return
        if any("data-v" in a for _, a in self.stack):
            self.cells[-1][1] += s
        else:
            self.loose.append(s)


@pytest.fixture(scope="module")
def text():
    return d.page(d.ROOT, snap="SNAPSHOT DAY")


@pytest.fixture(scope="module")
def parsed(text):
    p = Page()
    p.feed(text)
    return p


def test_every_marked_value_equals_its_table(parsed):
    assert len(parsed.cells) > 150
    for a, shown in parsed.cells:
        t = pd.read_csv(f"{d.ROOT}/{a['data-t']}", dtype=str, keep_default_na=False)
        v = t.loc[int(a["data-r"]), a["data-c"]]
        assert a["data-v"] == v
        try:                                       # the number a reader sees is the table's, sign included
            x = float(v)
        except ValueError:
            continue
        assert float(shown.replace("\u2212", "-").rstrip("%")) == pytest.approx(x, abs=0.005), a


def test_no_number_outside_a_marked_cell_except_the_fixed_wording(parsed):
    fixed = ["by the close of 2028", "7 and 8 December 2026", "7 February 2027", "scores 0.25"]
    loose = " ".join(parsed.loose)
    for f in fixed:
        assert f in loose
        loose = loose.replace(f, "")
    codes = re.compile(r"\b[A-Z]\d+[a-z]?\b")       # light codes such as T5 or E1a
    assert not re.search(r"\d", codes.sub("", loose)), re.findall(r".{20}\d.{20}", codes.sub("", loose))


def test_red_means_the_stress_rule_holds_and_no_reading_is_grey(parsed):
    now = pd.read_csv(f"{d.ROOT}/results/block_states_now.csv").set_index("block").state
    assert set(parsed.tiles) == set(now.index)
    for b, cls in parsed.tiles.items():
        assert ("s" in cls) == (now[b] in ("stress", "stress_more", "on_2plus")), b
        assert ("g" in cls) == (now[b] == "no_reading"), b


def test_futures_sum_to_one_hundred_and_match_the_registered_design():
    f = pd.read_csv(f"{d.ROOT}/results/futures.csv")
    assert f.groupby("chat").pct.sum().tolist() == pytest.approx([100, 100])
    r = f[f.chat == "research"].set_index("future").pct
    assert r.F1 == 62.5 and r.F2 == 12.5 and r.F3a + r.F3b == 25


def test_disclosures_are_on_the_page(text):
    assert "made by Anthropic" in text and "not investment advice" in text


def test_a_late_funding_entry_dated_before_the_start_is_not_new_evidence():
    import blocks
    assert "T8" in blocks.MARKET_DATED
    assert blocks.predates("last round $1250B (2026-11-06)", "2026-12-13")


def test_unregistered_base_rates_are_kept_and_match_their_table():
    o = pd.read_csv(f"{d.ROOT}/forecasts/other_baselines.csv").set_index("qid").baseline_probability
    t = pd.read_csv(f"{d.ROOT}/results/question_base_rates.csv").set_index("qid").other_rate.dropna()
    assert o.to_dict() == pytest.approx(t.to_dict())
