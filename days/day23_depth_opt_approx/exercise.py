"""Day 23 Exercise: Paterson-Stockmeyer BSGS Poly Eval & Encrypted Newton-Raphson Division."""

from __future__ import annotations

import math
from typing import List

from he_core.ckks import CKKSCiphertext, CKKSScheme


def bsgs_poly_eval_ckks(
    ct_x: CKKSCiphertext,
    coeffs: List[float],
    ckks: CKKSScheme,
    rlk_dict: dict,
) -> CKKSCiphertext:
    """Evaluate sum_{k=0}^d coeffs[k] * x^k using Baby-Step Giant-Step (depth ~ ceil(log2(d+1))).

    Hints:
    - Let d = len(coeffs) - 1, B = max(1, math.isqrt(d + 1)).
    - Baby steps: precompute powers[1..B] where powers[1] = ct_x, powers[k] = powers[k//2]*powers[k - k//2] (minimal depth!).
    - Split coeffs into chunks of size B: chunk_j = coeffs[j*B : (j+1)*B].
      For each chunk j, compute P_j(x) = chunk_j[0] + sum_{i=1}^{len-1} chunk_j[i] * powers[i] (ct-pt mul!).
    - Combine chunks with giant powers (x^B)^j via binary tree or horner on giant steps (for small degree, powers of x^B!).
    """
    # TODO
    raise NotImplementedError


def encrypted_reciprocal(
    ct_x: CKKSCiphertext,
    y0: float,
    num_iters: int,
    ckks: CKKSScheme,
    rlk_dict: dict,
) -> CKKSCiphertext:
    """Approximate 1/x on encrypted positive vector x via Newton-Raphson: y_{k+1} = y_k * (2 - x * y_k)."""
    # TODO
    raise NotImplementedError
