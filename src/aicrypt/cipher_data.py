"""Labelled ciphertexts for demo 1: random plaintext windows, random keys, four ciphers.

`make_dataset` draws exactly `n_per_class` samples per cipher at one ciphertext
length. Each sample has its own window of plaintext and its own key. Windows are
uniform over every position in every book (a book is picked in proportion to its
number of possible windows), and never straddle two books. Within a split,
windows may overlap; train and test never share text because the split is by book
(see `corpus.BOOKS`).
"""

import numpy as np
import pandas as pd

from .classical import CIPHERS

COLUMNS = ["cipher", "length", "ciphertext", "key", "book", "offset"]


def key_to_str(cipher: str, key) -> str:
    """CSV-safe key: Caesar shift "3", Vigenere word, substitution alphabet, columnar "4-2-1-3-5-0"."""
    if cipher == "columnar":
        return "-".join(str(i) for i in key)
    return str(key)


def key_from_str(cipher: str, text: str):
    """Inverse of `key_to_str`."""
    if cipher == "caesar":
        return int(text)
    if cipher == "columnar":
        return tuple(int(i) for i in text.split("-"))
    return text


def make_dataset(
    books: dict[int, str],
    length: int,
    n_per_class: int,
    rng: np.random.Generator,
    ciphers=tuple(CIPHERS),
) -> pd.DataFrame:
    """One DataFrame of `n_per_class * len(ciphers)` rows, shuffled.

    Columns: cipher (the label), length, ciphertext, key (see `key_to_str`), book
    (Gutenberg id) and offset, so that `books[book][offset:offset + length]` is
    the plaintext. All randomness comes from `rng`.
    """
    ids = list(books)
    windows = np.array([len(books[i]) - length + 1 for i in ids], dtype=np.int64)
    if length < 1 or (windows < 1).any():
        raise ValueError(f"every book must hold at least {length} letters (and length >= 1)")
    unknown = set(ciphers) - set(CIPHERS)
    if unknown:
        raise ValueError(f"unknown ciphers: {sorted(unknown)}")
    p = windows / windows.sum()

    rows = []
    for name in ciphers:
        encrypt, _, random_key = CIPHERS[name]
        book_idx = rng.choice(len(ids), size=n_per_class, p=p)
        offsets = rng.integers(0, windows[book_idx])
        for b, offset in zip(book_idx, offsets):
            book, offset = ids[b], int(offset)
            key = random_key(rng)
            plaintext = books[book][offset : offset + length]
            rows.append((name, length, encrypt(plaintext, key), key_to_str(name, key), book, offset))

    order = rng.permutation(len(rows))
    return pd.DataFrame([rows[i] for i in order], columns=COLUMNS)
