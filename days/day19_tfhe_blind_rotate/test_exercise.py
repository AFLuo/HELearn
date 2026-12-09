"""Tests for Day 19: TFHE Blind Rotation."""

import os
import unittest

from he_core.tfhe import TFHEScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay19(unittest.TestCase):
    def test_multiply_by_x_power_and_blind_rotate(self) -> None:
        # X^3 * X^2 = -X mod (X^4 + 1)
        p = [0, 0, 1, 0]
        self.assertEqual(impl.multiply_by_x_power(p, 3, 17), [0, 16, 0, 0])

        tfhe = TFHEScheme(lwe_n=10, rlwe_n=32, seed=19)
        lwe_sk = tfhe.lwe_keygen()
        rlwe_sk = tfhe.rlwe_keygen()
        bk = tfhe.gen_bootstrapping_key(lwe_sk, rlwe_sk)

        # Encode m in {0, 1, 2, 3} with 8-slot bins centered at 4 + 8*m in [0, 31]
        delta_out = tfhe.rlwe_q // 64
        test_poly = [((k // 8) + 10) * delta_out for k in range(32)]

        for m in range(4):
            mu = round((4 + 8 * m) * tfhe.lwe_q / 64)
            ct_lwe = tfhe.lwe_encrypt(mu, lwe_sk)
            acc = impl.blind_rotate(ct_lwe, test_poly, bk, tfhe)
            phase = tfhe.rlwe_decrypt_phase(acc, rlwe_sk)
            decoded_const = round(phase[0] / delta_out)
            self.assertEqual(decoded_const, m + 10)


if __name__ == "__main__":
    unittest.main()
