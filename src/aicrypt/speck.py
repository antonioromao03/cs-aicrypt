"""Vectorised Speck32/64 (Beaulieu et al., 2013) and Gohr-style training data.

Written for demo 2 after the structure of A. Gohr's speck.py
(https://github.com/agohr/deep_speck, CRYPTO 2019). Words are 16-bit, rotation
constants alpha = 7 and beta = 2, 22 rounds in the full cipher. All functions
accept NumPy uint16 arrays, so many encryptions run at once.
"""

import numpy as np

WORD_SIZE = 16
ALPHA, BETA = 7, 2
MASK = 0xFFFF
FULL_ROUNDS = 22
GOHR_DIFF = (0x0040, 0x0000)


def _rol(x, k):
    return ((x << k) & MASK) | (x >> (WORD_SIZE - k))


def _ror(x, k):
    return (x >> k) | ((x << (WORD_SIZE - k)) & MASK)


def enc_one_round(p, k):
    x, y = p
    x = _ror(x, ALPHA)
    x = (x + y) & MASK
    x = x ^ k
    y = _rol(y, BETA)
    y = y ^ x
    return x, y


def dec_one_round(c, k):
    x, y = c
    y = y ^ x
    y = _ror(y, BETA)
    x = x ^ k
    x = (x - y) & MASK
    x = _rol(x, ALPHA)
    return x, y


def expand_key(k, n_rounds):
    """k = (l2, l1, l0, k0) as four words (scalars or arrays), most significant first."""
    ks = [None] * n_rounds
    ks[0] = k[-1]
    l = list(reversed(k[:-1]))
    for i in range(n_rounds - 1):
        l[i % 3], ks[i + 1] = enc_one_round((l[i % 3], ks[i]), i)
    return ks


def encrypt(p, ks):
    x, y = p
    for k in ks:
        x, y = enc_one_round((x, y), k)
    return x, y


def decrypt(c, ks):
    x, y = c
    for k in reversed(ks):
        x, y = dec_one_round((x, y), k)
    return x, y


def check_test_vector() -> bool:
    """Published Speck32/64 test vector (key 1918 1110 0908 0100, pt 6574 694c)."""
    ks = expand_key((0x1918, 0x1110, 0x0908, 0x0100), FULL_ROUNDS)
    return encrypt((0x6574, 0x694C), ks) == (0xA868, 0x42F2)


def to_bits(words):
    """Stack 16-bit word arrays into a (n, 16 * len(words)) 0/1 array, MSB first."""
    words = [np.asarray(w, dtype=np.uint16) for w in words]
    shifts = np.arange(WORD_SIZE - 1, -1, -1, dtype=np.uint16)
    bits = [((w[:, None] >> shifts) & 1) for w in words]
    return np.concatenate(bits, axis=1).astype(np.uint8)


def make_train_data(n, n_rounds, rng: np.random.Generator, diff=GOHR_DIFF):
    """Real-or-random ciphertext pairs as in Gohr (2019).

    Label 1: the plaintext pair has input difference `diff`. Label 0: the second
    plaintext is random. Returns X of shape (n, 64) with bits (c0l, c0r, c1l, c1r)
    and y of shape (n,).
    """
    y = rng.integers(0, 2, n, dtype=np.uint8)
    keys = rng.integers(0, 1 << 16, (4, n), dtype=np.uint16)
    p0l = rng.integers(0, 1 << 16, n, dtype=np.uint16)
    p0r = rng.integers(0, 1 << 16, n, dtype=np.uint16)
    p1l = p0l ^ np.uint16(diff[0])
    p1r = p0r ^ np.uint16(diff[1])
    n_rand = int(np.sum(y == 0))
    p1l[y == 0] = rng.integers(0, 1 << 16, n_rand, dtype=np.uint16)
    p1r[y == 0] = rng.integers(0, 1 << 16, n_rand, dtype=np.uint16)
    ks = expand_key(tuple(keys), n_rounds)
    c0l, c0r = encrypt((p0l, p0r), ks)
    c1l, c1r = encrypt((p1l, p1r), ks)
    return to_bits([c0l, c0r, c1l, c1r]), y
