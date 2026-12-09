"""Tests for Day 11: RNS & Double-CRT."""

import math
import os
import random
import unittest

from he_core.math_utils import centered_mod, rounded_div
from he_core.ntt import NTTContext
from he_core.poly import poly_mul_schoolbook

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay11(unittest.TestCase):
    def setUp(self) -> None:
        self.n = 16
        self.primes = [1049089, 1049857, 1051649]
        self.ntts = [NTTContext(self.n, p) for p in self.primes]

    def test_rns_roundtrip_and_double_crt_mul(self) -> None:
        Q = math.prod(self.primes)
        rng = random.Random(19)
        # Small polynomials whose product does not wrap around [-Q//2, Q//2]
        a = [rng.randint(-1000, 1000) for _ in range(self.n)]
        b = [rng.randint(-1000, 1000) for _ in range(self.n)]
        ra = impl.to_rns(a, self.primes)
        rb = impl.to_rns(b, self.primes)
        self.assertEqual(impl.from_rns_crt(ra, self.primes), a)

        rc = impl.rns_mul_double_crt(ra, rb, self.ntts)
        got = impl.from_rns_crt(rc, self.primes)
        exp = [centered_mod(x, Q) for x in poly_mul_schoolbook(a, b, Q)]
        self.assertEqual(got, exp)

    def test_rns_rescale_last_prime(self) -> None:
        Q = math.prod(self.primes)
        Q_new = math.prod(self.primes[:-1])
        rng = random.Random(23)
        # Values well within [-Q//2, Q//2]
        a = [rng.randint(-(Q // 8), Q // 8) for _ in range(self.n)]
        ra = impl.to_rns(a, self.primes)
        rescaled_limbs = impl.rns_rescale_last_prime(ra, self.primes)
        got = impl.from_rns_crt(rescaled_limbs, self.primes[:-1])
        exp = [centered_mod(rounded_div(x, self.primes[-1]), Q_new) for x in a]
        self.assertEqual(got, exp)


if __name__ == "__main__":
    unittest.main()
