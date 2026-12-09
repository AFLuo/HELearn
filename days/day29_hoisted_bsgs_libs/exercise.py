"""Day 29 Exercise: Hoisted Rotations & Baby-Step Giant-Step (BSGS) Matrix-Vector Multiply."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.poly import poly_add, poly_automorphism, poly_mul_schoolbook
from he_core.rlwe import balanced_digit_decompose


def hoisted_precompute(c1: List[int], base: int, q: int, ell: int) -> List[List[int]]:
    """Decompose c1 ONCE before multiple rotations."""
    # TODO
    raise NotImplementedError


def hoisted_rotate(
    ct: CKKSCiphertext,
    precomp_digits: List[List[int]],
    rot_key_bundle: Tuple[int, Tuple[int, list]],
) -> CKKSCiphertext:
    """Rotate ct using precomputed digits of ct.c1 (applies sigma_k to cached digits, no new decomposition!)."""
    # TODO:
    # k, (base, ksk) = rot_key_bundle
    # c0_rot = poly_automorphism(ct.c0, k, ct.q)
    # Apply poly_automorphism(..., k, ct.q) to each digit in precomp_digits, then multiply & sum with ksk!
    raise NotImplementedError


def bsgs_hoisted_matvec(
    M: np.ndarray,
    ct_v: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
    B: int | None = None,
) -> Tuple[CKKSCiphertext, Dict[str, int]]:
    """Compute M @ v using Hoisted BSGS, returning (result_ct, stats_dict).

    stats_dict must track {'decompositions': ..., 'rotations': ...}.
    """
    # TODO:
    # 1. d = ckks.slots, B = math.isqrt(d) if B is None else B, G = ceil(d / B).
    # 2. Precompute baby steps b = 0..B-1 using ONE hoisted_precompute on ct_v.c1!
    # 3. For each giant step g in 0..G-1:
    #    - Sum over b where idx = g*B + b < d:
    #      rotate diag_{idx} left by (-g*B) % d in plaintext (so slot j takes diag[(j - g*B) % d]!),
    #      mul_plain(baby[b], shifted_diag, auto_rescale=False), accumulate!
    #    - Apply giant rotation Rot_{g*B} (if g > 0), and add to total!
    # 4. Rescale ONCE at the end!
    raise NotImplementedError
