"""Tests for Day 06: Ring-LWE."""

import os
import random
import unittest

from he_core.ntt import NTTContext

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay06(unittest.TestCase):
    def test_rlwe_encrypt_decrypt_add(self) -> None:
        rng = random.Random(17)
        n, q, t = 16, 1049089, 17
        ntt = NTTContext(n, q)
        sk, pk = impl.rlwe_keygen(n, q, rng=rng, ntt=ntt)
        m1 = [rng.randrange(t) for _ in range(n)]
        m2 = [rng.randrange(t) for _ in range(n)]
        ct1 = impl.rlwe_encrypt_pk(m1, pk, q, t, rng=rng, ntt=ntt)
        ct2 = impl.rlwe_encrypt_pk(m2, pk, q, t, rng=rng, ntt=ntt)
        self.assertEqual(impl.rlwe_decrypt(ct1, sk, ntt=ntt), m1)
        ct_sum = impl.rlwe_add(ct1, ct2)
        self.assertEqual(impl.rlwe_decrypt(ct_sum, sk, ntt=ntt), [(a + b) % t for a, b in zip(m1, m2)])

    def test_encrypted_inner_product(self) -> None:
        rng = random.Random(21)
        n, q, t = 16, 1049089, 17
        ntt = NTTContext(n, q)
        sk, pk = impl.rlwe_keygen(n, q, rng=rng, ntt=ntt)
        x = [rng.randrange(t) for _ in range(n)]
        w = [rng.randrange(t) for _ in range(n)]
        ct_x = impl.rlwe_encrypt_pk(x, pk, q, t, rng=rng, ntt=ntt)
        ct_dot = impl.encrypted_inner_product(ct_x, w, ntt=ntt)
        dec = impl.rlwe_decrypt(ct_dot, sk, ntt=ntt)
        expected = sum(xi * wi for xi, wi in zip(x, w)) % t
        self.assertEqual(dec[0], expected)


if __name__ == "__main__":
    unittest.main()
