"""Tests for Day 02: Polynomial Rings."""

import os
import random
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay02(unittest.TestCase):
    def test_centered_mod_and_norm(self) -> None:
        self.assertEqual(impl.centered_mod(16, 17), -1)
        self.assertEqual(impl.centered_mod(8, 17), 8)
        self.assertEqual(impl.centered_mod(9, 17), -8)
        self.assertEqual(impl.centered_mod(8, 16), -8)
        self.assertEqual(impl.poly_inf_norm([1, 255, 256], 257), 2)

    def test_negacyclic_mul_identities(self) -> None:
        q = 257
        # X * X^{N-1} = X^N = -1
        a = [0, 1, 0, 0]
        b = [0, 0, 0, 1]
        self.assertEqual(impl.negacyclic_mul(a, b, q), [256, 0, 0, 0])

        # Commutativity and associativity
        rng = random.Random(7)
        x = [rng.randrange(q) for _ in range(8)]
        y = [rng.randrange(q) for _ in range(8)]
        z = [rng.randrange(q) for _ in range(8)]
        self.assertEqual(impl.negacyclic_mul(x, y, q), impl.negacyclic_mul(y, x, q))
        xy_z = impl.negacyclic_mul(impl.negacyclic_mul(x, y, q), z, q)
        x_yz = impl.negacyclic_mul(x, impl.negacyclic_mul(y, z, q), q)
        self.assertEqual(xy_z, x_yz)

    def test_inner_product_packing(self) -> None:
        q = 7681
        rng = random.Random(99)
        a = [rng.randrange(q) for _ in range(16)]
        b = [rng.randrange(q) for _ in range(16)]
        b_poly = impl.encode_for_inner_product(b, q)
        prod = impl.negacyclic_mul(a, b_poly, q)
        expected = sum(x * y for x, y in zip(a, b)) % q
        self.assertEqual(prod[0], expected)


if __name__ == "__main__":
    unittest.main()
