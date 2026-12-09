"""Tests for Day 23: BSGS Polynomial Eval & Newton-Raphson Division."""

import os
import unittest

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay23(unittest.TestCase):
    def test_bsgs_degree_5_poly(self) -> None:
        # Depth needed: baby B=2 (x^2 takes 1), giant x^4 takes 1, block*giant takes 1, ct-pt takes 1 => 4-5 levels
        primes = [1073748737, 1049089, 1049857, 1051649, 1052417, 1053697]
        ckks = CKKSScheme(n=16, primes=primes, seed=23)
        sk, pk, rlk = ckks.keygen()
        xs = [-1.0, -0.5, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25]
        coeffs = [1.0, -0.5, 0.25, 0.1, -0.05, 0.02]  # degree 5
        ct_x = ckks.encrypt(xs, pk)
        ct_res = impl.bsgs_poly_eval_ckks(ct_x, coeffs, ckks, rlk)
        dec = [v.real for v in ckks.decrypt(ct_res, sk)]
        for x, got in zip(xs, dec):
            exp = sum(c * (x**k) for k, c in enumerate(coeffs))
            self.assertAlmostEqual(got, exp, delta=1e-2)

    def test_encrypted_reciprocal(self) -> None:
        # 1st iter uses 1 level; iters 2 & 3 use 3 levels each (mul, mul_plain, mul) => 8 primes
        primes = [1073748737, 1049089, 1049857, 1051649, 1052417, 1053697, 1054721, 1056769]
        ckks = CKKSScheme(n=16, primes=primes, seed=24)
        sk, pk, rlk = ckks.keygen()
        xs = [0.7, 0.85, 1.0, 1.15, 1.3, 1.4, 0.9, 1.1]
        ct_x = ckks.encrypt(xs, pk)
        ct_inv = impl.encrypted_reciprocal(ct_x, y0=1.0, num_iters=3, ckks=ckks, rlk_dict=rlk)
        dec = [v.real for v in ckks.decrypt(ct_inv, sk)]
        for x, got in zip(xs, dec):
            self.assertAlmostEqual(got, 1.0 / x, delta=1e-2)


if __name__ == "__main__":
    unittest.main()
