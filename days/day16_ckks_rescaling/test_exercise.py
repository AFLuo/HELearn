"""Tests for Day 16: CKKS Rescaling & Encrypted Sigmoid."""

import os
import unittest

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay16(unittest.TestCase):
    def test_ckks_sigmoid_deg3(self) -> None:
        ckks = CKKSScheme(n=16, seed=16)
        sk, pk, rlk = ckks.keygen()
        xs = [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0]
        ct_x = ckks.encrypt(xs, pk)
        ct_sig = impl.encrypted_sigmoid_deg3(ct_x, ckks, rlk)
        self.assertEqual(ct_sig.level, ckks.max_level - 2)

        dec = [v.real for v in ckks.decrypt(ct_sig, sk)]
        expected = [0.5 + 0.25 * x - (x**3) / 48.0 for x in xs]
        for d, e in zip(dec, expected):
            self.assertAlmostEqual(d, e, delta=1e-2)


if __name__ == "__main__":
    unittest.main()
