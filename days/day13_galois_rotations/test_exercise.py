"""Tests for Day 13: Galois Automorphisms & Rotations."""

import os
import random
import unittest

from he_core.bfv import BFVScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay13(unittest.TestCase):
    def test_rotation_and_dot_product(self) -> None:
        n, t = 16, 257
        bfv = BFVScheme(n=n, q=17179869697, t=t, base=256, seed=88)
        sk, pk, rlk = bfv.keygen()

        rot_keys = {}
        step = 1
        while step < n // 2:
            k = pow(5, step, 2 * n)
            rot_keys[step] = (k, impl.gen_rotation_key(sk, k, bfv.q, base=256, rng=bfv.rng))
            step *= 2
        k_swap = 2 * n - 1
        swap_key = (k_swap, impl.gen_rotation_key(sk, k_swap, bfv.q, base=256, rng=bfv.rng))

        rng = random.Random(12)
        x = [rng.randrange(t) for _ in range(n)]
        y = [rng.randrange(t) for _ in range(n)]
        ct_x = bfv.encrypt(bfv.encode_batch(x), pk)
        ct_y = bfv.encrypt(bfv.encode_batch(y), pk)

        # Single rotation check
        ct_rot1 = impl.rotate_ciphertext(ct_x, rot_keys[1][0], rot_keys[1][1])
        dec_rot = bfv.decode_batch(bfv.decrypt(ct_rot1, sk))
        self.assertEqual(dec_rot, x[1:8] + [x[0]] + x[9:16] + [x[8]])

        # Full dot product check
        ct_dot = impl.homomorphic_dot_product(ct_x, ct_y, bfv, rlk, rot_keys, swap_key)
        slots = bfv.decode_batch(bfv.decrypt(ct_dot, sk))
        expected = sum(a * b for a, b in zip(x, y)) % t
        self.assertEqual(slots[0], expected)


if __name__ == "__main__":
    unittest.main()
