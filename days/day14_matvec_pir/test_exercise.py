"""Tests for Day 14: Halevi-Shoup MatVec & PIR."""

import os
import random
import unittest

from he_core.bfv import BFVScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay14(unittest.TestCase):
    def test_halevi_shoup_matvec_and_pir(self) -> None:
        n, t = 16, 257
        d = n // 2
        bfv = BFVScheme(n=n, q=1073748737, t=t, base=256, seed=14)
        sk, pk, _ = bfv.keygen()
        rot_keys = {k: bfv.gen_rot_key(sk, k) for k in range(1, d)}

        rng = random.Random(404)
        M = [[rng.randrange(t) for _ in range(d)] for _ in range(d)]
        v = [rng.randrange(t) for _ in range(d)]

        ct_v = bfv.encrypt(bfv.encode_batch(v + [0] * d), pk)
        ct_mv = impl.halevi_shoup_matvec(M, ct_v, bfv, rot_keys)
        got = impl.bfv.decode_batch(bfv.decrypt(ct_mv, sk))[:d] if hasattr(impl, "bfv") else bfv.decode_batch(bfv.decrypt(ct_mv, sk))[:d]
        exp = [sum(M[r][c] * v[c] for c in range(d)) % t for r in range(d)]
        self.assertEqual(got, exp)

        # PIR test: retrieve column idx = 5
        idx = 5
        one_hot = [1 if i == idx else 0 for i in range(d)]
        ct_q = bfv.encrypt(bfv.encode_batch(one_hot + [0] * d), pk)
        ct_record = impl.pir_retrieve_vector(M, ct_q, bfv, rot_keys)
        got_rec = bfv.decode_batch(bfv.decrypt(ct_record, sk))[:d]
        exp_rec = [M[r][idx] for r in range(d)]
        self.assertEqual(got_rec, exp_rec)


if __name__ == "__main__":
    unittest.main()
