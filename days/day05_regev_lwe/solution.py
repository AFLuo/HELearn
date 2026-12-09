"""Day 05 Reference Solution."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform


@dataclass
class LWECt:
    a: List[int]
    b: int
    q: int
    t: int


def lwe_keygen_sk(n: int, rng: random.Random | None = None) -> List[int]:
    return sample_ternary(n, rng=rng)


def lwe_keygen_pk(
    sk: List[int], m_samples: int, q: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[List[int]], List[int]]:
    n = len(sk)
    A: List[List[int]] = []
    b: List[int] = []
    e_vec = sample_cbd(m_samples, eta=eta, rng=rng)
    for i in range(m_samples):
        a_i = sample_uniform(n, q, rng=rng)
        dot = sum(x * y for x, y in zip(a_i, sk))
        A.append(a_i)
        b.append((dot + e_vec[i]) % q)
    return A, b


def lwe_encrypt_sk(m: int, sk: List[int], q: int, t: int, eta: int = 2, rng: random.Random | None = None) -> LWECt:
    a = sample_uniform(len(sk), q, rng=rng)
    e = sample_cbd(1, eta=eta, rng=rng)[0]
    delta = q // t
    dot = sum(x * y for x, y in zip(a, sk))
    b = (dot + e + delta * (m % t)) % q
    return LWECt(a=a, b=b, q=q, t=t)


def lwe_encrypt_pk(
    m: int, pk: Tuple[List[List[int]], List[int]], q: int, t: int, rng: random.Random | None = None
) -> LWECt:
    A, b_vec = pk
    m_samples = len(A)
    n = len(A[0])
    r_gen = rng if rng is not None else random
    r_bits = [r_gen.randint(0, 1) for _ in range(m_samples)]
    a_out = [0] * n
    b_out = 0
    for i, bit in enumerate(r_bits):
        if bit:
            for j in range(n):
                a_out[j] = (a_out[j] + A[i][j]) % q
            b_out = (b_out + b_vec[i]) % q
    delta = q // t
    b_out = (b_out + delta * (m % t)) % q
    return LWECt(a=a_out, b=b_out, q=q, t=t)


def lwe_decrypt(ct: LWECt, sk: List[int]) -> int:
    dot = sum(x * y for x, y in zip(ct.a, sk))
    phase = centered_mod(ct.b - dot, ct.q)
    return rounded_div(phase * ct.t, ct.q) % ct.t


def lwe_add(ct1: LWECt, ct2: LWECt) -> LWECt:
    if ct1.q != ct2.q or ct1.t != ct2.t:
        raise ValueError("Mismatched LWE parameters")
    return LWECt(
        a=[(x + y) % ct1.q for x, y in zip(ct1.a, ct2.a)],
        b=(ct1.b + ct2.b) % ct1.q,
        q=ct1.q,
        t=ct1.t,
    )


def measure_noise(ct: LWECt, sk: List[int], expected_m: int) -> int:
    dot = sum(x * y for x, y in zip(ct.a, sk))
    delta = ct.q // ct.t
    err = centered_mod(ct.b - dot - delta * (expected_m % ct.t), ct.q)
    return abs(err)
