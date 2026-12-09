"""Day 01 Reference Solution: Paillier Additive Homomorphic Encryption."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import inv_mod


@dataclass
class PaillierPK:
    n: int
    n_sq: int
    g: int


@dataclass
class PaillierSK:
    lam: int
    mu: int


def paillier_keygen(p: int, q: int) -> Tuple[PaillierPK, PaillierSK]:
    n = p * q
    n_sq = n * n
    lam = math.lcm(p - 1, q - 1)
    mu = inv_mod(lam, n)
    return PaillierPK(n=n, n_sq=n_sq, g=n + 1), PaillierSK(lam=lam, mu=mu)


def _sample_coprime(n: int, rng: random.Random | None = None) -> int:
    r_gen = rng if rng is not None else random
    while True:
        r = r_gen.randrange(1, n)
        if math.gcd(r, n) == 1:
            return r


def paillier_encrypt(m: int, pk: PaillierPK, rng: random.Random | None = None) -> int:
    m_mod = m % pk.n
    r = _sample_coprime(pk.n, rng)
    gm = (1 + m_mod * pk.n) % pk.n_sq
    rn = pow(r, pk.n, pk.n_sq)
    return (gm * rn) % pk.n_sq


def paillier_decrypt(c: int, pk: PaillierPK, sk: PaillierSK) -> int:
    u = pow(c, sk.lam, pk.n_sq)
    l_val = (u - 1) // pk.n
    return (l_val * sk.mu) % pk.n


def paillier_add(c1: int, c2: int, pk: PaillierPK) -> int:
    return (c1 * c2) % pk.n_sq


def paillier_scalar_mul(c: int, k: int, pk: PaillierPK) -> int:
    return pow(c, k % pk.n, pk.n_sq)


def paillier_rerandomize(c: int, pk: PaillierPK, rng: random.Random | None = None) -> int:
    r = _sample_coprime(pk.n, rng)
    return (c * pow(r, pk.n, pk.n_sq)) % pk.n_sq


def encrypted_weighted_tally(ciphertexts: List[int], weights: List[int], pk: PaillierPK) -> int:
    if len(ciphertexts) != len(weights):
        raise ValueError("ciphertexts and weights must have the same length")
    acc = 1
    for c, w in zip(ciphertexts, weights):
        acc = paillier_add(acc, paillier_scalar_mul(c, w, pk), pk)
    return acc
