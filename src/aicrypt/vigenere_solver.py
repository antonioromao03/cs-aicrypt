"""Vigenere key recovery for demo 1, exhibit 3: a classical solver against an ML predictor.

Both work in two stages, first the key length and then one Caesar shift per
column (column j holds ciphertext letters j, j + p, j + 2p, ... for period p),
and both see the same information: letter counts, never a dictionary.

Classical (the English letter frequencies of the training books, plus one number):
- Key length: for each candidate period, the mean index of coincidence (IoC) of its
  columns. The true period and its multiples give English-like columns; other
  periods mix shifts and score lower. A divisor of the true period mixes only a few
  shifts, though, and can score well above random, so the estimate is the smallest
  candidate scoring at least `ratio` times the best candidate's score (the textbook
  "smallest period that looks like English"). `ratio` is the solver's only
  parameter; `calibrate_ratio` picks it on training ciphertexts, never on test ones.
- Shifts: per column, the shift whose decryption best matches English letter
  frequencies, scored two ways: chi-squared distance (`features.caesar_chi2`, the
  textbook method named in the project notes) and log-likelihood, sum c_i log r_i
  over the column's letter counts c and the reference r (the maximum-likelihood
  shift, which is less thrown by rare letters in short columns).

ML (learned from training ciphertexts with known keys; no English reference given):
- Key length: a random forest on the mean column IoC profile for periods 1 to 20,
  so it can learn how multiples and divisors of the true period behave.
- Shifts: a small neural network (MLP) on a column's 26 letter frequencies and its
  length, trained on columns cut at the true period.
"""

import time

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier

from .classical import ALPHABET, vigenere_decrypt
from .features import caesar_chi2

KEY_LENGTHS = tuple(range(3, 11))  # project spec: Vigenere keys of length 3 to 10
PROFILE_PERIODS = tuple(range(1, 21))


def _codes(text: str) -> np.ndarray:
    return np.frombuffer(text.encode("ascii"), dtype=np.uint8).astype(np.int64) - ord("A")


def column_counts(text: str, period: int) -> np.ndarray:
    """(period, 26) letter counts of each column of `text` cut at `period`."""
    codes = _codes(text)
    cols = np.arange(len(codes)) % period
    return np.bincount(cols * 26 + codes, minlength=period * 26).reshape(period, 26)


def mean_column_ioc(text: str, period: int) -> float:
    """Mean index of coincidence over the columns (columns with < 2 letters are skipped)."""
    counts = column_counts(text, period)
    n = counts.sum(axis=1)
    ok = n >= 2
    if not ok.any():
        return 0.0
    ioc = (counts[ok] * (counts[ok] - 1)).sum(axis=1) / (n[ok] * (n[ok] - 1))
    return float(ioc.mean())


def ioc_profile(texts, periods=PROFILE_PERIODS) -> np.ndarray:
    """(n, len(periods)) mean column IoC of each text at each period."""
    return np.array([[mean_column_ioc(t, p) for p in periods] for t in texts])


def minimal_period(key: str) -> str:
    """The shortest key that repeats to `key` (e.g. "ABCABC" -> "ABC"); same decryption."""
    n = len(key)
    for p in range(1, n + 1):
        if n % p == 0 and key[:p] * (n // p) == key:
            return key[:p]
    return key


def plaintext_accuracy(ciphertext: str, key: str, plaintext: str) -> float:
    """Share of plaintext letters that `key` decrypts correctly."""
    decrypted = vigenere_decrypt(ciphertext, key)
    return float(np.mean(np.frombuffer(decrypted.encode(), np.uint8) == np.frombuffer(plaintext.encode(), np.uint8)))


# --- Classical ------------------------------------------------------------------


DEFAULT_RATIO = 0.9
RATIO_GRID = tuple(np.round(np.arange(0.70, 1.0001, 0.01), 2))


def _pick_length(scores, candidates, ratio) -> int:
    best = max(scores)
    return next(p for p, s in zip(candidates, scores) if s >= ratio * best)


def classical_key_length(text: str, ratio: float = DEFAULT_RATIO, candidates=KEY_LENGTHS) -> int:
    """Smallest candidate period whose mean column IoC is at least `ratio` x the best."""
    return _pick_length([mean_column_ioc(text, p) for p in candidates], candidates, ratio)


def calibrate_ratio(texts, keys, grid=RATIO_GRID, candidates=KEY_LENGTHS) -> float:
    """The ratio in `grid` that finds the most key lengths on these (training) ciphertexts.

    Ties go to the middle one of the tied values, so the choice is stable.
    """
    scores = [[mean_column_ioc(t, p) for p in candidates] for t in texts]
    truth = [len(minimal_period(k)) for k in keys]
    hits = np.array([sum(_pick_length(s, candidates, r) == L for s, L in zip(scores, truth)) for r in grid])
    best = np.flatnonzero(hits == hits.max())
    return float(grid[best[len(best) // 2]])


SCORES = ("chi2", "loglik")
_SHIFT_IDX = (np.arange(26)[:, None] + np.arange(26)[None, :]) % 26  # [k, p] = (p + k) mod 26


def caesar_loglik(counts: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """(n, 26) log-likelihoods: column k assumes shift k, sum_p c[(p + k) mod 26] log r[p]."""
    counts = np.atleast_2d(counts)
    return (counts[:, _SHIFT_IDX] * np.log(np.asarray(reference, dtype=float))).sum(axis=2)


def classical_shifts(text: str, length: int, reference: np.ndarray, score: str = "chi2") -> str:
    counts = column_counts(text, length)
    if score == "chi2":
        freqs = counts / np.maximum(counts.sum(axis=1, keepdims=True), 1)
        best = caesar_chi2(freqs, reference).argmin(axis=1)
    elif score == "loglik":
        best = caesar_loglik(counts, reference).argmax(axis=1)
    else:
        raise ValueError(f"score must be one of {SCORES}")
    return "".join(ALPHABET[k] for k in best)


def classical_solve(text: str, reference: np.ndarray, length: int | None = None,
                    ratio: float = DEFAULT_RATIO, score: str = "chi2") -> str:
    """Recover the key; pass `length` to skip the length stage (oracle length)."""
    if length is None:
        length = classical_key_length(text, ratio)
    return classical_shifts(text, length, reference, score)


# --- ML -------------------------------------------------------------------------


def _column_features(text: str, length: int) -> np.ndarray:
    counts = column_counts(text, length)
    n = counts.sum(axis=1, keepdims=True)
    return np.hstack([counts / np.maximum(n, 1), n / 100.0])


class MLKeyPredictor:
    """Random forest for the key length, MLP for each column's shift."""

    def __init__(self, seed: int):
        self.length_model = RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=seed)
        self.shift_model = MLPClassifier(hidden_layer_sizes=(128,), max_iter=300, early_stopping=True,
                                         random_state=seed)

    def fit(self, texts, keys) -> "MLKeyPredictor":
        texts, keys = list(texts), list(keys)
        self.length_model.fit(ioc_profile(texts), [len(minimal_period(k)) for k in keys])
        X = np.vstack([_column_features(t, len(k)) for t, k in zip(texts, keys)])
        y = np.concatenate([[ALPHABET.index(c) for c in k] for k in keys])
        self.shift_model.fit(X, y)
        return self

    def predict_length(self, texts) -> np.ndarray:
        return self.length_model.predict(ioc_profile(list(texts)))

    def predict_keys(self, texts, lengths=None) -> list[str]:
        """Keys for `texts`; pass `lengths` to skip the length stage (oracle length)."""
        texts = list(texts)
        if lengths is None:
            lengths = self.predict_length(texts)
        feats = [_column_features(t, int(L)) for t, L in zip(texts, lengths)]
        shifts = self.shift_model.predict(np.vstack(feats))
        keys, pos = [], 0
        for f in feats:
            keys.append("".join(ALPHABET[k] for k in shifts[pos : pos + len(f)]))
            pos += len(f)
        return keys


# --- Evaluation -----------------------------------------------------------------

CHI2, LOGLIK, ML = "Classical, chi-squared", "Classical, log-likelihood", "ML (random forest + MLP)"
GIVEN = ", true length given"
METHODS = (CHI2, LOGLIK, ML, CHI2 + GIVEN, LOGLIK + GIVEN, ML + GIVEN)


def evaluate(ciphertexts, keys, plaintexts, reference, ml_model: MLKeyPredictor,
             ratio: float = DEFAULT_RATIO, per_text: bool = False):
    """One row per method with the exhibit-3 measures on these test ciphertexts.

    - plaintext_letters: mean share of plaintext letters recovered (the headline measure).
    - length_correct: predicted length equals the key's minimal period (end-to-end rows).
    - key_letters: share of key letters right when the true length is given (oracle rows).
    - key_exact: recovered key equivalent to the true one (same minimal period).
    - solve_ms_per_1000: wall-clock to recover 1,000 keys (ML: prediction only).
    Wilson intervals (95%) are given for the two per-ciphertext measures. With
    per_text=True, also returns {method: array of each ciphertext's plaintext-letter
    share}, for paired comparisons between methods on the same ciphertexts.
    """
    from .cipher_id import wilson_interval  # local import keeps module dependencies one-way

    ciphertexts, keys, plaintexts = list(ciphertexts), list(keys), list(plaintexts)
    true_period = [minimal_period(k) for k in keys]
    true_len = [len(k) for k in keys]
    n = len(ciphertexts)

    def run(method):
        start = time.perf_counter()
        lengths = true_len if method.endswith(GIVEN) else [None] * n
        if method.startswith(ML):
            pred = ml_model.predict_keys(ciphertexts, lengths=None if lengths[0] is None else true_len)
        else:
            score = "chi2" if method.startswith(CHI2) else "loglik"
            pred = [classical_solve(c, reference, length=L, ratio=ratio, score=score)
                    for c, L in zip(ciphertexts, lengths)]
        return pred, time.perf_counter() - start

    rows, shares = [], {}
    for method in METHODS:
        pred, seconds = run(method)
        shares[method] = np.array([plaintext_accuracy(c, p, pt) for c, p, pt in zip(ciphertexts, pred, plaintexts)])
        oracle = method.endswith(GIVEN)
        exact = sum(minimal_period(p) == t for p, t in zip(pred, true_period))
        row = {
            "method": method,
            "plaintext_letters": float(shares[method].mean()),
            "length_correct": np.nan,
            "length_ci_low": np.nan,
            "length_ci_high": np.nan,
            "key_letters": np.nan,
            "key_exact": exact / n,
        }
        if oracle:
            row["key_letters"] = float(np.mean([a == b for p, k in zip(pred, keys) for a, b in zip(p, k)]))
        else:
            hits = sum(len(p) == len(t) for p, t in zip(pred, true_period))
            row["length_correct"] = hits / n
            row["length_ci_low"], row["length_ci_high"] = wilson_interval(hits, n)
        row["key_exact_ci_low"], row["key_exact_ci_high"] = wilson_interval(exact, n)
        row["n_test"] = n
        row["solve_ms_per_1000"] = round(1000 * seconds * 1000 / n, 1)
        rows.append(row)
    table = pd.DataFrame(rows)
    return (table, shares) if per_text else table


def paired_bootstrap(a: np.ndarray, b: np.ndarray, rng: np.random.Generator, n_boot: int = 2000):
    """Mean of a - b over the same items and its 95% percentile bootstrap interval."""
    diff = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    low, high = np.percentile(diff[idx].mean(axis=1), [2.5, 97.5])
    return float(diff.mean()), float(low), float(high)
