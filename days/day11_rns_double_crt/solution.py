"""Day 11 Reference Solution."""

from __future__ import annotations

import math
from typing import List

from he_core.math_utils import centered_mod, inv_mod
from he_core.ntt import NTTContext


def to_rns(poly: List[int], primes: List[int]) -> List[List[int]]:
    return [[c % p for c in poly] for p in primes]


def from_rns_crt(limbs: List[List[int]], primes: List[int]) -> List[int]:
    Q = math.prod(primes)
    n = len(limbs[0])
    q_hats = [Q // p for p in primes]
    invs = [inv_mod(qh, p) for qh, p in zip(q_hats, primes)]
    out = [0] * n
    for j in range(n):
        acc = 0
        for i in range(len(primes)):
            acc += limbs[i][j] * q_hats[i] * invs[i]
        out[j] = centered_mod(acc % Q, Q)
    return out


def rns_add(limbs_a: List[List[int]], limbs_b: List[List[int]], primes: List[int]) -> List[List[int]]:
    return [
        [(a + b) % p for a, b in zip(la, lb)]
        for la, lb, p in zip(limbs_a, limbs_b, primes)
    ]


def rns_mul_double_crt(
    limbs_a: List[List[int]], limbs_b: List[List[int]], ntt_contexts: List[NTTContext]
) -> List[List[int]]:
    return [ntt.mul(la, lb) for la, lb, ntt in zip(limbs_a, limbs_b, ntt_contexts)]


def rns_rescale_last_prime(limbs: List[List[int]], primes: List[int]) -> List[List[int]]:
    p_last = primes[-1]
    last_limb = limbs[-1]
    r_centered = [centered_mod(x, p_last) for x in last_limb]
    out: List[List[int]] = []
    for i in range(len(primes) - 1):
        p_i = primes[i]
        inv_p = inv_mod(p_last, p_i)
        out.append([((x - r) * inv_p) % p_i for x, r in zip(limbs[i], r_centered)])
    return out
