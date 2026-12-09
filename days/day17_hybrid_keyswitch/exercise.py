"""Day 17 Exercise: Hybrid Key Switching (Digit Decomposition + Special Prime P ModUp/ModDown)."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg, poly_scalar_mul
from he_core.rlwe import balanced_digit_decompose, gadget_ell


def hybrid_ksk_gen(
    s_old: List[int],
    s_new: List[int],
    Q: int,
    P: int,
    base: int,
    eta: int = 2,
    rng: random.Random | None = None,
) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
    """Generate Hybrid Key-Switching Key encrypting (P * base^i * s_old) mod (P * Q)."""
    # TODO: Let PQ = P * Q and ell = gadget_ell(base, Q).
    # For i in 0..ell-1: sample a uniform mod PQ, e from CBD,
    # k0 = (-a * s_new + e + P * (base^i) * s_old) mod PQ, k1 = a.
    raise NotImplementedError


def hybrid_key_switch(
    c0_base: List[int],
    c1_base: List[int],
    to_switch: List[int],
    ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    Q: int,
    P: int,
) -> Tuple[List[int], List[int]]:
    """Perform Hybrid Key Switching: ModUp digits -> Multiply mod PQ -> ModDown by P -> Add to (c0, c1) mod Q."""
    # TODO:
    # 1. Decompose `to_switch` in balanced base `base` mod Q into `ell` small digits.
    # 2. Accumulate sum_i d_i * ksk[i] modulo PQ.
    # 3. ModDown: divide each centered coeff mod PQ by P using rounded_div, reduce mod Q.
    # 4. Add to (c0_base, c1_base) mod Q.
    raise NotImplementedError
