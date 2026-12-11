import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import refresh as r  # noqa: E402


def test_float_noise_is_not_material():
    old = pd.DataFrame({"a": ["x", "y"], "v": [267.89759999999995, 0.31892571428571426]})
    new = pd.DataFrame({"a": ["x", "y"], "v": [267.8976, 0.3189257142857143]})
    assert r.compare(old, new)["material"] is False


def test_moved_values_are_material_and_named():
    old = pd.DataFrame({"a": ["x", "y"], "dd": [0.91, 3.30], "note": ["p", "q"]})
    new = pd.DataFrame({"a": ["x", "y"], "dd": [0.86, 3.30], "note": ["p", "r"]})
    c = r.compare(old, new)
    assert c["material"] and c["moved"] == {"dd": 1, "note": 1}


def test_new_dates_counted_as_rows_added_on_a_unique_key():
    old = pd.DataFrame({"Date": ["2026-12-01", "2026-12-02"], "v": [1.0, 2.0]})
    new = pd.DataFrame({"Date": ["2026-12-01", "2026-12-02", "2026-12-07"], "v": [1.0, 2.0000001, 3.0]})
    c = r.compare(old, new)
    assert (c["added"], c["removed"], c["moved"]) == (1, 0, {})


def test_new_and_dropped_columns_are_material():
    c = r.compare(pd.DataFrame({"a": [1], "b": [2]}), pd.DataFrame({"a": [1], "c": [2]}))
    assert c["moved"] == {"b": "dropped", "c": "new"}
