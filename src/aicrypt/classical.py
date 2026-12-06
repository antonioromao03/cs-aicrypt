"""Four classical ciphers and their random keys, for demo 1 (cipher-type classifier).

Every cipher works on letters only: text is first reduced to uppercase A-Z by
`normalize`, and every cipher has the same `encrypt(text, key)` /
`decrypt(text, key)` shape. Random keys come from a NumPy Generator passed in by
the caller, so data generation is reproducible from the notebook's seed.

Conventions (the tests in `tests/test_classical.py` pin each one down):

- Caesar: key is a shift k, c = (p + k) mod 26.
- Vigenere: key is a word; letter i is shifted by key[i mod len(key)] (A = 0).
- Substitution: key is a 26-letter cipher alphabet; plain A..Z maps to key[0..25].
- Columnar transposition: irregular (no padding), so the ciphertext is exactly as
  long as the plaintext. The plaintext is written row by row under the key; the
  columns are read top to bottom in key order. The key is a column-order
  permutation: `order[j]` is the column read j-th. `keyword_to_order` converts a
  keyword such as "ZEBRAS", breaking ties between repeated letters left to right.
"""

import string

import numpy as np

ALPHABET = string.ascii_uppercase
_A = ord("A")


def normalize(text: str) -> str:
    """Uppercase and keep only the letters A-Z (drops spaces, punctuation, digits, accents)."""
    return "".join(ch for ch in text.upper() if "A" <= ch <= "Z")


def _check(text: str) -> None:
    if not all("A" <= ch <= "Z" for ch in text):
        raise ValueError("text must contain only A-Z; call normalize() first")


def _to_ints(text: str) -> np.ndarray:
    return np.frombuffer(text.encode("ascii"), dtype=np.uint8).astype(np.int64) - _A


def _to_text(values: np.ndarray) -> str:
    return (np.asarray(values) % 26 + _A).astype(np.uint8).tobytes().decode("ascii")


# --- Caesar -------------------------------------------------------------------


def caesar_encrypt(text: str, shift: int) -> str:
    return vigenere_encrypt(text, ALPHABET[shift % 26])


def caesar_decrypt(text: str, shift: int) -> str:
    return caesar_encrypt(text, -shift)


def random_caesar_key(rng: np.random.Generator) -> int:
    """A shift in 1..25 (0 would leave the plaintext unchanged)."""
    return int(rng.integers(1, 26))


# --- Vigenere -----------------------------------------------------------------


def _vigenere(text: str, key: str, sign: int) -> str:
    _check(text)
    _check(key)
    if not key:
        raise ValueError("key must not be empty")
    if not text:
        return ""
    k = np.resize(_to_ints(key), len(text))
    return _to_text(_to_ints(text) + sign * k)


def vigenere_encrypt(text: str, key: str) -> str:
    return _vigenere(text, key, +1)


def vigenere_decrypt(text: str, key: str) -> str:
    return _vigenere(text, key, -1)


def random_vigenere_key(rng: np.random.Generator, min_len: int = 3, max_len: int = 10) -> str:
    """A key whose length is uniform in [min_len, max_len] (project spec: 3 to 10).

    Keys of one repeated letter are rejected: they are Caesar ciphers in disguise
    and would be mislabelled samples for the classifier.
    """
    length = int(rng.integers(min_len, max_len + 1))
    while True:
        key = _to_text(rng.integers(0, 26, length))
        if len(set(key)) > 1:
            return key


# --- Monoalphabetic substitution ----------------------------------------------


def _check_alphabet(key: str) -> None:
    if sorted(key) != list(ALPHABET):
        raise ValueError("key must be a permutation of the 26 letters A-Z")


def substitution_encrypt(text: str, key: str) -> str:
    _check(text)
    _check_alphabet(key)
    return text.translate(str.maketrans(ALPHABET, key))


def substitution_decrypt(text: str, key: str) -> str:
    _check(text)
    _check_alphabet(key)
    return text.translate(str.maketrans(key, ALPHABET))


def random_substitution_key(rng: np.random.Generator) -> str:
    """A uniformly random cipher alphabet (a permutation of A-Z)."""
    return _to_text(rng.permutation(26))


# --- Columnar transposition ---------------------------------------------------


def keyword_to_order(keyword: str) -> tuple[int, ...]:
    """Column read order for a keyword: alphabetical, ties left to right.

    "ZEBRAS" -> (4, 2, 1, 3, 5, 0): column 4 (A) is read first, column 0 (Z) last.
    """
    keyword = normalize(keyword)
    return tuple(int(i) for i in np.argsort(list(keyword), kind="stable"))


def _check_order(order) -> tuple[int, ...]:
    order = tuple(int(i) for i in order)
    if sorted(order) != list(range(len(order))) or not order:
        raise ValueError("order must be a non-empty permutation of 0..n-1")
    return order


def columnar_encrypt(text: str, order) -> str:
    _check(text)
    order = _check_order(order)
    n = len(order)
    return "".join(text[col::n] for col in order)


def columnar_decrypt(text: str, order) -> str:
    _check(text)
    order = _check_order(order)
    n, length = len(order), len(text)
    full_rows, extra = divmod(length, n)
    # Columns 0..extra-1 have one more letter than the rest (irregular grid).
    columns = [""] * n
    pos = 0
    for col in order:
        height = full_rows + (1 if col < extra else 0)
        columns[col] = text[pos : pos + height]
        pos += height
    out = [""] * length
    for col, letters in enumerate(columns):
        out[col::n] = letters
    return "".join(out)


def random_columnar_key(rng: np.random.Generator, min_len: int = 3, max_len: int = 10) -> tuple[int, ...]:
    """A column order whose length is uniform in [min_len, max_len].

    The 3-to-10 range is my choice (mirroring the Vigenere spec); the project
    notes do not fix it. The identity order is rejected, since it would leave
    the plaintext unchanged.
    """
    length = int(rng.integers(min_len, max_len + 1))
    while True:
        order = tuple(int(i) for i in rng.permutation(length))
        if order != tuple(range(length)):
            return order


# --- Uniform access for data generation ---------------------------------------

CIPHERS = {
    "caesar": (caesar_encrypt, caesar_decrypt, random_caesar_key),
    "vigenere": (vigenere_encrypt, vigenere_decrypt, random_vigenere_key),
    "substitution": (substitution_encrypt, substitution_decrypt, random_substitution_key),
    "columnar": (columnar_encrypt, columnar_decrypt, random_columnar_key),
}
"""name -> (encrypt, decrypt, random_key); the classifier's labels are these names."""
