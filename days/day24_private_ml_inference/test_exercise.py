"""Tests for Day 24: Encrypted 2-Layer MLP Inference."""

import os
import unittest

import numpy as np

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay24(unittest.TestCase):
    def test_encrypted_mlp_matches_plaintext(self) -> None:
        primes = [1073748737, 1049089, 1049857, 1051649, 1052417]
        ckks = CKKSScheme(n=16, primes=primes, seed=24)
        sk, pk, rlk = ckks.keygen()
        d = ckks.slots  # 8
        rot_keys = {k: ckks.gen_rot_keys(sk, k) for k in range(1, d)}

        rng = np.random.default_rng(24)
        W1 = rng.normal(0.0, 0.3, size=(d, d))
        b1 = rng.normal(0.0, 0.1, size=(d,))
        W2 = rng.normal(0.0, 0.3, size=(d, d))
        b2 = rng.normal(0.0, 0.1, size=(d,))
        x = rng.normal(0.0, 0.8, size=(d,))

        ct_x = ckks.encrypt(x.tolist(), pk)
        ct_y = impl.encrypted_mlp_forward(W1, b1, W2, b2, ct_x, ckks, rlk, rot_keys)
        got = np.array([v.real for v in ckks.decrypt(ct_y, sk)])

        h_plain = (W1 @ x + b1) ** 2
        exp = W2 @ h_plain + b2
        self.assertLess(np.max(np.abs(got - exp)), 1e-2)


if __name__ == "__main__":
    unittest.main()
