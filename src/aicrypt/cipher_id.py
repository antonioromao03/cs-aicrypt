"""Cipher-type classifiers for demo 1 and their evaluation by ciphertext length.

Four models, each given more than the last:

1. "Coincidence stats (3)": logistic regression on the index of coincidence,
   bigram IoC and doubled-letter rate (`FEATURE_GROUPS["ioc"]`).
2. "Classical rules (tree, 3)": a depth-3 decision tree on ioc, chi2_english and
   chi2_best_shift, a learned version of the textbook procedure (IoC for
   polyalphabetic, English frequencies for transposition, best Caesar shift).
3. "Logistic regression (57)": standardised features, all 57 columns.
4. "Random forest (57)": all 57 columns. Fixed in advance as the model for the
   confusion matrix (exhibit 2), before any test result was seen.

One model is trained per ciphertext length, on that length's training rows, and
scored on that length's test rows (a held-out book). Nothing is tuned on the test
set.
"""

import time

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from .classical import CIPHERS
from .features import FEATURE_GROUPS, SCALAR, SORTED, UNIGRAM

CLASSES = list(CIPHERS)
ALL_FEATURES = SCALAR + UNIGRAM + SORTED
RULE_FEATURES = ["ioc", "chi2_english", "chi2_best_shift"]
MAIN_MODEL = "Random forest (57)"


def _logreg(seed):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, random_state=seed))


MODELS = {
    "Coincidence stats (3)": (FEATURE_GROUPS["ioc"], _logreg),
    "Classical rules (tree, 3)": (RULE_FEATURES, lambda seed: DecisionTreeClassifier(max_depth=3, random_state=seed)),
    "Logistic regression (57)": (ALL_FEATURES, _logreg),
    MAIN_MODEL: (ALL_FEATURES, lambda seed: RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=seed)),
}
"""name -> (feature columns, factory(seed) -> fresh unfitted sklearn estimator)."""


def wilson_interval(correct: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """95% Wilson score interval for a proportion correct / n."""
    if n == 0:
        return (0.0, 1.0)
    p = correct / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (float(centre - half), float(centre + half))


def evaluate_by_length(
    train: pd.DataFrame,
    test: pd.DataFrame,
    seed: int,
    models: dict = MODELS,
) -> tuple[pd.DataFrame, dict]:
    """Fit every model at every length found in `train`; score on `test` rows of the same length.

    `train` and `test` hold the feature columns plus "cipher" (label) and "length".
    Returns (results, predictions): results has one row per (model, length) with
    accuracy, its 95% Wilson interval, sample counts and fit time in seconds;
    predictions maps (model, length) -> (y_true, y_pred) arrays for the test rows.
    """
    rows, predictions = [], {}
    for length in sorted(train["length"].unique()):
        tr = train[train["length"] == length]
        te = test[test["length"] == length]
        for name, (columns, factory) in models.items():
            model = factory(seed)
            start = time.perf_counter()
            model.fit(tr[columns].to_numpy(), tr["cipher"].to_numpy())
            fit_seconds = time.perf_counter() - start
            y_true = te["cipher"].to_numpy()
            y_pred = model.predict(te[columns].to_numpy())
            correct = int((y_pred == y_true).sum())
            low, high = wilson_interval(correct, len(te))
            rows.append({
                "model": name,
                "length": int(length),
                "accuracy": correct / len(te) if len(te) else float("nan"),
                "ci_low": low,
                "ci_high": high,
                "n_train": len(tr),
                "n_test": len(te),
                "fit_seconds": round(fit_seconds, 3),
            })
            predictions[(name, int(length))] = (y_true, y_pred)
    return pd.DataFrame(rows), predictions
