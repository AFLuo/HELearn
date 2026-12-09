"""Tests for Day 08: Gadget Decomposition & Relinearization."""

import os
import random
import unittest

from he_core.math_utils import centered_mod, rounded_div, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook, poly_sub
from he_core.rlwe import rlwe_encrypt_sk

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay08(unittest.TestCase):
    def test_balanced_digit_decompose(self) -> None:
        rng = random.Random(5)
        n, q, base = 16, 1049089, 16
        p = sample_uniform(n, q, rng=rng)
        digits = impl.balanced_digit_decompose(p, base, q)
        for d in digits:
            self.assertTrue(all(abs(x) <= base // 2 for x in d))
        reconstructed = [0] * n
        power = 1
        for d in digits:
            for j in range(n):
                reconstructed[j] = (reconstructed[j] + d[j] * power) % q
            power = (power * base) % q
        self.assertEqual(reconstructed, p)

    def test_relinearize(self) -> None:
        rng = random.Random(11)
        n, q, t = 16, 1073748737, 17
        sk = sample_ternary(n, rng=rng)
        s2 = poly_mul_schoolbook(sk, sk, q)
        rlk = impl.key_switch_keygen(s2, sk, q, base=16, rng=rng)

        delta = q // t
        m1 = [rng.randrange(t) for _ in range(n)]
        m2 = [rng.randrange(t) for _ in range(n)]
        ct1 = rlwe_encrypt_sk([(delta * x) % q for x in m1], sk, q, rng=rng)
        ct2 = rlwe_encrypt_sk([(delta * x) % q for x in m2], sk, q, rng=rng)

        # Degree-2 tensor product (without BFV t/q scaling; just testing d0 + d1*s + d2*s^2 -> c0' + c1'*s)
        d0 = poly_mul_schoolbook(ct1.c0, ct2.c0, q)
        d1 = poly_add(poly_mul_schoolbook(ct1.c0, ct2.c1, q), poly_mul_schoolbook(ct1.c1, ct2.c0, q), q)
        d2 = poly_mul_schoolbook(ct1.c1, ct2.c1, q)
        c0, c1 = impl.relinearize((d0, d1, d2), rlk, q)

        deg2_phase = poly_add(d0, poly_add(poly_mul_schoolbook(d1, sk, q), poly_mul_schoolbook(d2, s2, q), q), q)
        lin_phase = poly_add(c0, poly_mul_schoolbook(c1, sk, q), q)
        diff = poly_sub(lin_phase, deg2_phase, q)
        self.assertLess(poly_inf_norm(diff, q), 2000)


if __name__ == "__main__":
    unittest.main()
