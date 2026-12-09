"""Tests for Day 09: Full BFV."""

import os
import random
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay09(unittest.TestCase):
    def test_bfv_cubic_polynomial(self) -> None:
        rng = random.Random(101)
        # Use a large ~36-bit q to easily support depth-2 cubic with t=17
        n, q, t = 16, (1 << 36) + 1, 17
        sk, pk, rlk = impl.bfv_keygen(n, q, t, base=1 << 9, rng=rng)
        x_val = 5
        ct_x = impl.bfv_encrypt([x_val] + [0] * (n - 1), pk, q, t, rng=rng)
        a, b, c, d = 2, 3, 4, 5
        ct_res = impl.eval_cubic_polynomial(ct_x, a, b, c, d, rlk)
        dec = impl.bfv_decrypt(ct_res, sk)
        expected = (a * x_val**3 + b * x_val**2 + c * x_val + d) % t
        self.assertEqual(dec[0], expected)


if __name__ == "__main__":
    unittest.main()
