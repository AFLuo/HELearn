"""Tests for Day 22: Parameter Design & Security Estimation."""

import os
import unittest

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay22(unittest.TestCase):
    def test_security_bounds_and_ring_selection(self) -> None:
        self.assertEqual(impl.max_log_q_for_security(8192, 128), 218)
        # Depth 3 CKKS with 40-bit scale, 60-bit base -> log_q = 180, log_p = 60 -> 240 bits -> needs N=16384!
        req = impl.estimate_ckks_required_log_pq(depth=3, scale_bits=40, first_prime_bits=60, dnum=3)
        self.assertEqual(req, 240)
        self.assertEqual(impl.select_min_ring_degree(req, 128), 16384)
        # Depth 2 -> log_q = 140, log_p = 60 -> 200 <= 218 -> fits in N=8192!
        req2 = impl.estimate_ckks_required_log_pq(depth=2, scale_bits=40, first_prime_bits=60, dnum=3)
        self.assertEqual(impl.select_min_ring_degree(req2, 128), 8192)

    def test_scheme_recommendation(self) -> None:
        self.assertEqual(
            impl.recommend_scheme(impl.WorkloadSpec("real_approx", 4, False, 1024)),
            "CKKS",
        )
        self.assertEqual(
            impl.recommend_scheme(impl.WorkloadSpec("exact_int", 2, False, 4096)),
            "BFV/BGV",
        )
        self.assertEqual(
            impl.recommend_scheme(impl.WorkloadSpec("real_approx", 10, True, 16)),
            "TFHE",
        )


if __name__ == "__main__":
    unittest.main()
