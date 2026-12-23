import numpy as np

import history_spell_test as t


def test_spells_are_read_from_a_history():
    on, off = t.spells(np.array([0, 0, 1, 1, 1, 0, 1]))
    assert on.tolist() == [3, 1] and off.tolist() == [2, 1]


def test_random_lights_keep_the_rhythm_but_not_the_dates():
    v = np.array(([0] * 18 + [1] * 6) * 20)
    r = np.random.default_rng(0)
    x = [t.random_light(v, r) for _ in range(200)]
    assert all(len(q) == len(v) for q in x) and abs(np.mean(x) - v.mean()) < 0.03
    inner = np.concatenate([t.spells(q)[0][1:-1] for q in x])                 # the first and last spells may be cut
    assert set(inner) == {6}
    assert np.std([q[0:24].argmax() for q in x]) > 3                          # they start at different places
