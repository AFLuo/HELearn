"""Day 07 Exercise: Degree-2 Ciphertext Tensoring & Noise Tracking."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.math_utils import centered_mod, sample_cbd, sample_uniform
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook, poly_neg, poly_scalar_mul


def lsb_encrypt(
    msg_poly: List[int], sk: List[int], q: int, t: int, eta: int = 2, rng: random.Random | None = None
) -> Tuple[List[int], List[int]]:
    """Encrypt msg_poly in LSB: c0 + c1*s = msg_poly + t*e (mod q)."""
    # TODO
    raise NotImplementedError


def tensor_mul(
    ct1: Tuple[List[int], List[int]], ct2: Tuple[List[int], List[int]], q: int
) -> Tuple[List[int], List[int], List[int]]:
    """Multiply two degree-1 ciphertexts into a degree-2 ciphertext (d0, d1, d2) mod q."""
    # TODO: d0 = c0*c0', d1 = c0*c1' + c1*c0', d2 = c1*c1' mod (X^N+1, q).
    raise NotImplementedError


def decrypt_deg2(ct_deg2: Tuple[List[int], List[int], List[int]], sk: List[int], q: int, t: int) -> List[int]:
    """Decrypt (d0, d1, d2) using (1, sk, sk^2) and reduce centered mod q then mod t."""
    # TODO
    raise NotImplementedError


def deg2_noise_norm(ct_deg2: Tuple[List[int], List[int], List[int]], sk: List[int], q: int) -> int:
    """Measure ||centered_mod(d0 + d1*s + d2*s^2, q)||_inf."""
    # TODO
    raise NotImplementedError
