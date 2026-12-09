"""Tests for Day 04: Lattices & Noise Sampling."""

import os
import random
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay04(unittest.TestCase):
    def test_samplers_and_variance(self) -> None:
        rng = random.Random(42)
        cbd = impl.sample_cbd(10000, eta=4, rng=rng)
        self.assertTrue(all(-4 <= x <= 4 for x in cbd))
        var_cbd = impl.empirical_variance(cbd)
        self.assertAlmostEqual(var_cbd, 2.0, delta=0.15)  # eta / 2 = 2.0

        gauss = impl.sample_rounded_gaussian(10000, sigma=3.2, rng=rng)
        var_g = impl.empirical_variance(gauss)
        self.assertAlmostEqual(var_g, 3.2**2, delta=0.8)

    def test_gauss_reduction_and_babai(self) -> None:
        # Skewed basis of Z^2 generated from unimodular transform of (10, 0), (0, 10)
        u = (1000, 10)
        v = (990, 10)
        ur, vr = impl.gauss_reduce_2d(u, v)
        self.assertLessEqual(ur[0] ** 2 + ur[1] ** 2, 200)
        self.assertLessEqual(ur[0] ** 2 + ur[1] ** 2, vr[0] ** 2 + vr[1] ** 2)

        # Target = 3*u - 2*v + small_error (1, -1)
        lattice_pt = (3 * u[0] - 2 * v[0], 3 * u[1] - 2 * v[1])
        target = (lattice_pt[0] + 1, lattice_pt[1] - 1)
        recovered = impl.babai_nearest_plane_2d(u, v, target)
        self.assertEqual(recovered, lattice_pt)


if __name__ == "__main__":
    unittest.main()
