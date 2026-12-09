"""Tests for Day 03: NTT."""

import os
import random
import unittest

from he_core.poly import poly_mul_schoolbook

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay03(unittest.TestCase):
    def test_primitive_root_and_roundtrip(self) -> None:
        n, q = 32, 7681
        psi = impl.find_primitive_2n_root(n, q)
        self.assertEqual(pow(psi, n, q), q - 1)
        self.assertEqual(pow(psi, 2 * n, q), 1)

        rng = random.Random(10)
        p = [rng.randrange(q) for _ in range(n)]
        evals = impl.ntt_forward(p, q, psi)
        rec = impl.ntt_inverse(evals, q, psi)
        self.assertEqual(rec, p)

    def test_ntt_mul_matches_schoolbook(self) -> None:
        for n, q in [(16, 257), (32, 12289), (64, 1049089)]:
            psi = impl.find_primitive_2n_root(n, q)
            rng = random.Random(n + q)
            a = [rng.randrange(q) for _ in range(n)]
            b = [rng.randrange(q) for _ in range(n)]
            got = impl.ntt_mul(a, b, q, psi)
            exp = poly_mul_schoolbook(a, b, q)
            self.assertEqual(got, exp)


if __name__ == "__main__":
    unittest.main()
