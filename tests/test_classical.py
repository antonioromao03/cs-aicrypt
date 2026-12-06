"""Checks for the classical ciphers of demo 1.

Published vectors are the worked examples on English Wikipedia, at these revisions:
- Caesar:        https://en.wikipedia.org/w/index.php?title=Caesar_cipher&oldid=1388276066
- Vigenere:      https://en.wikipedia.org/w/index.php?title=Vigen%C3%A8re_cipher&oldid=1386993516
- Substitution:  https://en.wikipedia.org/w/index.php?title=Substitution_cipher&oldid=1376556082
- Transposition: https://en.wikipedia.org/w/index.php?title=Transposition_cipher&oldid=1385307730
"""

import numpy as np
import pytest

from aicrypt import classical as cl

DEMO_LENGTHS = (50, 100, 200, 500)


# --- Published vectors ----------------------------------------------------------


def test_caesar_published_vector():
    # The page's example is a left shift of 3, i.e. a right shift of 23.
    pt = cl.normalize("THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG")
    ct = cl.normalize("QEB NRFZH YOLTK CLU GRJMP LSBO QEB IXWV ALD")
    assert cl.caesar_encrypt(pt, 23) == ct
    assert cl.caesar_encrypt(pt, -3) == ct
    assert cl.caesar_decrypt(ct, 23) == pt


@pytest.mark.parametrize(
    "pt, key, ct",
    [
        ("HELLOWORLD", "KEY", "RIJVSUYVJN"),
        ("ATTACKATDAWN", "IOZQGH", "IHSQIRIHCQCU"),
    ],
)
def test_vigenere_published_vectors(pt, key, ct):
    assert cl.vigenere_encrypt(pt, key) == ct
    assert cl.vigenere_decrypt(ct, key) == pt


def test_substitution_published_vector():
    key = "ZEBRASCDFGHIJKLMNOPQTUVWXY"  # from the keyword ZEBRAS
    pt = cl.normalize("flee at once. we are discovered!")
    ct = cl.normalize("SIAA ZQ LKBA. VA ZOA RFPBLUAOAR!")
    assert cl.substitution_encrypt(pt, key) == ct
    assert cl.substitution_decrypt(ct, key) == pt


def test_keyword_to_order():
    # The page numbers the ZEBRAS columns 6 3 2 4 1 5 (rank of each column).
    order = cl.keyword_to_order("ZEBRAS")
    ranks = [order.index(col) + 1 for col in range(6)]
    assert ranks == [6, 3, 2, 4, 1, 5]
    # Repeated letters: ties broken left to right.
    assert cl.keyword_to_order("BAA") == (1, 2, 0)


def test_columnar_published_vector_irregular():
    order = cl.keyword_to_order("ZEBRAS")
    pt = cl.normalize("WE ARE DISCOVERED. FLEE AT ONCE.")
    ct = cl.normalize("EVLNA CDTES EAROF ODEEC WIREE")
    assert cl.columnar_encrypt(pt, order) == ct
    assert cl.columnar_decrypt(ct, order) == pt


def test_columnar_published_vector_regular():
    # The regular variant pads the grid with the nulls QKJEU; with them appended
    # to the plaintext, the irregular algorithm gives the page's ciphertext.
    order = cl.keyword_to_order("ZEBRAS")
    pt = cl.normalize("WE ARE DISCOVERED. FLEE AT ONCE.") + "QKJEU"
    ct = cl.normalize("EVLNE ACDTK ESEAQ ROFOJ DEECU WIREE")
    assert cl.columnar_encrypt(pt, order) == ct
    assert cl.columnar_decrypt(ct, order) == pt


# --- Round trips with random keys -------------------------------------------------


def _random_text(rng, n):
    return "".join(cl.ALPHABET[i] for i in rng.integers(0, 26, n))


@pytest.mark.parametrize("name", sorted(cl.CIPHERS))
@pytest.mark.parametrize("length", (0, 1, 2, 7) + DEMO_LENGTHS)
def test_round_trip_random_keys(name, length):
    encrypt, decrypt, random_key = cl.CIPHERS[name]
    rng = np.random.default_rng(length)
    for _ in range(20):
        key = random_key(rng)
        pt = _random_text(rng, length)
        ct = encrypt(pt, key)
        assert len(ct) == len(pt)
        assert all(ch in cl.ALPHABET for ch in ct)
        assert decrypt(ct, key) == pt


def test_columnar_lengths_not_multiple_of_key_and_shorter_than_key():
    rng = np.random.default_rng(3)
    for key_len in range(2, 11):
        order = tuple(int(i) for i in rng.permutation(key_len))
        for length in range(0, 3 * key_len + 2):
            pt = _random_text(rng, length)
            assert cl.columnar_decrypt(cl.columnar_encrypt(pt, order), order) == pt


# --- Keys ------------------------------------------------------------------------


def test_random_keys_valid_and_not_degenerate():
    rng = np.random.default_rng(4)
    for _ in range(2000):
        shift = cl.random_caesar_key(rng)
        assert 1 <= shift <= 25

        vkey = cl.random_vigenere_key(rng)
        assert 3 <= len(vkey) <= 10 and len(set(vkey)) > 1

        skey = cl.random_substitution_key(rng)
        assert sorted(skey) == list(cl.ALPHABET)

        order = cl.random_columnar_key(rng)
        assert 3 <= len(order) <= 10
        assert sorted(order) == list(range(len(order)))
        assert order != tuple(range(len(order)))


def test_random_keys_deterministic_for_same_seed():
    def draw(seed):
        rng = np.random.default_rng(seed)
        return [random_key(rng) for _, _, random_key in cl.CIPHERS.values() for _ in range(5)]

    assert draw(7) == draw(7)
    assert draw(7) != draw(8)


# --- Input handling -------------------------------------------------------------


def test_normalize():
    assert cl.normalize("Hello, World! 123 é") == "HELLOWORLD"


@pytest.mark.parametrize("name", sorted(cl.CIPHERS))
def test_rejects_unnormalized_text(name):
    encrypt, _, random_key = cl.CIPHERS[name]
    with pytest.raises(ValueError):
        encrypt("Hello world", random_key(np.random.default_rng(0)))


def test_rejects_bad_keys():
    with pytest.raises(ValueError):
        cl.substitution_encrypt("ABC", "ABC")
    with pytest.raises(ValueError):
        cl.columnar_encrypt("ABC", (0, 0, 1))
    with pytest.raises(ValueError):
        cl.vigenere_encrypt("ABC", "")
