"""Checks for the demo-1 evaluation code (small and offline)."""

import numpy as np
import pandas as pd
import pytest

from aicrypt import cipher_data as cd
from aicrypt import cipher_id as cid
from aicrypt import classical as cl
from aicrypt import features as ft


def test_wilson_interval_hand_computed():
    # By hand, in the other standard form (2np + z^2 -/+ z sqrt(z^2 + 4np(1-p))) / (2(n + z^2)),
    # with n = 100, p = 0.8, z = 1.96: (163.8415 -/+ 16.1434) / 207.683.
    low, high = cid.wilson_interval(80, 100)
    assert low == pytest.approx(0.71117, abs=1e-4)
    assert high == pytest.approx(0.86663, abs=1e-4)
    assert cid.wilson_interval(0, 10)[0] == pytest.approx(0.0, abs=1e-12)
    assert cid.wilson_interval(10, 10)[1] == pytest.approx(1.0)


def test_models_use_known_columns():
    known = set(cid.ALL_FEATURES)
    assert cid.MAIN_MODEL in cid.MODELS
    for columns, factory in cid.MODELS.values():
        assert set(columns) <= known
        assert hasattr(factory(0), "fit")


def test_evaluate_by_length_shapes():
    rng = np.random.default_rng(0)
    p = np.linspace(1, 8, 26)
    books = {i: "".join(cl.ALPHABET[j] for j in rng.choice(26, 4000, p=p / p.sum())) for i in (1, 2)}
    reference = ft.english_reference([books[1]])

    def table(book_ids, n):
        df = pd.concat([cd.make_dataset({b: books[b] for b in book_ids}, L, n, rng) for L in (50, 100)])
        return pd.concat([ft.extract_features(df["ciphertext"], reference),
                          df[["cipher", "length"]].reset_index(drop=True)], axis=1)

    results, predictions = cid.evaluate_by_length(table([1], 30), table([2], 10), seed=0)
    assert len(results) == 2 * len(cid.MODELS)
    assert list(results.columns) == ["model", "length", "accuracy", "ci_low", "ci_high",
                                     "n_train", "n_test", "fit_seconds"]
    assert (results["n_train"] == 120).all() and (results["n_test"] == 40).all()
    assert ((results["ci_low"] <= results["accuracy"]) & (results["accuracy"] <= results["ci_high"])).all()
    y_true, y_pred = predictions[(cid.MAIN_MODEL, 100)]
    assert len(y_true) == len(y_pred) == 40 and set(y_pred) <= set(cid.CLASSES)
