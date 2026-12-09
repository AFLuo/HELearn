"""Tests for Day 01: Paillier."""

import os
import random
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay01(unittest.TestCase):
    def setUp(self) -> None:
        self.pk, self.sk = impl.paillier_keygen(1009, 1013)
        self.rng = random.Random(123)

    def test_encrypt_decrypt(self) -> None:
        for m in [0, 1, 42, 12345, self.pk.n - 1]:
            c = impl.paillier_encrypt(m, self.pk, self.rng)
            self.assertEqual(impl.paillier_decrypt(c, self.pk, self.sk), m)

    def test_homomorphic_add_and_scalar(self) -> None:
        c1 = impl.paillier_encrypt(150, self.pk, self.rng)
        c2 = impl.paillier_encrypt(275, self.pk, self.rng)
        c_sum = impl.paillier_add(c1, c2, self.pk)
        self.assertEqual(impl.paillier_decrypt(c_sum, self.pk, self.sk), 425)

        c_scaled = impl.paillier_scalar_mul(c1, 7, self.pk)
        self.assertEqual(impl.paillier_decrypt(c_scaled, self.pk, self.sk), 1050)

    def test_rerandomize(self) -> None:
        c = impl.paillier_encrypt(99, self.pk, self.rng)
        c_rerand = impl.paillier_rerandomize(c, self.pk, self.rng)
        self.assertNotEqual(c, c_rerand)
        self.assertEqual(impl.paillier_decrypt(c_rerand, self.pk, self.sk), 99)

    def test_weighted_tally(self) -> None:
        vals = [12, 30, 5, 18]
        weights = [3, 2, 10, 1]
        cts = [impl.paillier_encrypt(v, self.pk, self.rng) for v in vals]
        agg = impl.encrypted_weighted_tally(cts, weights, self.pk)
        expected = sum(v * w for v, w in zip(vals, weights)) % self.pk.n
        self.assertEqual(impl.paillier_decrypt(agg, self.pk, self.sk), expected)


if __name__ == "__main__":
    unittest.main()
