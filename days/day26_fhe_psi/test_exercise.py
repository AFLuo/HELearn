"""Tests for Day 26: FHE-PSI."""

import os
import random
import unittest

from he_core.bfv import BFVScheme

if os.environ.get("HELEARN_USE_SOLUTION") == "1":
    import solution as impl
else:
    import exercise as impl


class TestDay26(unittest.TestCase):
    def test_fhe_psi_protocol(self) -> None:
        # Depth 3 (server_set size 6 -> deg 6, depth ceil(log2 6)=3) => use 48-bit q
        n, t = 16, 257
        # Depth-3 ct-ct mul + 2 ct-pt muls (coeffs and random mask) with t=257 needs ~76 bits
        q = (1 << 76) + 1
        bfv = BFVScheme(n=n, q=q, t=t, base=1 << 16, seed=26)
        sk, pk, rlk = bfv.keygen()

        server_set = [10, 42, 77, 128, 200, 250]
        client_items = [5, 42, 99, 200, 13, 10, 111, 222, 77, 3, 4, 5, 6, 7, 8, 250]
        ct_query = bfv.encrypt(bfv.encode_batch(client_items), pk)

        ct_resp = impl.fhe_psi_server(ct_query, server_set, bfv, rlk, rng=random.Random(26))
        # Verify non-matching slots are randomized (not trivially fixed)
        raw_slots = bfv.decode_batch(bfv.decrypt(ct_resp, sk))
        for item, sv in zip(client_items, raw_slots):
            if item in server_set:
                self.assertEqual(sv, 0)
            else:
                self.assertNotEqual(sv, 0)

        intersection = impl.fhe_psi_client_extract(ct_resp, client_items, sk, bfv)
        self.assertEqual(set(intersection), {42, 200, 10, 77, 250})


if __name__ == "__main__":
    unittest.main()
