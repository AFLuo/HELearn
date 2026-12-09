"""Tests for Day 12: SIMD Batching."""

import os
import random
import unittest

from he_core.bfv import BFVScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay12(unittest.TestCase):
    def test_batch_encode_decode_and_simd_ops(self) -> None:
        n, t = 16, 257
        rng = random.Random(55)
        v1 = [rng.randrange(t) for _ in range(n)]
        v2 = [rng.randrange(t) for _ in range(n)]
        p1 = impl.batch_encode(v1, n, t)
        p2 = impl.batch_encode(v2, n, t)
        self.assertEqual(impl.batch_decode(p1, n, t), v1)

        bfv = BFVScheme(n=n, q=1073748737, t=t, base=256, seed=55)
        sk, pk, rlk = bfv.keygen()
        ct1 = bfv.encrypt(p1, pk)
        ct2 = bfv.encrypt(p2, pk)
        ct_prod = bfv.mul(ct1, ct2, rlk)
        got = impl.batch_decode(bfv.decrypt(ct_prod, sk), n, t)
        self.assertEqual(got, [(a * b) % t for a, b in zip(v1, v2)])

    def test_batched_quadratic(self) -> None:
        n, t = 16, 257
        bfv = BFVScheme(n=n, q=1073748737, t=t, base=256, seed=77)
        sk, pk, rlk = bfv.keygen()
        xs = list(range(1, n + 1))
        ct_x = bfv.encrypt(impl.batch_encode(xs, n, t), pk)
        ct_res = impl.batched_quadratic_eval(ct_x, bfv, rlk)
        got = impl.batch_decode(bfv.decrypt(ct_res, sk), n, t)
        exp = [(x * x + 3 * x + 1) % t for x in xs]
        self.assertEqual(got, exp)


if __name__ == "__main__":
    unittest.main()
