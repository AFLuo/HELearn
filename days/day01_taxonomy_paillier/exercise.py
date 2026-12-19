"""Day 01 Exercise: Paillier Additive Homomorphic Encryption & Encrypted Weighted Tallying."""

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
    """Generate Paillier public/secret keys from distinct primes p and q using g = n + 1."""
    # TODO: Compute n = p * q, n_sq = n * n, g = n + 1, lam = lcm(p - 1, q - 1), mu = inv_mod(lam, n).
    n = p * q
    n_sq = n * n
    g = n + 1
    lam = (p - 1) * (q - 1)
    mu = inv_mod(lam, n)
    pk = PaillierPK(n, n_sq, g)
    sk = PaillierSK(lam, mu)
    return (pk, sk)


def paillier_encrypt(m: int, pk: PaillierPK, rng: random.Random | None = None) -> int:
    """Encrypt integer m in [0, n - 1] under Paillier public key pk."""
    # TODO: Sample random r in [1, n - 1] with gcd(r, n) == 1.
    # Compute ((1 + m * n) * pow(r, n, n_sq)) % n_sq  (note: (1+n)^m == 1 + m*n mod n^2!).
    r = rng.randint(1, pk.n-1)
    while math.gcd(r, pk.n) != 1:
        r = rng.randint(1, pk.n-1)
    c = (1 + m * pk.n) * pow(r, pk.n, pk.n_sq) % pk.n_sq
    return c


def paillier_decrypt(c: int, pk: PaillierPK, sk: PaillierSK) -> int:
    """Decrypt Paillier ciphertext c back to integer in [0, n - 1]."""
    # TODO: Compute u = pow(c, sk.lam, pk.n_sq), L = (u - 1) // pk.n, return (L * sk.mu) % pk.n.
    c_pow = pow(c, sk.lam, pk.n_sq)
    L = (c_pow -1) // pk.n
    m = (L *sk.mu) % pk.n
    return m


def paillier_add(c1: int, c2: int, pk: PaillierPK) -> int:
    """Homomorphically add two encrypted integers: Enc(m1 + m2 mod n)."""
    # TODO
    return c1 * c2 % pk.n_sq


def paillier_scalar_mul(c: int, k: int, pk: PaillierPK) -> int:
    """Homomorphically multiply encrypted integer by plaintext scalar k >= 0."""
    # TODO
    return pow(c, k, pk.n_sq)
    


def paillier_rerandomize(c: int, pk: PaillierPK, rng: random.Random | None = None) -> int:
    """Rerandomize ciphertext c by multiplying with a fresh encryption of 0."""
    # TODO
    r = rng.randint(1, pk.n-1)
    while math.gcd(r, pk.n) != 1:
        r = rng.randint(1, pk.n-1)
    randomized_c = (c * pow(r, pk.n, pk.n_sq)) % pk.n_sq
    return randomized_c


def encrypted_weighted_tally(ciphertexts: List[int], weights: List[int], pk: PaillierPK) -> int:
    """Compute Enc(sum_i weights[i] * m_i mod n) without decrypting individual inputs."""
    # TODO
    weighted_c = []
    for c, w in zip(ciphertexts, weights):
        weighted_c.append(paillier_scalar_mul(c, w, pk))
    encrypted_sum = 1
    for c in weighted_c:
        encrypted_sum = paillier_add(encrypted_sum, c, pk)
    return encrypted_sum
