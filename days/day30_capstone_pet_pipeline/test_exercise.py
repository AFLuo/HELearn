"""Tests for Day 30 Final Capstone."""

import os
import random
import unittest

import numpy as np

from he_core.ckks import CKKSScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay30Capstone(unittest.TestCase):
    def test_end_to_end_multiparty_scoring_pipeline(self) -> None:
        # 4 levels needed: dot(1) + sig_deg3(2) + avg(1) => 5 primes
        primes = [1073748737, 1049089, 1049857, 1051649, 1052417]
        ckks = CKKSScheme(n=16, primes=primes, seed=30)
        rng = random.Random(30)

        shares, joint_pk, rlk_dict, rot_keys = impl.multiparty_ckks_setup(num_parties=2, ckks=ckks, rng=rng)

        # 3 clients encrypt private feature vectors (dim = 8)
        clients_x = [
            [0.5, -0.2, 0.8, 0.1, 0.0, 0.3, -0.4, 0.2],
            [-0.6, 0.4, 0.1, -0.3, 0.5, -0.1, 0.2, 0.7],
            [0.2, 0.3, -0.5, 0.6, -0.2, 0.4, 0.1, -0.3],
        ]
        weights = [0.4, -0.3, 0.5, 0.2, -0.1, 0.6, -0.2, 0.3]
        bias = 0.1

        client_cts = [ckks.encrypt(x, joint_pk) for x in clients_x]
        ct_agg = impl.server_score_and_aggregate(client_cts, weights, bias, ckks, rlk_dict, rot_keys)

        # Threshold decryption by 2 authorities with smudging noise
        partials = [
            impl.threshold_ckks_partial_decrypt(ct_agg, s_i, smudge_sigma=200.0, rng=rng)
            for s_i in shares
        ]
        got_avg = impl.threshold_ckks_combine(ct_agg, partials, ckks, round_decimals=3)

        # Plaintext reference
        probs = []
        for x in clients_x:
            z = float(np.dot(weights, x) + bias)
            probs.append(0.5 + 0.25 * z - (z**3) / 48.0)
        expected_avg = round(sum(probs) / len(probs), 3)

        self.assertAlmostEqual(got_avg, expected_avg, delta=0.01)


if __name__ == "__main__":
    unittest.main()
