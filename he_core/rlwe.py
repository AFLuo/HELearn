"""RLWE encryption, gadget decomposition, key switching, relinearization, and rotations."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

from .math_utils import centered_mod, sample_cbd, sample_ternary, sample_uniform
from .ntt import NTTContext
from .poly import poly_add, poly_automorphism, poly_mul_schoolbook, poly_neg, poly_scalar_mul


def balanced_digit_decompose(poly: List[int], base: int, q: int, ell: int | None = None) -> List[List[int]]:
    """Decompose polynomial mod q into `ell` polynomials with digits in [-(base//2), base//2]."""
    if base < 2:
        raise ValueError("base must be >= 2")
    if ell is None:
        # Ensure representable positive range covers q//2 (positive digits up to (base-1)//2)
        pos_max = (base - 1) // 2
        if pos_max == 0:
            pos_max = 1
        ell = 1
        max_repr = pos_max
        while max_repr < (q // 2):
            ell += 1
            max_repr = max_repr * base + pos_max

    n = len(poly)
    digits = [[0] * n for _ in range(ell)]
    half_b = (base + 1) // 2
    for j in range(n):
        cur = centered_mod(poly[j], q)
        for i in range(ell):
            rem = cur % base
            if rem >= half_b:
                rem -= base
            digits[i][j] = rem
            cur = (cur - rem) // base
    return digits


def gadget_ell(base: int, q: int) -> int:
    """Minimum number of balanced base-B digits needed to represent [-q//2, q//2]."""
    pos_max = (base - 1) // 2
    if pos_max == 0:
        pos_max = 1
    ell = 1
    max_repr = pos_max
    while max_repr < (q // 2):
        ell += 1
        max_repr = max_repr * base + pos_max
    return ell


@dataclass
class RLWECiphertext:
    c0: List[int]
    c1: List[int]
    q: int


def rlwe_mul(a: List[int], b: List[int], q: int, ntt: NTTContext | None = None) -> List[int]:
    """Multiply polynomials in R_q using NTT if available, else schoolbook."""
    if ntt is not None and ntt.q == q and ntt.n == len(a):
        return ntt.mul(a, b)
    return poly_mul_schoolbook(a, b, q)


def rlwe_keygen_sk(n: int, rng: random.Random | None = None) -> List[int]:
    """Sample ternary secret key s in R."""
    return sample_ternary(n, rng=rng)


def rlwe_keygen_pk(
    sk: List[int],
    q: int,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> Tuple[List[int], List[int]]:
    """Generate public key pk = (-a*s + e, a) mod q."""
    n = len(sk)
    a = sample_uniform(n, q, rng=rng)
    e = sample_cbd(n, eta=eta, rng=rng)
    a_s = rlwe_mul(a, sk, q, ntt)
    p0 = poly_add(poly_neg(a_s, q), e, q)
    return p0, a


def rlwe_encrypt_sk(
    msg_scaled: List[int],
    sk: List[int],
    q: int,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> RLWECiphertext:
    """Secret-key RLWE encryption: c0 = -a*s + e + msg_scaled, c1 = a (mod q)."""
    n = len(sk)
    a = sample_uniform(n, q, rng=rng)
    e = sample_cbd(n, eta=eta, rng=rng)
    a_s = rlwe_mul(a, sk, q, ntt)
    c0 = poly_add(poly_add(poly_neg(a_s, q), e, q), msg_scaled, q)
    return RLWECiphertext(c0=c0, c1=a, q=q)


def rlwe_encrypt_pk(
    msg_scaled: List[int],
    pk: Tuple[List[int], List[int]],
    q: int,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> RLWECiphertext:
    """Public-key RLWE encryption."""
    p0, p1 = pk
    n = len(p0)
    u = sample_ternary(n, rng=rng)
    e1 = sample_cbd(n, eta=eta, rng=rng)
    e2 = sample_cbd(n, eta=eta, rng=rng)
    c0 = poly_add(poly_add(rlwe_mul(p0, u, q, ntt), e1, q), msg_scaled, q)
    c1 = poly_add(rlwe_mul(p1, u, q, ntt), e2, q)
    return RLWECiphertext(c0=c0, c1=c1, q=q)


def rlwe_decrypt_raw(ct: RLWECiphertext, sk: List[int], ntt: NTTContext | None = None) -> List[int]:
    """Compute centered phase c0 + c1*s mod q."""
    c1_s = rlwe_mul(ct.c1, sk, ct.q, ntt)
    raw = poly_add(ct.c0, c1_s, ct.q)
    return [centered_mod(x, ct.q) for x in raw]


def key_switch_keygen(
    s_old: List[int],
    s_new: List[int],
    q: int,
    base: int = 16,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
    """Generate gadget key-switching key from s_old to s_new mod q."""
    n = len(s_new)
    ell = gadget_ell(base, q)
    ksk: List[Tuple[List[int], List[int]]] = []
    power = 1
    for _ in range(ell):
        a = sample_uniform(n, q, rng=rng)
        e = sample_cbd(n, eta=eta, rng=rng)
        a_s = rlwe_mul(a, s_new, q, ntt)
        term = poly_scalar_mul(s_old, power, q)
        k0 = poly_add(poly_add(poly_neg(a_s, q), e, q), term, q)
        ksk.append((k0, a))
        power = (power * base) % q
    return base, ksk


def apply_key_switch(
    c0_base: List[int],
    c1_base: List[int],
    to_switch: List[int],
    ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
    q: int,
    ntt: NTTContext | None = None,
) -> RLWECiphertext:
    """Switch `to_switch * s_old` into `(c0', c1')` under `s_new`."""
    base, ksk = ksk_bundle
    digits = balanced_digit_decompose(to_switch, base, q, ell=len(ksk))
    c0 = list(c0_base)
    c1 = list(c1_base)
    for d_i, (k0_i, k1_i) in zip(digits, ksk):
        d_mod = [x % q for x in d_i]
        c0 = poly_add(c0, rlwe_mul(d_mod, k0_i, q, ntt), q)
        c1 = poly_add(c1, rlwe_mul(d_mod, k1_i, q, ntt), q)
    return RLWECiphertext(c0=c0, c1=c1, q=q)


def apply_automorphism_ct(
    ct: RLWECiphertext,
    k: int,
    rot_key: Tuple[int, List[Tuple[List[int], List[int]]]],
    ntt: NTTContext | None = None,
) -> RLWECiphertext:
    """Apply Galois automorphism sigma_k and key-switch back to original secret key."""
    c0_rot = poly_automorphism(ct.c0, k, ct.q)
    c1_rot = poly_automorphism(ct.c1, k, ct.q)
    zeros = [0] * len(c0_rot)
    return apply_key_switch(c0_rot, zeros, c1_rot, rot_key, ct.q, ntt=ntt)
