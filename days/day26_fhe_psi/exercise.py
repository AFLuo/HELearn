"""Day 26 Exercise: FHE-Based Unbalanced Private Set Intersection (CLR PSI)."""

from __future__ import annotations

import random
from typing import Dict, List

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext


def poly_from_roots(roots: List[int], t: int) -> List[int]:
    """Expand prod_{r in roots} (X - r) mod t into [c_0, c_1, ..., c_M]."""
    # TODO
    raise NotImplementedError


def eval_poly_bfv_tree(ct_x: RLWECiphertext, coeffs: List[int], bfv: BFVScheme, rlk: tuple) -> RLWECiphertext:
    """Evaluate sum_k coeffs[k] * x^k across all BFV SIMD slots using minimal multiplicative depth."""
    # TODO: Compute powers[1..M] via binary tree (powers[k] = powers[k//2] * powers[k - k//2]),
    # then take linear combination with scalar plaintext polynomials [coeffs[k]]*N!
    raise NotImplementedError


def fhe_psi_server(
    ct_query: RLWECiphertext,
    server_set: List[int],
    bfv: BFVScheme,
    rlk: tuple,
    rng: random.Random | None = None,
) -> RLWECiphertext:
    """Evaluate r * prod_{y in server_set} (x - y) mod t where r is random nonzero in [1, t-1]^N."""
    # TODO
    raise NotImplementedError


def fhe_psi_client_extract(
    ct_resp: RLWECiphertext,
    client_items: List[int],
    sk: List[int],
    bfv: BFVScheme,
) -> List[int]:
    """Decrypt server response and return client_items[i] where slot i == 0."""
    # TODO
    raise NotImplementedError
