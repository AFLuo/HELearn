"""Tests for Day 28: Li-Micciancio IND-CPA^D Attack & Defense."""

import os
import random
import unittest

from he_core.ckks import CKKSScheme
from he_core.ntt import NTTContext

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay28(unittest.TestCase):
    def test_attack_recovers_key_and_defense_blocks_it(self) -> None:
        # Use single-prime level-0 CKKS (q = 1073748737 ~ 30 bits, well within float64 53-bit exactness!)
        q0 = 1073748737
        ckks = CKKSScheme(n=16, primes=[q0], scale=float(1 << 20), seed=28)
        ntt = NTTContext(16, q0)
        sk, pk, _ = ckks.keygen()

        vals = [0.5, -1.2, 2.3, 0.0, 1.1, -0.4, 3.0, -2.5]
        ct = ckks.encrypt(vals, pk, level=0)

        # Unprotected oracle leaks raw float64 complex slots
        raw_oracle_z = ckks.decrypt(ct, sk)
        recovered_sk = impl.li_micciancio_recover_key(ct, raw_oracle_z, ckks, ntt)
        self.assertEqual(recovered_sk, sk)

        # Protected decryption defeats key recovery while preserving 3-decimal accuracy
        safe_out = impl.protected_ckks_decrypt(
            ct, sk, ckks, flood_sigma=500.0, round_decimals=3, rng=random.Random(99)
        )
        for got, exp in zip(safe_out, vals):
            self.assertAlmostEqual(got, exp, delta=0.01)

        failed_sk = impl.li_micciancio_recover_key(ct, [complex(v) for v in safe_out], ckks, ntt)
        self.assertNotEqual(failed_sk, sk)


if __name__ == "__main__":
    unittest.main()
