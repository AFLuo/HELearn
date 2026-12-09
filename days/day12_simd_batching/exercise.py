"""Day 12 Exercise: CRT SIMD Batching over R_t."""

from __future__ import annotations

from typing import Dict, List

from he_core.bfv import BFVScheme
from he_core.ntt import NTTContext
from he_core.rlwe import RLWECiphertext


def batch_encode(slots: List[int], n: int, t: int) -> List[int]:
    """Encode N slots in Z_t into polynomial in Z_t[X]/(X^N+1) ordered by +/- 5^j mod 2N."""
    # TODO: Use NTTContext(n, t). Recall forward(poly)[idx] evaluates at psi^(2*idx + 1).
    # Map slot (row*N//2 + j) to odd exponent ((1 if row==0 else -1) * 5^j) mod 2N, then call ntt.inverse!
    raise NotImplementedError


def batch_decode(poly: List[int], n: int, t: int) -> List[int]:
    """Decode polynomial in Z_t[X]/(X^N+1) back to N SIMD slots."""
    # TODO
    raise NotImplementedError


def batched_quadratic_eval(ct_x: RLWECiphertext, bfv: BFVScheme, rlk: tuple) -> RLWECiphertext:
    """Evaluate f(x) = x^2 + 3x + 1 (mod t) across all N encrypted slots simultaneously."""
    # TODO: Encode constant [3]*N and [1]*N (or plaintext polynomials [3,0,...], [1,0,...] -- wait:
    # remember in coefficient form, constant polynomial [c, 0, ..., 0] evaluates to c at EVERY root!).
    raise NotImplementedError
