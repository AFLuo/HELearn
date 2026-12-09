"""Day 13 Exercise: Galois Automorphisms, Slot Rotations & Rotate-and-Sum Dot Product."""

from __future__ import annotations

import random
from typing import Dict, List, Tuple

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext, apply_key_switch, key_switch_keygen


def poly_automorphism(poly: List[int], k: int, q: int) -> List[int]:
    """Apply sigma_k: X -> X^k mod (X^N + 1) and q (for odd k)."""
    # TODO: For each i, new_exp = (i * k) % (2*N). If new_exp < N, add coeff; else subtract coeff at new_exp - N.
    raise NotImplementedError


def gen_rotation_key(
    sk: List[int], k: int, q: int, base: int = 256, eta: int = 2, rng: random.Random | None = None
) -> Tuple[int, list]:
    """Generate rotation key switching sigma_k(sk) back to sk."""
    # TODO: Compute s_rot = poly_automorphism(sk, k, q) and return key_switch_keygen(s_rot, sk, q, ...).
    raise NotImplementedError


def rotate_ciphertext(
    ct: RLWECiphertext, k: int, rot_key: Tuple[int, list]
) -> RLWECiphertext:
    """Apply sigma_k to (ct.c0, ct.c1) and key-switch back to original sk."""
    # TODO: c0_rot = sigma_k(c0), c1_rot = sigma_k(c1), then apply_key_switch(c0_rot, [0]*N, c1_rot, rot_key, ct.q).
    raise NotImplementedError


def homomorphic_dot_product(
    ct_x: RLWECiphertext,
    ct_y: RLWECiphertext,
    bfv: BFVScheme,
    rlk: tuple,
    rot_keys_pow2: Dict[int, Tuple[int, Tuple[int, list]]],
    row_swap_key: Tuple[int, Tuple[int, list]],
) -> RLWECiphertext:
    """Compute encrypted dot product <x, y> (in slot 0) using log2(N) rotations.

    rot_keys_pow2 maps step in {1, 2, 4, ..., N//4} -> (k, rot_key).
    row_swap_key is (2*N - 1, rot_key_for_sigma_minus_1).
    """
    # TODO:
    # 1. acc = bfv.mul(ct_x, ct_y, rlk)
    # 2. For step in [1, 2, 4, ...] < N // 2: acc = bfv.add(acc, rotate_ciphertext(acc, k, rk))
    # 3. Swap rows with row_swap_key and add to get total sum across both rows!
    raise NotImplementedError
