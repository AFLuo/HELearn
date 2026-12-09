"""Day 09 Reference Solution."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg, poly_scalar_mul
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
    sk = sample_ternary(n, rng=rng)
    a = sample_uniform(n, q, rng=rng)
    e = sample_cbd(n, eta=eta, rng=rng)
    p0 = poly_add(poly_neg(poly_mul_schoolbook(a, sk, q), q), e, q)
    pk = (p0, a)
    s2 = poly_mul_schoolbook(sk, sk, q)
    rlk = key_switch_keygen(s2, sk, q, base=base, eta=eta, rng=rng)
    return sk, pk, rlk


def bfv_encrypt(
    msg_poly: List[int], pk: Tuple[List[int], List[int]], q: int, t: int, eta: int = 2, rng: random.Random | None = None
) -> BFVCt:
    p0, p1 = pk
    n = len(p0)
    u = sample_ternary(n, rng=rng)
    e1 = sample_cbd(n, eta=eta, rng=rng)
    e2 = sample_cbd(n, eta=eta, rng=rng)
    delta = q // t
    scaled = [(delta * (m % t)) % q for m in msg_poly]
    c0 = poly_add(poly_add(poly_mul_schoolbook(p0, u, q), e1, q), scaled, q)
    c1 = poly_add(poly_mul_schoolbook(p1, u, q), e2, q)
    return BFVCt(c0=c0, c1=c1, q=q, t=t)


def bfv_decrypt(ct: BFVCt, sk: List[int]) -> List[int]:
    raw = poly_add(ct.c0, poly_mul_schoolbook(ct.c1, sk, ct.q), ct.q)
    return [rounded_div(centered_mod(x, ct.q) * ct.t, ct.q) % ct.t for x in raw]


def bfv_add(ct1: BFVCt, ct2: BFVCt) -> BFVCt:
    return BFVCt(
        c0=poly_add(ct1.c0, ct2.c0, ct1.q),
        c1=poly_add(ct1.c1, ct2.c1, ct1.q),
        q=ct1.q,
        t=ct1.t,
    )


def bfv_add_plain(ct: BFVCt, msg_poly: List[int]) -> BFVCt:
    delta = ct.q // ct.t
    scaled = [(delta * (m % ct.t)) % ct.q for m in msg_poly]
    return BFVCt(c0=poly_add(ct.c0, scaled, ct.q), c1=list(ct.c1), q=ct.q, t=ct.t)


def bfv_mul_plain(ct: BFVCt, msg_poly: List[int]) -> BFVCt:
    m = [x % ct.t for x in msg_poly]
    return BFVCt(
        c0=poly_mul_schoolbook(ct.c0, m, ct.q),
        c1=poly_mul_schoolbook(ct.c1, m, ct.q),
        q=ct.q,
        t=ct.t,
    )


def bfv_mul(ct1: BFVCt, ct2: BFVCt, rlk: Tuple[int, list]) -> BFVCt:
    q, t = ct1.q, ct1.t
    c0_1 = [centered_mod(x, q) for x in ct1.c0]
    c1_1 = [centered_mod(x, q) for x in ct1.c1]
    c0_2 = [centered_mod(x, q) for x in ct2.c0]
    c1_2 = [centered_mod(x, q) for x in ct2.c1]

    d0_int = poly_mul_schoolbook(c0_1, c0_2, None)
    d1_int = poly_add(poly_mul_schoolbook(c0_1, c1_2, None), poly_mul_schoolbook(c1_1, c0_2, None))
    d2_int = poly_mul_schoolbook(c1_1, c1_2, None)

    d0 = [rounded_div(x * t, q) % q for x in d0_int]
    d1 = [rounded_div(x * t, q) % q for x in d1_int]
    d2 = [rounded_div(x * t, q) % q for x in d2_int]

    res = apply_key_switch(d0, d1, d2, rlk, q)
    return BFVCt(c0=res.c0, c1=res.c1, q=q, t=t)


def eval_cubic_polynomial(ct_x: BFVCt, a: int, b: int, c: int, d: int, rlk: Tuple[int, list]) -> BFVCt:
    n = len(ct_x.c0)
    def const_poly(val: int) -> List[int]:
        return [val % ct_x.t] + [0] * (n - 1)

    ct_x2 = bfv_mul(ct_x, ct_x, rlk)
    ct_x3 = bfv_mul(ct_x2, ct_x, rlk)
    term3 = bfv_mul_plain(ct_x3, const_poly(a))
    term2 = bfv_mul_plain(ct_x2, const_poly(b))
    term1 = bfv_mul_plain(ct_x, const_poly(c))
    out = bfv_add(bfv_add(term3, term2), term1)
    return bfv_add_plain(out, const_poly(d))
