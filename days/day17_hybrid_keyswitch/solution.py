"""Day 17 Reference Solution."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg, poly_scalar_mul
from he_core.rlwe import balanced_digit_decompose, gadget_ell


def hybrid_ksk_gen(
    s_old: List[int],
    s_new: List[int],
    Q: int,
    P: int,
    base: int,
    eta: int = 2,
    rng: random.Random | None = None,
) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
    n = len(s_new)
    PQ = P * Q
    ell = gadget_ell(base, Q)
    ksk: List[Tuple[List[int], List[int]]] = []
    power = 1
    for _ in range(ell):
        a = sample_uniform(n, PQ, rng=rng)
        e = sample_cbd(n, eta=eta, rng=rng)
        a_s = poly_mul_schoolbook(a, s_new, PQ)
        term = poly_scalar_mul(s_old, (P * power) % PQ, PQ)
        k0 = poly_add(poly_add(poly_neg(a_s, PQ), e, PQ), term, PQ)
        ksk.append((k0, a))
        power = (power * base) % PQ
    return base, ksk


def hybrid_key_switch(
    c0_base: List[int],
    c1_base: List[int],
    to_switch: List[int],
    ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    Q: int,
    P: int,
) -> Tuple[List[int], List[int]]:
    base, ksk = ksk_bundle
    PQ = P * Q
    n = len(to_switch)
    digits = balanced_digit_decompose(to_switch, base, Q, ell=len(ksk))

    acc0 = [0] * n
    acc1 = [0] * n
    for d_i, (k0_i, k1_i) in zip(digits, ksk):
        d_mod = [x % PQ for x in d_i]
        acc0 = poly_add(acc0, poly_mul_schoolbook(d_mod, k0_i, PQ), PQ)
        acc1 = poly_add(acc1, poly_mul_schoolbook(d_mod, k1_i, PQ), PQ)

    # ModDown: round(centered_mod(x, PQ) / P) % Q
    down0 = [rounded_div(centered_mod(x, PQ), P) % Q for x in acc0]
    down1 = [rounded_div(centered_mod(x, PQ), P) % Q for x in acc1]

    return poly_add(c0_base, down0, Q), poly_add(c1_base, down1, Q)
