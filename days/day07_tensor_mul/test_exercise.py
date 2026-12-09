"""Tests for Day 07: Ciphertext Tensoring."""

import os
import random
import unittest

from he_core.math_utils import sample_ternary
from he_core.poly import poly_mul_schoolbook

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay07(unittest.TestCase):
    def test_tensor_mul_and_deg2_decrypt(self) -> None:
        rng = random.Random(33)
        n, q, t = 16, 1049089, 17
        sk = sample_ternary(n, rng=rng)
        m1 = [rng.randrange(t) for _ in range(n)]
        m2 = [rng.randrange(t) for _ in range(n)]
        ct1 = impl.lsb_encrypt(m1, sk, q, t, rng=rng)
        ct2 = impl.lsb_encrypt(m2, sk, q, t, rng=rng)
        deg2 = impl.tensor_mul(ct1, ct2, q)
        got = impl.decrypt_deg2(deg2, sk, q, t)
        exp = poly_mul_schoolbook(m1, m2, t)
        self.assertEqual(got, exp)
        self.assertLess(impl.deg2_noise_norm(deg2, sk, q), q // 2)


if __name__ == "__main__":
    unittest.main()
