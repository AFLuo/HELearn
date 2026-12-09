"""Tests for Day 20: Sample Extraction, Key Switching & PBS."""

import os
import unittest

from he_core.math_utils import rounded_div
from he_core.tfhe import TFHEScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay20(unittest.TestCase):
    def test_nand_and_chained_pbs(self) -> None:
        tfhe = TFHEScheme(lwe_n=10, rlwe_n=32, seed=20)
        lwe_sk = tfhe.lwe_keygen()
        rlwe_sk = tfhe.rlwe_keygen()
        bk = tfhe.gen_bootstrapping_key(lwe_sk, rlwe_sk)
        ksk = tfhe.gen_lwe_ksk(rlwe_sk, lwe_sk)
        two_n = 2 * tfhe.rlwe_n

        def enc_bit(b: int):
            mu = rounded_div((4 + 8 * b) * tfhe.lwe_q, two_n)
            return tfhe.lwe_encrypt(mu, lwe_sk)

        def dec_bit(ct) -> int:
            phase = tfhe.lwe_decrypt_phase(ct, lwe_sk)
            slot = round(phase * two_n / tfhe.lwe_q)
            return 0 if slot < 8 else 1

        for b1 in (0, 1):
            for b2 in (0, 1):
                c_out = impl.homomorphic_nand(enc_bit(b1), enc_bit(b2), bk, ksk, tfhe)
                self.assertEqual(dec_bit(c_out), 1 - (b1 & b2))

        # Chain: NOT(NAND(1, 1)) == NAND(NAND(1, 1), NAND(1, 1)) == 1
        c11 = impl.homomorphic_nand(enc_bit(1), enc_bit(1), bk, ksk, tfhe)
        c_and = impl.homomorphic_nand(c11, c11, bk, ksk, tfhe)
        self.assertEqual(dec_bit(c_and), 1)


if __name__ == "__main__":
    unittest.main()
