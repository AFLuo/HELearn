"""Day 07 Reference Solution."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, sample_cbd, sample_uniform
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook, poly_neg, poly_scalar_mul


def lsb_encrypt(
    msg_poly: List[int], sk: List[int], q: int, t: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[int], List[int]]:
    n = len(sk)
    a = sample_uniform(n, q, rng=rng)
    e = sample_cbd(n, eta=eta, rng=rng)
    te = poly_scalar_mul(e, t, q)
    m = [x % t for x in msg_poly]
    c0 = poly_add(poly_add(poly_neg(poly_mul_schoolbook(a, sk, q), q), te, q), m, q)
    return c0, a


def tensor_mul(
    ct1: Tuple[List[int], List[int]], ct2: Tuple[List[int], List[int]], q: int
) -> Tuple[List[int], List[int], List[int]]:
    c0_1, c1_1 = ct1
    c0_2, c1_2 = ct2
    d0 = poly_mul_schoolbook(c0_1, c0_2, q)
    d1 = poly_add(poly_mul_schoolbook(c0_1, c1_2, q), poly_mul_schoolbook(c1_1, c0_2, q), q)
    d2 = poly_mul_schoolbook(c1_1, c1_2, q)
    return d0, d1, d2


def decrypt_deg2(ct_deg2: Tuple[List[int], List[int], List[int]], sk: List[int], q: int, t: int) -> List[int]:
    d0, d1, d2 = ct_deg2
    s2 = poly_mul_schoolbook(sk, sk, q)
    raw = poly_add(d0, poly_add(poly_mul_schoolbook(d1, sk, q), poly_mul_schoolbook(d2, s2, q), q), q)
    return [centered_mod(x, q) % t for x in raw]


def deg2_noise_norm(ct_deg2: Tuple[List[int], List[int], List[int]], sk: List[int], q: int) -> int:
    d0, d1, d2 = ct_deg2
    s2 = poly_mul_schoolbook(sk, sk, q)
    raw = poly_add(d0, poly_add(poly_mul_schoolbook(d1, sk, q), poly_mul_schoolbook(d2, s2, q), q), q)
    return poly_inf_norm(raw, q)
