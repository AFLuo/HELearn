"""Tests for Day 21: CKKS Bootstrapping Core Components."""

import os
import unittest

import numpy as np

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay21(unittest.TestCase):
    def test_chebyshev_eval_mod_strips_integer_wrap(self) -> None:
        k_bound = 2
        coeffs = impl.fit_chebyshev_sin_mod(k_bound=k_bound, degree=25)
        bound = k_bound + 0.1
        for K in [-2, -1, 0, 1, 2]:
            for eps in [-0.02, 0.0, 0.025]:
                approx = impl.eval_chebyshev_mod(K + eps, coeffs, bound)
                self.assertAlmostEqual(approx, eps, delta=1e-3)

    def test_ckks_linear_transform_roundtrip(self) -> None:
        ckks = CKKSScheme(n=8, seed=21)
        sk, pk, _ = ckks.keygen()
        rot_keys = {k: ckks.gen_rot_keys(sk, k) for k in range(1, ckks.slots)}

        H = np.array(
            [
                [0.5, 0.5, 0.5, 0.5],
                [0.5, -0.5, 0.5, -0.5],
                [0.5, 0.5, -0.5, -0.5],
                [0.5, -0.5, -0.5, 0.5],
            ]
        )
        x = [1.0, 2.0, -1.5, 0.5]
        ct_x = ckks.encrypt(x, pk)
        ct_y = impl.ckks_linear_transform(H, ct_x, ckks, rot_keys)
        ct_back = impl.ckks_linear_transform(H.T, ct_y, ckks, rot_keys)

        dec_back = [v.real for v in ckks.decrypt(ct_back, sk)]
        for got, exp in zip(dec_back, x):
            self.assertAlmostEqual(got, exp, delta=1e-2)


if __name__ == "__main__":
    unittest.main()
