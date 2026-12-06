"""Checks for the demo-1 corpus loader and ciphertext generator (offline: no downloads)."""

import numpy as np
import pytest

from aicrypt import cipher_data as cd
from aicrypt import classical as cl
from aicrypt import corpus

FAKE_GUTENBERG = """﻿The Project Gutenberg eBook of A Test Book
Licence header that must go.
*** START OF THE PROJECT GUTENBERG EBOOK A TEST BOOK ***

[Illustration:

  "A caption"

[_Copyright 1894 by Someone._]
]

Chapter I. It was a café, naïve and calm.

[Illustration: another caption]
The end.

*** END OF THE PROJECT GUTENBERG EBOOK A TEST BOOK ***
Licence footer that must go too.
"""


def _random_book(rng, n):
    return "".join(cl.ALPHABET[i] for i in rng.integers(0, 26, n))


@pytest.fixture
def books():
    rng = np.random.default_rng(11)
    return {1: _random_book(rng, 3000), 2: _random_book(rng, 800), 3: _random_book(rng, 120)}


# --- Corpus ------------------------------------------------------------------------


def test_strip_gutenberg_and_clean():
    text = corpus.clean_text(corpus.strip_gutenberg(FAKE_GUTENBERG))
    assert text == "CHAPTERIITWASACAFENAIVEANDCALMTHEEND"


def test_strip_gutenberg_requires_markers():
    with pytest.raises(ValueError):
        corpus.strip_gutenberg("no markers here")


def test_load_book_from_cached_file(tmp_path):
    (tmp_path / "pg999.txt").write_text(FAKE_GUTENBERG, encoding="utf-8")
    assert corpus.load_book(999, raw_dir=tmp_path) == "CHAPTERIITWASACAFENAIVEANDCALMTHEEND"


def test_splits_are_disjoint():
    train = {i for i, b in corpus.BOOKS.items() if b["split"] == "train"}
    test = {i for i, b in corpus.BOOKS.items() if b["split"] == "test"}
    assert train and test and not train & test
    assert train | test == set(corpus.BOOKS)


# --- Generator ---------------------------------------------------------------------


@pytest.mark.parametrize("length", (50, 100))
def test_every_row_decrypts_to_its_plaintext(books, length):
    df = cd.make_dataset(books, length, 40, np.random.default_rng(1))
    for row in df.itertuples():
        _, decrypt, _ = cl.CIPHERS[row.cipher]
        key = cd.key_from_str(row.cipher, row.key)
        assert decrypt(row.ciphertext, key) == books[row.book][row.offset : row.offset + length]


def test_balanced_classes_exact_lengths_and_columns(books):
    df = cd.make_dataset(books, 100, 25, np.random.default_rng(2))
    assert list(df.columns) == cd.COLUMNS
    assert df["cipher"].value_counts().to_dict() == {name: 25 for name in cl.CIPHERS}
    assert (df["ciphertext"].str.len() == 100).all() and (df["length"] == 100).all()
    assert (df["offset"] + 100 <= df["book"].map(lambda b: len(books[b]))).all()
    assert df["cipher"].iloc[:20].nunique() > 1  # shuffled, not grouped by cipher


def test_same_seed_same_dataset(books):
    a = cd.make_dataset(books, 50, 30, np.random.default_rng(5))
    b = cd.make_dataset(books, 50, 30, np.random.default_rng(5))
    c = cd.make_dataset(books, 50, 30, np.random.default_rng(6))
    assert a.equals(b)
    assert not a.equals(c)


def test_books_sampled_in_proportion_to_windows(books):
    df = cd.make_dataset(books, 100, 2000, np.random.default_rng(3))
    windows = {b: len(t) - 100 + 1 for b, t in books.items()}
    total = sum(windows.values())
    shares = df["book"].value_counts(normalize=True)
    for b, w in windows.items():
        assert shares.get(b, 0) == pytest.approx(w / total, abs=0.02)


def test_subset_of_ciphers(books):
    df = cd.make_dataset(books, 50, 10, np.random.default_rng(4), ciphers=("vigenere",))
    assert set(df["cipher"]) == {"vigenere"} and len(df) == 10


def test_rejects_length_longer_than_a_book(books):
    with pytest.raises(ValueError):
        cd.make_dataset(books, 200, 5, np.random.default_rng(0))  # book 3 has 120 letters
    with pytest.raises(ValueError):
        cd.make_dataset(books, 50, 5, np.random.default_rng(0), ciphers=("enigma",))


@pytest.mark.parametrize("name", sorted(cl.CIPHERS))
def test_key_string_round_trip(name):
    rng = np.random.default_rng(9)
    for _ in range(50):
        key = cl.CIPHERS[name][2](rng)
        assert cd.key_from_str(name, cd.key_to_str(name, key)) == key
