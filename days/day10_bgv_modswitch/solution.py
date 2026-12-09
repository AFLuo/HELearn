"""Day 10 Reference Solution."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from he_core.math_utils import centered_mod, rounded_div
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook
from he_core.rlwe import apply_key_switch


@dataclass
class BGVCt:
    c0: List[int]
    c1: List[int]
    level: int
    q: int


def bgv_decrypt(ct: BGVCt, sk: List[int], t: int) -> List[int]:
    raw = poly_add(ct.c0, poly_mul_schoolbook(ct.c1, sk, ct.q), ct.q)
    return [centered_mod(x, ct.q) % t for x in raw]


def bgv_noise_norm(ct: BGVCt, sk: List[int]) -> int:
    raw = poly_add(ct.c0, poly_mul_schoolbook(ct.c1, sk, ct.q), ct.q)
    return poly_inf_norm(raw, ct.q)


def bgv_mod_switch(ct: BGVCt, q_new: int, t: int) -> BGVCt:
    if ct.level <= 0:
        raise ValueError("Cannot mod-switch below level 0")
    q_old = ct.q

    def _scale(poly: List[int]) -> List[int]:
        out = []
        for c in poly:
            x = centered_mod(c, q_old)
            y = rounded_div(x * q_new, q_old)
            diff = centered_mod(x - y, t)
            out.append((y + diff) % q_new)
        return out

    return BGVCt(c0=_scale(ct.c0), c1=_scale(ct.c1), level=ct.level - 1, q=q_new)


def bgv_mul_and_relin(
    ct1: BGVCt, ct2: BGVCt, rlk: tuple, q_chain: List[int], t: int, do_mod_switch: bool = True
) -> BGVCt:
    if ct1.level != ct2.level:
        raise ValueError("Levels must match")
    q = ct1.q
    d0 = poly_mul_schoolbook(ct1.c0, ct2.c0, q)
    d1 = poly_add(poly_mul_schoolbook(ct1.c0, ct2.c1, q), poly_mul_schoolbook(ct1.c1, ct2.c0, q), q)
    d2 = poly_mul_schoolbook(ct1.c1, ct2.c1, q)
    rel = apply_key_switch(d0, d1, d2, rlk, q)
    out = BGVCt(c0=rel.c0, c1=rel.c1, level=ct1.level, q=q)
    if do_mod_switch and out.level > 0:
        out = bgv_mod_switch(out, q_chain[out.level - 1], t)
    return out
