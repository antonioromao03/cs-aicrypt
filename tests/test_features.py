"""Checks for the demo-1 features, against simple non-vectorised versions."""

from collections import Counter

import numpy as np
import pytest

from aicrypt import classical as cl
from aicrypt import features as ft


def _random_text(rng, n, skew=False):
    p = None
    if skew:  # English-like unevenness, so frequencies are not all equal
        p = np.linspace(1, 8, 26)
        p = p / p.sum()
    return "".join(cl.ALPHABET[i] for i in rng.choice(26, size=n, p=p))


def _naive(text, reference):
    n = len(text)
    uni = Counter(text)
    bigrams = [text[i : i + 2] for i in range(n - 1)]
    bi = Counter(bigrams)
    m = len(bigrams)
    freqs = np.array([uni[c] / n if n else 0.0 for c in cl.ALPHABET])
    chi2 = [
        sum((freqs[(p + k) % 26] - reference[p]) ** 2 / reference[p] for p in range(26)) for k in range(26)
    ]
    return {
        "ioc": sum(c * (c - 1) for c in uni.values()) / (n * (n - 1)) if n > 1 else 0.0,
        "ioc_bigram": sum(c * (c - 1) for c in bi.values()) / (m * (m - 1)) if m > 1 else 0.0,
        "double_rate": sum(b[0] == b[1] for b in bigrams) / m if m else 0.0,
        "chi2_english": chi2[0],
        "chi2_best_shift": min(chi2),
        "freqs": freqs,
        "bigram_freqs": np.array([bi[a + b] / m if m else 0.0 for a in cl.ALPHABET for b in cl.ALPHABET]),
    }


@pytest.fixture
def reference():
    return ft.english_reference([_random_text(np.random.default_rng(0), 5000, skew=True)])


def test_ioc_extremes(reference):
    df = ft.extract_features(["AAAA", "ABCD"], reference)
    assert df["ioc"].tolist() == [1.0, 0.0]
    assert df["double_rate"].tolist() == [1.0, 0.0]


def test_matches_naive_implementation_mixed_lengths(reference):
    rng = np.random.default_rng(1)
    texts = [_random_text(rng, n, skew=True) for n in (0, 1, 2, 3, 7, 50, 100, 233)]
    df = ft.extract_features(texts, reference, bigrams=True)
    for i, text in enumerate(texts):
        expected = _naive(text, reference)
        for name in ft.SCALAR:
            assert df[name].iloc[i] == pytest.approx(expected[name], abs=1e-12), (name, len(text))
        assert np.allclose(df[ft.UNIGRAM].iloc[i], expected["freqs"])
        assert np.allclose(df[ft.SORTED].iloc[i], np.sort(expected["freqs"])[::-1])
        assert np.allclose(df[ft.BIGRAM].iloc[i], expected["bigram_freqs"])


def test_chunking_does_not_change_results(reference):
    rng = np.random.default_rng(2)
    texts = [_random_text(rng, int(n)) for n in rng.integers(0, 60, 25)]
    small = ft.extract_features(texts, reference, bigrams=True, chunk_size=3)
    large = ft.extract_features(texts, reference, bigrams=True, chunk_size=1000)
    # Equal up to float rounding (NumPy may sum in a different order per layout).
    assert list(small.columns) == list(large.columns)
    np.testing.assert_allclose(small.to_numpy(), large.to_numpy(), rtol=0, atol=1e-12)


def test_columns_and_groups(reference):
    df = ft.extract_features(["HELLO"], reference)
    assert list(df.columns) == ft.SCALAR + ft.UNIGRAM + ft.SORTED
    grouped = [c for cols in ft.FEATURE_GROUPS.values() for c in cols]
    assert sorted(grouped) == sorted(ft.SCALAR + ft.UNIGRAM + ft.SORTED + ft.BIGRAM)
    assert ft.extract_features([], reference).shape == (0, len(df.columns))


def test_caesar_shift_direction_and_recovery():
    rng = np.random.default_rng(3)
    text = _random_text(rng, 2000, skew=True)
    reference = ft.english_reference([text])
    for k in (1, 7, 25):
        chi2 = ft.caesar_chi2(ft.letter_frequencies([cl.caesar_encrypt(text, k)]), reference)
        assert chi2.argmin(axis=1)[0] == k
        assert chi2[0, k] == pytest.approx(0.0, abs=1e-12)


def test_invariances(reference):
    rng = np.random.default_rng(4)
    pt = _random_text(rng, 300, skew=True)
    columnar = cl.columnar_encrypt(pt, cl.random_columnar_key(rng))
    caesar = cl.caesar_encrypt(pt, 11)
    subst = cl.substitution_encrypt(pt, cl.random_substitution_key(rng))
    df = ft.extract_features([pt, columnar, caesar, subst], reference)
    unigram_cols = ["ioc", "chi2_english", "chi2_best_shift"] + ft.UNIGRAM + ft.SORTED
    assert np.allclose(df.loc[0, unigram_cols], df.loc[1, unigram_cols])  # transposition
    for row in (2, 3):  # Caesar and substitution only relabel letters
        assert np.allclose(df.loc[0, ["ioc", "ioc_bigram", "double_rate"] + ft.SORTED],
                           df.loc[row, ["ioc", "ioc_bigram", "double_rate"] + ft.SORTED])
    assert df.loc[2, "chi2_best_shift"] == pytest.approx(df.loc[0, "chi2_english"])


def test_english_reference_sums_to_one_and_rejects_missing_letters():
    ref = ft.english_reference({1: cl.ALPHABET * 3, 2: "E" * 10})
    assert ref.sum() == pytest.approx(1.0) and ref[4] > ref[0]
    with pytest.raises(ValueError):
        ft.english_reference(["ABC"])


def test_rejects_non_letters(reference):
    with pytest.raises(ValueError):
        ft.extract_features(["Hello"], reference)
