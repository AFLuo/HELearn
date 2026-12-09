"""Day 23 Reference Solution."""

from __future__ import annotations

import math
from typing import Dict, List

from he_core.ckks import CKKSCiphertext, CKKSScheme


def _compute_powers_tree(ct_x: CKKSCiphertext, max_deg: int, ckks: CKKSScheme, rlk: dict) -> Dict[int, CKKSCiphertext]:
    powers: Dict[int, CKKSCiphertext] = {1: ct_x}
    for k in range(2, max_deg + 1):
        a = k // 2
        b = k - a
        powers[k] = ckks.mul(powers[a], powers[b], rlk, auto_rescale=True)
    return powers


def bsgs_poly_eval_ckks(
    ct_x: CKKSCiphertext,
    coeffs: List[float],
    ckks: CKKSScheme,
    rlk_dict: dict,
) -> CKKSCiphertext:
    slots = ckks.slots
    d = len(coeffs) - 1
    if d <= 0:
        c0 = coeffs[0] if coeffs else 0.0
        # Return zeroed ct + c0 by multiplying ct_x by 0
        z = ckks.mul_plain(ct_x, [0.0] * slots, auto_rescale=True)
        return ckks.add_plain(z, [c0] * slots)

    B = max(2, math.isqrt(d + 1))
    baby_powers = _compute_powers_tree(ct_x, min(B, d), ckks, rlk_dict)

    num_blocks = (len(coeffs) + B - 1) // B
    giant_powers: Dict[int, CKKSCiphertext] = {}
    if num_blocks > 1:
        giant_powers[1] = baby_powers[B]
        for j in range(2, num_blocks):
            a = j // 2
            b = j - a
            giant_powers[j] = ckks.mul(giant_powers[a], giant_powers[b], rlk_dict, auto_rescale=True)

    acc: CKKSCiphertext | None = None
    for j in range(num_blocks):
        block = coeffs[j * B : (j + 1) * B]
        block_ct: CKKSCiphertext | None = None
        for i in range(1, len(block)):
            if abs(block[i]) > 1e-12:
                term = ckks.mul_plain(baby_powers[i], [block[i]] * slots, auto_rescale=True)
                block_ct = term if block_ct is None else ckks.add(block_ct, term)
        if abs(block[0]) > 1e-12:
            if block_ct is None:
                # Create constant ciphertext at same level as giant_powers[j] (or baby_powers[1])
                ref = giant_powers[j] if j > 0 else baby_powers[1]
                z = ckks.mul_plain(ref, [0.0] * slots, auto_rescale=True)
                block_ct = ckks.add_plain(z, [block[0]] * slots)
            else:
                block_ct = ckks.add_plain(block_ct, [block[0]] * slots)

        if block_ct is None:
            continue
        if j > 0:
            block_ct = ckks.mul(block_ct, giant_powers[j], rlk_dict, auto_rescale=True)
        acc = block_ct if acc is None else ckks.add(acc, block_ct)

    assert acc is not None
    return acc


def encrypted_reciprocal(
    ct_x: CKKSCiphertext,
    y0: float,
    num_iters: int,
    ckks: CKKSScheme,
    rlk_dict: dict,
) -> CKKSCiphertext:
    slots = ckks.slots
    # Initialize y = y0 + 0 * ct_x at ct_x's level - 1? Better: y = 2*y0 - x*y0^2 for iter 0!
    # Step 0 (using scalar y0 directly saves 1 ciphertext level!):
    # y1 = y0 * (2 - x * y0) = 2*y0 - (y0^2)*x
    x_scaled = ckks.mul_plain(ct_x, [-(y0 * y0)] * slots, auto_rescale=True)
    y = ckks.add_plain(x_scaled, [2.0 * y0] * slots)

    for _ in range(1, num_iters):
        xy = ckks.mul(ct_x, y, rlk_dict, auto_rescale=True)
        # Compute 2 - xy = (-1)*xy + 2
        neg_xy = ckks.mul_plain(xy, [-1.0] * slots, auto_rescale=True)
        two_minus_xy = ckks.add_plain(neg_xy, [2.0] * slots)
        y = ckks.mul(y, two_minus_xy, rlk_dict, auto_rescale=True)
    return y
