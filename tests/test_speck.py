import numpy as np

from aicrypt import speck


def test_published_test_vector():
    assert speck.check_test_vector()


def test_decrypt_inverts_encrypt_vectorised():
    rng = np.random.default_rng(0)
    n = 1000
    key = tuple(rng.integers(0, 1 << 16, (4, n), dtype=np.uint16))
    pt = tuple(rng.integers(0, 1 << 16, (2, n), dtype=np.uint16))
    ks = speck.expand_key(key, speck.FULL_ROUNDS)
    back = speck.decrypt(speck.encrypt(pt, ks), ks)
    assert all(np.array_equal(a, b) for a, b in zip(back, pt))


def test_make_train_data_shapes_and_determinism():
    X1, y1 = speck.make_train_data(500, 5, np.random.default_rng(1))
    X2, y2 = speck.make_train_data(500, 5, np.random.default_rng(1))
    assert X1.shape == (500, 64) and y1.shape == (500,)
    assert np.array_equal(X1, X2) and np.array_equal(y1, y2)
