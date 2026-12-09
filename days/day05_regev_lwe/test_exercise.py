"""Tests for Day 05: Regev LWE."""

import os
import random
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay05(unittest.TestCase):
    def test_sk_and_pk_encrypt_decrypt(self) -> None:
        rng = random.Random(42)
        n, q, t = 32, 4096, 8
        sk = impl.lwe_keygen_sk(n, rng)
        pk = impl.lwe_keygen_pk(sk, m_samples=64, q=q, eta=2, rng=rng)

        for m in range(t):
            c_sk = impl.lwe_encrypt_sk(m, sk, q, t, eta=2, rng=rng)
            self.assertEqual(impl.lwe_decrypt(c_sk, sk), m)
            c_pk = impl.lwe_encrypt_pk(m, pk, q, t, rng=rng)
            self.assertEqual(impl.lwe_decrypt(c_pk, sk), m)

    def test_homomorphic_add_and_noise_growth(self) -> None:
        rng = random.Random(9)
        n, q, t = 32, 4096, 8
        sk = impl.lwe_keygen_sk(n, rng)
        cts = [impl.lwe_encrypt_sk(i % t, sk, q, t, eta=2, rng=rng) for i in range(10)]
        acc = cts[0]
        for c in cts[1:]:
            acc = impl.lwe_add(acc, c)
        expected = sum(range(10)) % t
        self.assertEqual(impl.lwe_decrypt(acc, sk), expected)
        self.assertLess(impl.measure_noise(acc, sk, expected), q // (2 * t))


if __name__ == "__main__":
    unittest.main()
