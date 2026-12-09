"""Day 03 Reference Solution."""

from __future__ import annotations

from typing import List

from he_core.math_utils import find_primitive_2n_root as _core_find_root
from he_core.math_utils import inv_mod


def find_primitive_2n_root(n: int, q: int) -> int:
    return _core_find_root(n, q)


def _bit_reverse_copy(a: List[int]) -> List[int]:
    n = len(a)
    bits = n.bit_length() - 1
    out = [0] * n
    for i in range(n):
        rev = int(f"{i:0{bits}b}"[::-1], 2) if bits > 0 else 0
        out[rev] = a[i]
    return out


def ntt_forward(poly: List[int], q: int, psi: int) -> List[int]:
    n = len(poly)
    omega = (psi * psi) % q
    twisted = [0] * n
    p_pow = 1
    for i in range(n):
        twisted[i] = (poly[i] * p_pow) % q
        p_pow = (p_pow * psi) % q

    a = _bit_reverse_copy(twisted)
    length = 2
    while length <= n:
        half = length // 2
        w_step = pow(omega, n // length, q)
        for start in range(0, n, length):
            w = 1
            for j in range(half):
                u = a[start + j]
                v = (a[start + j + half] * w) % q
                a[start + j] = (u + v) % q
                a[start + j + half] = (u - v) % q
                w = (w * w_step) % q
        length *= 2
    return a


def ntt_inverse(evals: List[int], q: int, psi: int) -> List[int]:
    n = len(evals)
    psi_inv = inv_mod(psi, q)
    omega_inv = (psi_inv * psi_inv) % q
    n_inv = inv_mod(n, q)

    a = _bit_reverse_copy(evals)
    length = 2
    while length <= n:
        half = length // 2
        w_step = pow(omega_inv, n // length, q)
        for start in range(0, n, length):
            w = 1
            for j in range(half):
                u = a[start + j]
                v = (a[start + j + half] * w) % q
                a[start + j] = (u + v) % q
                a[start + j + half] = (u - v) % q
                w = (w * w_step) % q
        length *= 2

    out = [0] * n
    p_inv_pow = 1
    for i in range(n):
        out[i] = (a[i] * n_inv * p_inv_pow) % q
        p_inv_pow = (p_inv_pow * psi_inv) % q
    return out


def ntt_mul(a: List[int], b: List[int], q: int, psi: int) -> List[int]:
    fa = ntt_forward(a, q, psi)
    fb = ntt_forward(b, q, psi)
    fc = [(x * y) % q for x, y in zip(fa, fb)]
    return ntt_inverse(fc, q, psi)
