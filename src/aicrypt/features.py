"""Engineered features for demo 1: telling the cipher type from the ciphertext alone.

The feature families are the ones named in the project notes (index of
coincidence, letter frequencies, bigram statistics), after Focardi & Luccio
(2018) and NCID (Leierzopf et al., 2021); the exact feature set below is mine.
The input is ciphertext only: keys, books and offsets never reach the model.

Columns of `extract_features` (all are frequencies or rates, so they do not grow
with the text length):

- ioc: index of coincidence, sum c_i (c_i - 1) / (N (N - 1)) over the 26 letters.
- ioc_bigram: the same over the N - 1 overlapping bigrams (676 classes).
- double_rate: share of adjacent letter pairs that are the same letter.
- chi2_english: chi-squared distance of the letter frequencies f from the English
  reference r, sum (f_i - r_i)^2 / r_i, i.e. the chi-squared statistic divided by N.
- chi2_best_shift: the smallest of those distances over the 26 Caesar shifts.
- freq_A .. freq_Z: letter frequencies.
- rank_01 .. rank_26: the same frequencies sorted from most to least common
  (unchanged by Caesar, substitution and transposition alike).
- bg_AA .. bg_ZZ (only with bigrams=True): the 676 overlapping-bigram frequencies.

Texts with fewer than 2 letters (or 2 bigrams) get 0 for the coincidence and
double-rate features, and an empty text gets all-zero frequencies.
"""

from collections.abc import Sequence

import numpy as np
import pandas as pd

from .classical import ALPHABET

_A = ord("A")
SCALAR = ["ioc", "ioc_bigram", "double_rate", "chi2_english", "chi2_best_shift"]
UNIGRAM = [f"freq_{c}" for c in ALPHABET]
SORTED = [f"rank_{i:02d}" for i in range(1, 27)]
BIGRAM = [f"bg_{a}{b}" for a in ALPHABET for b in ALPHABET]

FEATURE_GROUPS = {
    "ioc": ["ioc", "ioc_bigram", "double_rate"],
    "chi2": ["chi2_english", "chi2_best_shift"],
    "unigram": UNIGRAM,
    "sorted": SORTED,
    "bigram": BIGRAM,
}
"""Named column groups, so a model can be trained on a subset (e.g. "ioc" only)."""


def letter_frequencies(texts: Sequence[str]) -> np.ndarray:
    """(n, 26) letter frequencies of each text (rows of an empty text are 0)."""
    codes, lengths = _encode(texts)
    rows = np.repeat(np.arange(len(lengths)), lengths)
    counts = np.bincount(rows * 26 + codes, minlength=len(lengths) * 26).reshape(-1, 26)
    return counts / np.maximum(lengths, 1)[:, None]


def english_reference(books: dict[int, str] | Sequence[str]) -> np.ndarray:
    """Letter frequencies (26,) pooled over the given texts: pass the training books only."""
    texts = list(books.values()) if isinstance(books, dict) else list(books)
    counts = sum(np.bincount(_encode([t])[0], minlength=26) for t in texts)
    if np.any(counts == 0):
        missing = [ALPHABET[i] for i in np.flatnonzero(counts == 0)]
        raise ValueError(f"reference text never contains {missing}; chi-squared would divide by zero")
    return counts / counts.sum()


def caesar_chi2(freqs: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """(n, 26) chi-squared distances: column k assumes a Caesar shift of k.

    Under shift k, ciphertext letter (p + k) mod 26 stands for plaintext letter p,
    so column k compares f[(p + k) mod 26] with r[p]. The argmin of a row is the
    classical chi-squared estimate of that text's Caesar key (and, applied to each
    column of a Vigenere ciphertext, of each key letter).
    """
    freqs = np.atleast_2d(freqs)
    reference = np.asarray(reference, dtype=float)
    idx = (np.arange(26)[:, None] + np.arange(26)[None, :]) % 26  # idx[k, p] = (p + k) mod 26
    shifted = freqs[:, idx]  # (n, 26 shifts, 26 letters)
    return ((shifted - reference) ** 2 / reference).sum(axis=2)


def extract_features(
    texts: Sequence[str],
    reference: np.ndarray,
    bigrams: bool = False,
    chunk_size: int = 4096,
) -> pd.DataFrame:
    """One row of features per ciphertext (see the module docstring for the columns)."""
    texts = list(texts)
    parts = [
        _chunk_features(texts[i : i + chunk_size], reference, bigrams)
        for i in range(0, len(texts), chunk_size)
    ]
    columns = SCALAR + UNIGRAM + SORTED + (BIGRAM if bigrams else [])
    data = np.vstack(parts) if parts else np.zeros((0, len(columns)))
    return pd.DataFrame(data, columns=columns)


def _encode(texts: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
    joined = "".join(texts)
    codes = np.frombuffer(joined.encode("ascii"), dtype=np.uint8).astype(np.int64) - _A
    if codes.size and (codes.min() < 0 or codes.max() > 25):
        raise ValueError("texts must contain only A-Z")
    lengths = np.fromiter((len(t) for t in texts), dtype=np.int64, count=len(texts))
    return codes, lengths


def _coincidence(counts: np.ndarray, totals: np.ndarray) -> np.ndarray:
    pairs = totals * (totals - 1)
    hits = (counts * (counts - 1)).sum(axis=1)
    return np.divide(hits, pairs, out=np.zeros(len(totals)), where=pairs > 0)


def _chunk_features(texts, reference, bigrams):
    n = len(texts)
    codes, lengths = _encode(texts)
    rows = np.repeat(np.arange(n), lengths)

    uni = np.bincount(rows * 26 + codes, minlength=n * 26).reshape(n, 26)
    freqs = uni / np.maximum(lengths, 1)[:, None]

    # Overlapping bigrams, never across the boundary between two texts.
    same = rows[:-1] == rows[1:]
    bg_rows = rows[:-1][same]
    first, second = codes[:-1][same], codes[1:][same]
    n_bigrams = np.maximum(lengths - 1, 0)
    bi = np.bincount(bg_rows * 676 + first * 26 + second, minlength=n * 676).reshape(n, 676)
    doubles = np.bincount(bg_rows, weights=(first == second), minlength=n)

    chi2 = caesar_chi2(freqs, reference)
    scalar = np.column_stack([
        _coincidence(uni, lengths),
        _coincidence(bi, n_bigrams),
        np.divide(doubles, n_bigrams, out=np.zeros(n), where=n_bigrams > 0),
        chi2[:, 0],
        chi2.min(axis=1),
    ])
    blocks = [scalar, freqs, -np.sort(-freqs, axis=1)]
    if bigrams:
        blocks.append(bi / np.maximum(n_bigrams, 1)[:, None])
    return np.hstack(blocks)
