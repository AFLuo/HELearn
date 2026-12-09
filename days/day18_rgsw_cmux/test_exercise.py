"""Tests for Day 18: RGSW, External Product & CMux."""

import os
import unittest

from he_core.math_utils import centered_mod
from he_core.tfhe import TFHEScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay18(unittest.TestCase):
    def test_external_product_chain_and_cmux(self) -> None:
        tfhe = TFHEScheme(lwe_n=8, rlwe_n=16, rlwe_q=1 << 24, base=64, seed=18)
        sk = tfhe.rlwe_keygen()
        N, Q = tfhe.rlwe_n, tfhe.rlwe_q
        delta = Q // 16

        # Encrypt message m0 = 3 * delta in constant term
        m0 = [3 * delta] + [0] * (N - 1)
        ct = tfhe.rlwe_encrypt(m0, sk)

        # Chain 8 external products by monomial X (multiplies polynomial by X^8)
        x_mono = [0, 1] + [0] * (N - 2)
        rgsw_x = impl.rgsw_encrypt(x_mono, sk, tfhe)
        for _ in range(8):
            ct = impl.external_product(ct, rgsw_x, tfhe.base)

        phase = tfhe.rlwe_decrypt_phase(ct, sk)
        self.assertEqual(round(phase[8] / delta), 3)
        self.assertLess(abs(phase[8] - 3 * delta), delta // 4)

        # CMux test: sel = 0 -> ct0, sel = 1 -> ct1
        ct0 = tfhe.rlwe_encrypt([1 * delta] + [0] * (N - 1), sk)
        ct1 = tfhe.rlwe_encrypt([5 * delta] + [0] * (N - 1), sk)
        sel0 = impl.rgsw_encrypt([0] * N, sk, tfhe)
        sel1 = impl.rgsw_encrypt([1] + [0] * (N - 1), sk, tfhe)

        out0 = impl.cmux(sel0, ct0, ct1, tfhe.base)
        out1 = impl.cmux(sel1, ct0, ct1, tfhe.base)
        self.assertEqual(round(tfhe.rlwe_decrypt_phase(out0, sk)[0] / delta), 1)
        self.assertEqual(round(tfhe.rlwe_decrypt_phase(out1, sk)[0] / delta), 5)


if __name__ == "__main__":
    unittest.main()
