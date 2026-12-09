"""Day 06 Reference Solution."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.ntt import NTTContext
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


@dataclass
class RLWECt:
    c0: List[int]
    c1: List[int]
    q: int
    t: int


def _mul(a: List[int], b: List[int], q: int, ntt: NTTContext | None) -> List[int]:
    if ntt is not None and ntt.q == q and ntt.n == len(a):
        return ntt.mul(a, b)
    return poly_mul_schoolbook(a, b, q)


def rlwe_keygen(
    n: int, q: int, eta: int = 2, rng: random.Random | None = None, ntt: NTTContext | None = None
) -> Tuple[List[int], Tuple[List[int], List[int]]]:
    sk = sample_ternary(n, rng=rng)
    a = sample_uniform(n, q, rng=rng)
    e = sample_cbd(n, eta=eta, rng=rng)
    p0 = poly_add(poly_neg(_mul(a, sk, q, ntt), q), e, q)
    return sk, (p0, a)


def rlwe_encrypt_pk(
    msg_coeffs: List[int],
    pk: Tuple[List[int], List[int]],
    q: int,
    t: int,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> RLWECt:
    p0, p1 = pk
    n = len(p0)
    u = sample_ternary(n, rng=rng)
    e1 = sample_cbd(n, eta=eta, rng=rng)
    e2 = sample_cbd(n, eta=eta, rng=rng)
    delta = q // t
    scaled = [(delta * (m % t)) % q for m in msg_coeffs]
    c0 = poly_add(poly_add(_mul(p0, u, q, ntt), e1, q), scaled, q)
    c1 = poly_add(_mul(p1, u, q, ntt), e2, q)
    return RLWECt(c0=c0, c1=c1, q=q, t=t)


def rlwe_decrypt(ct: RLWECt, sk: List[int], ntt: NTTContext | None = None) -> List[int]:
    raw = poly_add(ct.c0, _mul(ct.c1, sk, ct.q, ntt), ct.q)
    return [rounded_div(centered_mod(x, ct.q) * ct.t, ct.q) % ct.t for x in raw]


def rlwe_add(ct1: RLWECt, ct2: RLWECt) -> RLWECt:
    if ct1.q != ct2.q or ct1.t != ct2.t:
        raise ValueError("Parameter mismatch")
    return RLWECt(
        c0=poly_add(ct1.c0, ct2.c0, ct1.q),
        c1=poly_add(ct1.c1, ct2.c1, ct1.q),
        q=ct1.q,
        t=ct1.t,
    )


def rlwe_mul_plain(ct: RLWECt, plain_poly: List[int], ntt: NTTContext | None = None) -> RLWECt:
    m = [x % ct.t for x in plain_poly]
    return RLWECt(
        c0=_mul(ct.c0, m, ct.q, ntt),
        c1=_mul(ct.c1, m, ct.q, ntt),
        q=ct.q,
        t=ct.t,
    )


def encrypted_inner_product(ct_x: RLWECt, weights: List[int], ntt: NTTContext | None = None) -> RLWECt:
    n = len(ct_x.c0)
    w_poly = [0] * n
    w_poly[0] = weights[0] % ct_x.t
    for i in range(1, n):
        w_poly[n - i] = (-weights[i]) % ct_x.t
    return rlwe_mul_plain(ct_x, w_poly, ntt=ntt)
