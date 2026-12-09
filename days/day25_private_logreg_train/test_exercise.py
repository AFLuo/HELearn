"""Tests for Day 25: Private Logistic Regression Training."""

import os
import unittest

import numpy as np

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay25(unittest.TestCase):
    def test_encrypted_logreg_step(self) -> None:
        # 5 levels needed: dot(1) + sig_deg3(2) + err*x(1) + lr(1) => 6 primes
        primes = [1073748737, 1049089, 1049857, 1051649, 1052417, 1053697, 1054721]
        # Wait: let's ensure all primes == 1 mod 32 for n=16 (actually schoolbook works for any primes!)
        ckks = CKKSScheme(n=16, primes=primes, seed=25)
        sk, pk, rlk = ckks.keygen()
        rot_keys = {}
        step = 1
        while step < ckks.slots:
            rot_keys[step] = ckks.gen_rot_keys(sk, step)
            step *= 2

        d = ckks.slots  # 8
        w = np.array([0.1, -0.2, 0.05, 0.15, -0.1, 0.2, 0.0, -0.05])
        X = [
            np.array([0.4, 0.2, -0.1, 0.3, 0.2, -0.2, 0.1, 0.5]),
            np.array([-0.3, 0.5, 0.2, -0.4, 0.1, 0.3, -0.2, 0.1]),
        ]
        Y = [1.0, 0.0]
        lr = 0.5

        ct_w = ckks.encrypt(w.tolist(), pk)
        batch_ct_x = [ckks.encrypt(x.tolist(), pk) for x in X]
        batch_ct_y = [ckks.encrypt([y] * d, pk) for y in Y]

        ct_w_new = impl.encrypted_logreg_step(ct_w, batch_ct_x, batch_ct_y, lr, ckks, rlk, rot_keys)
        got_w = np.array([v.real for v in ckks.decrypt(ct_w_new, sk)])

        # Plaintext reference
        grad = np.zeros(d)
        for x, y in zip(X, Y):
            z = float(np.dot(w, x))
            y_hat = 0.5 + 0.25 * z - (z**3) / 48.0
            grad += (y_hat - y) * x
        exp_w = w - (lr / len(X)) * grad
        self.assertLess(np.max(np.abs(got_w - exp_w)), 1e-2)


if __name__ == "__main__":
    unittest.main()
