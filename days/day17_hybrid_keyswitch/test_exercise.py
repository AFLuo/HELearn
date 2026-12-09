"""Tests for Day 17: Hybrid Key Switching."""

import os
import random
import unittest

from he_core.math_utils import sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook, poly_sub

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay17(unittest.TestCase):
    def test_hybrid_key_switch_low_noise_and_few_keys(self) -> None:
        rng = random.Random(17)
        n = 16
        Q = 1049089 * 1049857  # ~40-bit Q
        base = 1 << 20         # Only 2 digits!
        P = 1 << 21            # Special prime ~ base
        sk = sample_ternary(n, rng=rng)
        s2 = poly_mul_schoolbook(sk, sk, Q)

        base_out, ksk = impl.hybrid_ksk_gen(s2, sk, Q, P, base=base, rng=rng)
        self.assertLessEqual(len(ksk), 3)

        d0 = sample_uniform(n, Q, rng=rng)
        d1 = sample_uniform(n, Q, rng=rng)
        d2 = sample_uniform(n, Q, rng=rng)
        c0, c1 = impl.hybrid_key_switch(d0, d1, d2, (base_out, ksk), Q, P)

        phase_old = poly_add(d0, poly_add(poly_mul_schoolbook(d1, sk, Q), poly_mul_schoolbook(d2, s2, Q), Q), Q)
        phase_new = poly_add(c0, poly_mul_schoolbook(c1, sk, Q), Q)
        err = poly_inf_norm(poly_sub(phase_new, phase_old, Q), Q)
        # Even with 20-bit base, ModDown by P keeps error tiny (~10s, not ~10^6)!
        self.assertLess(err, 200)


if __name__ == "__main__":
    unittest.main()
