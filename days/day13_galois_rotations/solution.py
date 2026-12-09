"""Day 13 Reference Solution."""

from __future__ import annotations

import random
from typing import Dict, List, Tuple

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext, apply_key_switch, key_switch_keygen


def poly_automorphism(poly: List[int], k: int, q: int) -> List[int]:
    n = len(poly)
    if k % 2 == 0:
        raise ValueError("k must be odd")
    two_n = 2 * n
    out = [0] * n
    for i, c in enumerate(poly):
        exp = (i * k) % two_n
        if exp < n:
            out[exp] = (out[exp] + c) % q
        else:
            out[exp - n] = (out[exp - n] - c) % q
    return out


def gen_rotation_key(
    sk: List[int], k: int, q: int, base: int = 256, eta: int = 2, rng: random.Random | None = None
) -> Tuple[int, list]:
    s_rot = poly_automorphism(sk, k, q)
    return key_switch_keygen(s_rot, sk, q, base=base, eta=eta, rng=rng)


def rotate_ciphertext(
    ct: RLWECiphertext, k: int, rot_key: Tuple[int, list]
) -> RLWECiphertext:
    c0_rot = poly_automorphism(ct.c0, k, ct.q)
    c1_rot = poly_automorphism(ct.c1, k, ct.q)
    return apply_key_switch(c0_rot, [0] * len(c0_rot), c1_rot, rot_key, ct.q)


def homomorphic_dot_product(
    ct_x: RLWECiphertext,
    ct_y: RLWECiphertext,
    bfv: BFVScheme,
    rlk: tuple,
    rot_keys_pow2: Dict[int, Tuple[int, Tuple[int, list]]],
    row_swap_key: Tuple[int, Tuple[int, list]],
) -> RLWECiphertext:
    acc = bfv.mul(ct_x, ct_y, rlk)
    step = 1
    while step < bfv.n // 2:
        k, rk = rot_keys_pow2[step]
        acc = bfv.add(acc, rotate_ciphertext(acc, k, rk))
        step *= 2
    k_swap, rk_swap = row_swap_key
    return bfv.add(acc, rotate_ciphertext(acc, k_swap, rk_swap))
