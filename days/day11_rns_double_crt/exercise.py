"""Day 11 Exercise: RNS Polynomial Arithmetic, Double-CRT Multiplication & RNS Rescaling."""

from __future__ import annotations

from typing import List

from he_core.math_utils import centered_mod, inv_mod
from he_core.ntt import NTTContext


def to_rns(poly: List[int], primes: List[int]) -> List[List[int]]:
    """Convert a polynomial into RNS limbs [poly mod p_0, ..., poly mod p_{k-1}]."""
    # TODO
    raise NotImplementedError


def from_rns_crt(limbs: List[List[int]], primes: List[int]) -> List[int]:
    """Reconstruct polynomial modulo Q = prod(primes) using CRT (centered in [-Q//2, Q//2])."""
    # TODO: Use Q_i = Q // p_i, y_i = inv_mod(Q_i, p_i), x = sum(limb_i * Q_i * y_i) % Q, then centered_mod(x, Q).
    raise NotImplementedError


def rns_add(limbs_a: List[List[int]], limbs_b: List[List[int]], primes: List[int]) -> List[List[int]]:
    """Add two RNS polynomials limb-by-limb."""
    # TODO
    raise NotImplementedError


def rns_mul_double_crt(
    limbs_a: List[List[int]], limbs_b: List[List[int]], ntt_contexts: List[NTTContext]
) -> List[List[int]]:
    """Multiply two RNS polynomials using per-prime NTT (Double-CRT)."""
    # TODO
    raise NotImplementedError


def rns_rescale_last_prime(limbs: List[List[int]], primes: List[int]) -> List[List[int]]:
    """Compute round(x / p_{last}) mod (Q / p_{last}) purely in RNS without big-int CRT!

    Hints:
      p_last = primes[-1]
      r_j = centered_mod(limbs[-1][j], p_last)
      For i in 0..k-2:
        inv_p = inv_mod(p_last, primes[i])
        new_limb[i][j] = ((limbs[i][j] - r_j) * inv_p) % primes[i]
    """
    # TODO
    raise NotImplementedError
