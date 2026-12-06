"""Checks for the exhibit-3 Vigenere solvers (small and offline)."""

import numpy as np
import pytest

from aicrypt import classical as cl
from aicrypt import features as ft
from aicrypt import vigenere_solver as vs


def _skewed_text(rng, n):
    # Uneven and jagged like English (a smooth profile would make neighbouring shifts look alike).
    p = rng.permutation(np.linspace(1, 12, 26) ** 2)
    return "".join(cl.ALPHABET[i] for i in rng.choice(26, size=n, p=p / p.sum()))


@pytest.fixture
def plaintext():
    return _skewed_text(np.random.default_rng(0), 3000)


def test_column_counts_and_minimal_period():
    counts = vs.column_counts("ABCABD", 3)
    assert counts.sum() == 6 and counts[0, 0] == 2 and counts[2, 2] == 1 and counts[2, 3] == 1
    assert vs.minimal_period("ABCABC") == "ABC"
    assert vs.minimal_period("ABCAB") == "ABCAB"
    assert vs.minimal_period("AAAA") == "A"


@pytest.mark.parametrize("key", ["LEMONS", "KEY", "CRYPTOLOGY", "ABCDEFG"])
def test_classical_recovers_key_on_long_text(plaintext, key):
    reference = ft.english_reference([plaintext])
    ct = cl.vigenere_encrypt(plaintext, key)
    assert vs.classical_key_length(ct) == len(key)
    assert vs.classical_solve(ct, reference) == key
    assert vs.classical_solve(ct, reference, score="loglik") == key


def test_true_period_beats_non_multiples(plaintext):
    ct = cl.vigenere_encrypt(plaintext, "QWERT")
    scores = {p: vs.mean_column_ioc(ct, p) for p in range(2, 11)}
    assert min(scores[5], scores[10]) > max(s for p, s in scores.items() if p % 5)


def test_calibrate_ratio_in_grid_and_deterministic():
    rng = np.random.default_rng(5)
    keys = [cl.random_vigenere_key(rng) for _ in range(40)]
    texts = [cl.vigenere_encrypt(_skewed_text(rng, 300), k) for k in keys]
    ratio = vs.calibrate_ratio(texts, keys)
    assert ratio in vs.RATIO_GRID
    assert ratio == vs.calibrate_ratio(texts, keys)


def test_plaintext_accuracy_with_equivalent_keys(plaintext):
    pt = plaintext[:200]
    ct = cl.vigenere_encrypt(pt, "ABC")
    assert vs.plaintext_accuracy(ct, "ABC", pt) == 1.0
    assert vs.plaintext_accuracy(ct, "ABCABC", pt) == 1.0
    assert vs.plaintext_accuracy(ct, "ABD", pt) < 1.0


def test_ml_predictor_shapes_and_determinism():
    rng = np.random.default_rng(1)
    texts, keys, plains = [], [], []
    for _ in range(120):
        pt = _skewed_text(rng, 200)
        key = cl.random_vigenere_key(rng)
        texts.append(cl.vigenere_encrypt(pt, key))
        keys.append(key)
        plains.append(pt)
    a = vs.MLKeyPredictor(seed=0).fit(texts[:100], keys[:100])
    b = vs.MLKeyPredictor(seed=0).fit(texts[:100], keys[:100])
    pred = a.predict_keys(texts[100:])
    assert pred == b.predict_keys(texts[100:])
    assert len(pred) == 20 and all(3 <= len(k) <= 10 for k in pred)
    given = a.predict_keys(texts[100:], lengths=[len(k) for k in keys[100:]])
    assert [len(k) for k in given] == [len(k) for k in keys[100:]]

    reference = ft.english_reference(plains[:100])
    table = vs.evaluate(texts[100:], keys[100:], plains[100:], reference, a)
    assert list(table["method"]) == list(vs.METHODS)
    assert table["plaintext_letters"].between(0, 1).all()
    given = table["method"].str.endswith(vs.GIVEN)
    assert table.loc[~given, "length_correct"].notna().all() and table.loc[~given, "key_letters"].isna().all()
    assert table.loc[given, "key_letters"].notna().all() and table.loc[given, "length_correct"].isna().all()


def test_paired_bootstrap():
    rng = np.random.default_rng(0)
    a = np.ones(500)
    mean, low, high = vs.paired_bootstrap(a, a, rng)
    assert mean == low == high == 0.0
    b = rng.random(500)
    mean, low, high = vs.paired_bootstrap(b + 0.1, b, rng)
    assert mean == pytest.approx(0.1) and low == pytest.approx(0.1) and high == pytest.approx(0.1)
    c = rng.random(500)
    mean, low, high = vs.paired_bootstrap(c, rng.random(500), rng)
    assert low < mean < high
