"""Day 08 Exercise: Gadget Decomposition, General Key Switching & Relinearization."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, sample_cbd, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg, poly_scalar_mul


def balanced_digit_decompose(poly: List[int], base: int, q: int) -> List[List[int]]:
    """Decompose poly mod q into ell digits in [-(base//2), base//2] such that sum(d_i * base^i) == poly (mod q)."""
    # TODO: Determine ell such that balanced base-B digits cover [-q//2, q//2],
    # then extract balanced remainder mod base for each coefficient.
    raise NotImplementedError


def key_switch_keygen(
    s_old: List[int],
    s_new: List[int],
    q: int,
    base: int = 16,
    eta: int = 2,
    rng: random.Random | None = None,
) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
    """Generate gadget key-switching key from s_old to s_new mod q."""
    # TODO: For i in 0..ell-1, encrypt (base^i * s_old) under s_new: (-a_i*s_new + e_i + base^i*s_old, a_i).
    raise NotImplementedError


def apply_key_switch(
    c0_base: List[int],
    c1_base: List[int],
    to_switch: List[int],
    ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    q: int,
) -> Tuple[List[int], List[int]]:
    """Switch `to_switch * s_old` into `(c0', c1')` under `s_new`."""
    # TODO: Decompose `to_switch` and accumulate d_i * ksk[i] into (c0_base, c1_base).
    raise NotImplementedError


def relinearize(
    deg2_ct: Tuple[List[int], List[int], List[int]],
    rlk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    q: int,
) -> Tuple[List[int], List[int]]:
    """Reduce degree-2 ciphertext (d0, d1, d2) back to degree-1 (c0', c1') using rlk (s^2 -> s)."""
    # TODO
    raise NotImplementedError
