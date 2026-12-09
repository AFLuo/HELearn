"""Day 27 Reference Solution."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


def threshold_keygen(
    num_parties: int, n: int, q: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[List[int]], Tuple[List[int], List[int]]]:
    a = sample_uniform(n, q, rng=rng)
    shares: List[List[int]] = []
    p0_sum = [0] * n
    for _ in range(num_parties):
        s_i = sample_ternary(n, rng=rng)
        e_i = sample_cbd(n, eta=eta, rng=rng)
        p0_i = poly_add(poly_neg(poly_mul_schoolbook(a, s_i, q), q), e_i, q)
        p0_sum = poly_add(p0_sum, p0_i, q)
        shares.append(s_i)
    return shares, (p0_sum, a)


def partial_decrypt(
    c1: List[int],
    s_i: List[int],
    q: int,
    smudge_bound: int,
    rng: random.Random | None = None,
) -> List[int]:
    r = rng if rng is not None else random
    n = len(c1)
    prod = poly_mul_schoolbook(c1, s_i, q)
    if smudge_bound <= 0:
        return prod
    e_smudge = [r.randint(-smudge_bound, smudge_bound) for _ in range(n)]
    return poly_add(prod, e_smudge, q)


def combine_partial_decrypts(
    c0: List[int], partials: List[List[int]], q: int, t: int
) -> List[int]:
    acc = list(c0)
    for p in partials:
        acc = poly_add(acc, p, q)
    return [rounded_div(centered_mod(x, q) * t, q) % t for x in acc]
