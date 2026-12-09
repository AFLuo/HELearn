"""Tests for Day 29: Hoisted BSGS Matrix-Vector Multiply."""

import os
import unittest

import numpy as np

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay29(unittest.TestCase):
    def test_bsgs_hoisted_matvec_accuracy_and_savings(self) -> None:
        # Use n=32 (slots d=16) so naive uses 15 decompositions/rotations,
        # while BSGS (B=4, G=4) uses only 4 decompositions and 6 rotations!
        primes = [1073748737, 16777729, 16778497]
        ckks = CKKSScheme(n=32, primes=primes, scale=float(1 << 24), base=256, seed=29)
        sk, pk, _ = ckks.keygen()
        d = ckks.slots  # 16
        B = 4
        needed_steps = set(range(1, B)) | {g * B for g in range(1, d // B)}
        rot_keys = {step: ckks.gen_rot_keys(sk, step) for step in needed_steps}

        rng = np.random.default_rng(29)
        M = rng.normal(0.0, 0.5, size=(d, d))
        v = rng.normal(0.0, 1.0, size=(d,))

        ct_v = ckks.encrypt(v.tolist(), pk)
        ct_res, stats = impl.bsgs_hoisted_matvec(M, ct_v, ckks, rot_keys, B=B)

        got = np.array([val.real for val in ckks.decrypt(ct_res, sk)])
        exp = M @ v
        self.assertLess(np.max(np.abs(got - exp)), 1e-2)
        self.assertEqual(stats["decompositions"], 4)  # 1 hoisted + 3 giant (vs 15 naive!)
        self.assertEqual(stats["rotations"], 6)       # 3 baby + 3 giant (vs 15 naive!)


if __name__ == "__main__":
    unittest.main()
