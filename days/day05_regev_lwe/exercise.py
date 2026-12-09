"""Day 05 Exercise: Regev LWE Encryption, Homomorphic Addition & Noise Budget."""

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
    """Sample ternary LWE secret key s in {-1, 0, 1}^n."""
    # TODO
    raise NotImplementedError


def lwe_keygen_pk(
    sk: List[int], m_samples: int, q: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[List[int]], List[int]]:
    """Generate Regev public key (A, b) where b = A*s + e (mod q)."""
    # TODO
    raise NotImplementedError


def lwe_encrypt_sk(m: int, sk: List[int], q: int, t: int, eta: int = 2, rng: random.Random | None = None) -> LWECt:
    """Secret-key LWE encryption of m mod t."""
    # TODO: delta = q // t, b = (<a, sk> + e + delta * (m % t)) % q.
    raise NotImplementedError


def lwe_encrypt_pk(
    m: int, pk: Tuple[List[List[int]], List[int]], q: int, t: int, rng: random.Random | None = None
) -> LWECt:
    """Public-key Regev LWE encryption using binary subset vector r in {0, 1}^m."""
    # TODO: a' = sum_{i: r_i=1} A[i] (mod q), b' = (sum_{i: r_i=1} b[i] + (q // t) * (m % t)) % q.
    raise NotImplementedError


def lwe_decrypt(ct: LWECt, sk: List[int]) -> int:
    """Decrypt LWE ciphertext back to integer in [0, t - 1]."""
    # TODO: phase = centered_mod(ct.b - <ct.a, sk>, ct.q); return rounded_div(phase * ct.t, ct.q) % ct.t.
    raise NotImplementedError


def lwe_add(ct1: LWECt, ct2: LWECt) -> LWECt:
    """Homomorphically add two LWE ciphertexts."""
    # TODO
    raise NotImplementedError


def measure_noise(ct: LWECt, sk: List[int], expected_m: int) -> int:
    """Return absolute error |phase - delta * expected_m| (mod q centered)."""
    # TODO
    raise NotImplementedError
