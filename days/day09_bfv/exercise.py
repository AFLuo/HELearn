"""Day 09 Exercise: Full BFV Construction & Encrypted Cubic Polynomial Evaluation."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg
from he_core.rlwe import apply_key_switch, key_switch_keygen


@dataclass
class BFVCt:
    c0: List[int]
    c1: List[int]
    q: int
    t: int


def bfv_keygen(
    n: int, q: int, t: int, base: int = 256, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[int], Tuple[List[int], List[int]], Tuple[int, list]]:
    """Generate (sk, pk, relin_key) for BFV."""
    # TODO
    raise NotImplementedError


def bfv_encrypt(
    msg_poly: List[int], pk: Tuple[List[int], List[int]], q: int, t: int, eta: int = 2, rng: random.Random | None = None
) -> BFVCt:
    """Encrypt plaintext polynomial mod t scaled by delta = q // t."""
    # TODO
    raise NotImplementedError


def bfv_decrypt(ct: BFVCt, sk: List[int]) -> List[int]:
    """Decrypt BFV ciphertext to coefficients in [0, t - 1]."""
    # TODO
    raise NotImplementedError


def bfv_add(ct1: BFVCt, ct2: BFVCt) -> BFVCt:
    """Add two BFV ciphertexts."""
    # TODO
    raise NotImplementedError


def bfv_add_plain(ct: BFVCt, msg_poly: List[int]) -> BFVCt:
    """Add plaintext polynomial (scaled by delta) to BFV ciphertext."""
    # TODO
    raise NotImplementedError


def bfv_mul_plain(ct: BFVCt, msg_poly: List[int]) -> BFVCt:
    """Multiply BFV ciphertext by plaintext polynomial mod t."""
    # TODO
    raise NotImplementedError


def bfv_mul(ct1: BFVCt, ct2: BFVCt, rlk: Tuple[int, list]) -> BFVCt:
    """BFV multiplication: exact Z[X]/(X^N+1) tensoring, scale by t/q with rounding, then relinearize."""
    # TODO:
    # 1. Center ct1.c0, ct1.c1, ct2.c0, ct2.c1 modulo q.
    # 2. Compute exact integer products d0_int, d1_int, d2_int (q=None in poly_mul_schoolbook).
    # 3. Scale each coeff by rounded_div(coeff * t, q) % q.
    # 4. Call apply_key_switch(d0, d1, d2, rlk, q).
    raise NotImplementedError


def eval_cubic_polynomial(
    ct_x: BFVCt, a: int, b: int, c: int, d: int, rlk: Tuple[int, list]
) -> BFVCt:
    """Homomorphically evaluate f(x) = a*x^3 + b*x^2 + c*x + d (mod t) using depth-2 binary tree."""
    # TODO: Compute x2 = x * x, x3 = x2 * x, then combine terms with plaintext scaling/addition!
    raise NotImplementedError
