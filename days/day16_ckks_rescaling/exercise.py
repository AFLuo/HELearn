"""Day 16 Exercise: CKKS Rescaling, Level Alignment & Encrypted Sigmoid Degree-3 Approximation."""

from __future__ import annotations

from typing import List

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, rounded_div
from he_core.poly import poly_add


def ckks_mod_drop(ct: CKKSCiphertext, q_chain: List[int]) -> CKKSCiphertext:
    """Drop modulus level by 1 WITHOUT dividing (reduce coefficients mod q_{level-1})."""
    # TODO
    raise NotImplementedError


def ckks_rescale(ct: CKKSCiphertext, primes: List[int], q_chain: List[int]) -> CKKSCiphertext:
    """Rescale CKKS ciphertext from level l to l-1 by dividing centered coeffs by primes[l]."""
    # TODO: new_c = [rounded_div(centered_mod(x, ct.q), p_top) % q_new for x in c],
    # new_scale = ct.scale / float(p_top).
    raise NotImplementedError


def ckks_level_aligned_add(ct1: CKKSCiphertext, ct2: CKKSCiphertext, q_chain: List[int]) -> CKKSCiphertext:
    """Align levels via ckks_mod_drop and add two CKKS ciphertexts."""
    # TODO
    raise NotImplementedError


def encrypted_sigmoid_deg3(ct_x: CKKSCiphertext, ckks: CKKSScheme, rlk_dict: dict) -> CKKSCiphertext:
    """Evaluate 0.5 + 0.25*x - (1/48)*x^3 on encrypted vector ct_x.

    Pay careful attention to levels and scales:
    - x2 = ckks.mul(ct_x, ct_x, rlk_dict, auto_rescale=True) -> level L-1
    - x_cubed_scaled = ckks.mul_plain(ct_x, [-1/48]*slots, auto_rescale=True) -> level L-1
    - term3 = ckks.mul(x2, x_cubed_scaled, rlk_dict, auto_rescale=True) -> level L-2
    - term1 = ckks.mul_plain(ct_x, [0.25]*slots, auto_rescale=True) -> level L-1
    - Align term1 down to level L-2, add to term3, and add constant 0.5!
    """
    # TODO
    raise NotImplementedError
