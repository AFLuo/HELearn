"""Day 08 Reference Solution."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.rlwe import apply_key_switch as _core_apply_ks
from he_core.rlwe import balanced_digit_decompose as _core_decomp
from he_core.rlwe import key_switch_keygen as _core_ks_gen


def balanced_digit_decompose(poly: List[int], base: int, q: int) -> List[List[int]]:
    return _core_decomp(poly, base, q)


def key_switch_keygen(
    s_old: List[int],
    s_new: List[int],
    q: int,
    base: int = 16,
    eta: int = 2,
    rng: random.Random | None = None,
) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
    return _core_ks_gen(s_old, s_new, q, base=base, eta=eta, rng=rng)


def apply_key_switch(
    c0_base: List[int],
    c1_base: List[int],
    to_switch: List[int],
    ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    q: int,
) -> Tuple[List[int], List[int]]:
    res = _core_apply_ks(c0_base, c1_base, to_switch, ksk_bundle, q)
    return res.c0, res.c1


def relinearize(
    deg2_ct: Tuple[List[int], List[int], List[int]],
    rlk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    q: int,
) -> Tuple[List[int], List[int]]:
    d0, d1, d2 = deg2_ct
    return apply_key_switch(d0, d1, d2, rlk_bundle, q)
