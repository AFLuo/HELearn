"""Day 27 Exercise: Threshold RLWE / BFV KeyGen & Smudged Partial Decryption."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


def threshold_keygen(
    num_parties: int, n: int, q: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[List[int]], Tuple[List[int], List[int]]]:
    """Generate P additive secret shares [s_0..s_{P-1}] and joint public key (p0_sum, a)."""
    # TODO:
    # 1. Sample shared CRS polynomial a uniform in R_q.
    # 2. For each party i, sample ternary s_i and CBD error e_i, compute p0_i = (-a*s_i + e_i) mod q.
    # 3. Sum all p0_i mod q to get joint pk = (p0_sum, a).
    raise NotImplementedError


def partial_decrypt(
    c1: List[int],
    s_i: List[int],
    q: int,
    smudge_bound: int,
    rng: random.Random | None = None,
) -> List[int]:
    """Compute partial decryption share d_i = c1 * s_i + e_smudge (mod q),
    where e_smudge has coefficients uniform in [-smudge_bound, smudge_bound].
    """
    # TODO
    raise NotImplementedError


def combine_partial_decrypts(
    c0: List[int], partials: List[List[int]], q: int, t: int
) -> List[int]:
    """Combine c0 + sum(partials) mod q, center, and round/scale by t/q mod t."""
    # TODO
    raise NotImplementedError
