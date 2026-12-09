"""Day 29 Reference Solution."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.poly import poly_add, poly_automorphism, poly_mul_schoolbook
from he_core.rlwe import balanced_digit_decompose


def hoisted_precompute(c1: List[int], base: int, q: int, ell: int) -> List[List[int]]:
    return balanced_digit_decompose(c1, base, q, ell=ell)


def hoisted_rotate(
    ct: CKKSCiphertext,
    precomp_digits: List[List[int]],
    rot_key_bundle: Tuple[int, Tuple[int, list]],
) -> CKKSCiphertext:
    k, (_, ksk) = rot_key_bundle
    q = ct.q
    c0 = poly_automorphism(ct.c0, k, q)
    c1 = [0] * len(c0)
    for d_i, (k0_i, k1_i) in zip(precomp_digits, ksk):
        d_rot = poly_automorphism([x % q for x in d_i], k, q)
        c0 = poly_add(c0, poly_mul_schoolbook(d_rot, k0_i, q), q)
        c1 = poly_add(c1, poly_mul_schoolbook(d_rot, k1_i, q), q)
    return CKKSCiphertext(c0=c0, c1=c1, level=ct.level, q=q, scale=ct.scale)


def bsgs_hoisted_matvec(
    M: np.ndarray,
    ct_v: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
    B: int | None = None,
) -> Tuple[CKKSCiphertext, Dict[str, int]]:
    d = ckks.slots
    B_val = max(1, math.isqrt(d)) if B is None else B
    G = (d + B_val - 1) // B_val
    lvl = ct_v.level

    decompositions = 0
    rotations = 0

    # Baby steps: 1 hoisted decomposition for B_val - 1 rotations
    baby: List[CKKSCiphertext] = [ct_v]
    if B_val > 1:
        _, (base, ksk) = rot_keys[1][lvl]
        precomp = hoisted_precompute(ct_v.c1, base, ct_v.q, len(ksk))
        decompositions += 1
        for b in range(1, B_val):
            baby.append(hoisted_rotate(ct_v, precomp, rot_keys[b][lvl]))
            rotations += 1

    total: CKKSCiphertext | None = None
    for g in range(G):
        block_acc: CKKSCiphertext | None = None
        g_shift = (g * B_val) % d
        for b in range(B_val):
            k_idx = g * B_val + b
            if k_idx >= d:
                break
            diag = [float(M[j, (j + k_idx) % d]) for j in range(d)]
            # Shift plaintext diag RIGHT by g_shift (equivalently rotate left by -g_shift)
            shifted_diag = [diag[(j - g_shift) % d] for j in range(d)]
            term = ckks.mul_plain(baby[b], shifted_diag, auto_rescale=False)
            block_acc = term if block_acc is None else ckks.add(block_acc, term)

        assert block_acc is not None
        if g > 0 and g_shift != 0:
            block_acc = ckks.rotate(block_acc, rot_keys[g_shift])
            decompositions += 1
            rotations += 1
        total = block_acc if total is None else ckks.add(total, block_acc)

    assert total is not None
    rescaled = ckks.rescale(total)
    return rescaled, {"decompositions": decompositions, "rotations": rotations}
