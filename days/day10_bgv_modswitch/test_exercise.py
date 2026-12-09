"""Tests for Day 10: BGV & Modulus Switching."""

import os
import random
import unittest

from he_core.bgv import BGVScheme
from he_core.poly import poly_mul_schoolbook

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay10(unittest.TestCase):
    def test_mod_switch_reduces_noise_and_supports_depth2(self) -> None:
        # Primes == 1 mod lcm(256, 257)
        bgv = BGVScheme(n=16, primes=[328961, 592129, 1579009], t=257, base=64, seed=42)
        sk, pk, rlk_dict = bgv.keygen()
        rng = random.Random(7)
        m1 = [rng.randrange(257) for _ in range(16)]
        m2 = [rng.randrange(257) for _ in range(16)]
        m3 = [rng.randrange(257) for _ in range(16)]

        c1_ref = bgv.encrypt(m1, pk)
        c2_ref = bgv.encrypt(m2, pk)
        c3_ref = bgv.encrypt(m3, pk)

        c1 = impl.BGVCt(c1_ref.c0, c1_ref.c1, c1_ref.level, c1_ref.q)
        c2 = impl.BGVCt(c2_ref.c0, c2_ref.c1, c2_ref.level, c2_ref.q)
        c3 = impl.BGVCt(c3_ref.c0, c3_ref.c1, c3_ref.level, c3_ref.q)

        # Multiply c1 * c2 without mod switch vs with mod switch
        prod_no_ms = impl.bgv_mul_and_relin(c1, c2, rlk_dict[2], bgv.q_chain, 257, do_mod_switch=False)
        noise_before = impl.bgv_noise_norm(prod_no_ms, sk)

        prod_ms = impl.bgv_mod_switch(prod_no_ms, bgv.q_chain[1], 257)
        noise_after = impl.bgv_noise_norm(prod_ms, sk)
        self.assertLess(noise_after, noise_before // 100)

        # Mod-switch c3 to level 1 and multiply (c1*c2)*c3
        c3_lvl1 = impl.bgv_mod_switch(c3, bgv.q_chain[1], 257)
        prod2 = impl.bgv_mul_and_relin(prod_ms, c3_lvl1, rlk_dict[1], bgv.q_chain, 257, do_mod_switch=True)
        got = impl.bgv_decrypt(prod2, sk, 257)
        exp = poly_mul_schoolbook(poly_mul_schoolbook(m1, m2, 257), m3, 257)
        self.assertEqual(got, exp)


if __name__ == "__main__":
    unittest.main()
