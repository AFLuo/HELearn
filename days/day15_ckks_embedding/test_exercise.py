"""Tests for Day 15: CKKS Canonical Embedding."""

import os
import unittest

from he_core.poly import poly_mul_schoolbook

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay15(unittest.TestCase):
    def test_encode_decode_homomorphism_and_precision(self) -> None:
        n = 16
        scale = float(1 << 20)
        x = [1.25, -0.5, 3.14159, 0.0, -2.75, 0.125, 4.0, -1.0]
        y = [2.0, 4.0, 1.0, 5.0, -1.0, 8.0, 0.25, -3.5]

        px = impl.canonical_encode(x, n, scale)
        py = impl.canonical_encode(y, n, scale)
        p_prod = poly_mul_schoolbook(px, py, None)
        dec_prod = impl.canonical_decode(p_prod, n, scale * scale)
        for i in range(len(x)):
            self.assertAlmostEqual(dec_prod[i].real, x[i] * y[i], places=4)

        err_low = impl.encoding_max_error(x, n, float(1 << 10))
        err_high = impl.encoding_max_error(x, n, float(1 << 25))
        self.assertLess(err_high, err_low)
        self.assertLess(err_high, 1e-6)


if __name__ == "__main__":
    unittest.main()
