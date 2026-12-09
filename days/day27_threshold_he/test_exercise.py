"""Tests for Day 27: Threshold HE."""

import os
import random
import unittest

from he_core.bfv import BFVScheme
from he_core.poly import poly_mul_schoolbook, poly_sub

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay27(unittest.TestCase):
    def test_threshold_keygen_and_smudged_decrypt(self) -> None:
        rng = random.Random(27)
        n, q, t = 16, 1073748737, 257
        bfv = BFVScheme(n=n, q=q, t=t, seed=27)
        shares, joint_pk = impl.threshold_keygen(num_parties=3, n=n, q=q, rng=rng)

        m = [rng.randrange(t) for _ in range(n)]
        ct = bfv.encrypt(m, joint_pk)

        # Smudge bound large relative to fresh noise (~50) but well below delta/2 (~2*10^6)
        smudge = 10000
        partials = [impl.partial_decrypt(ct.c1, s_i, q, smudge_bound=smudge, rng=rng) for s_i in shares]
        dec = impl.combine_partial_decrypts(ct.c0, partials, q, t)
        self.assertEqual(dec, m)

        # Verify without smudging, partial decrypt is exact c1 * s_0 mod q (0 error!),
        # whereas with smudging it has large random mask hiding c1 * s_0!
        p0_raw = impl.partial_decrypt(ct.c1, shares[0], q, smudge_bound=0, rng=rng)
        self.assertEqual(p0_raw, poly_mul_schoolbook(ct.c1, shares[0], q))
        diff = poly_sub(partials[0], p0_raw, q)
        self.assertTrue(any(x != 0 for x in diff))


if __name__ == "__main__":
    unittest.main()
