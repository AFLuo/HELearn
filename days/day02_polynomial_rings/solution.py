"""Day 02 Reference Solution."""

from __future__ import annotations

from typing import List


def centered_mod(x: int, q: int) -> int:
    r = x % q
    if r >= (q + 1) // 2:
        r -= q
    return r


def poly_inf_norm(poly: List[int], q: int | None = None) -> int:
    if not poly:
        return 0
    if q is None:
        return max(abs(c) for c in poly)
    return max(abs(centered_mod(c, q)) for c in poly)


def negacyclic_mul(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    n = len(a)
    if len(b) != n:
        raise ValueError("Polynomials must have identical length N")
    res = [0] * n
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            idx = i + j
            if idx < n:
                res[idx] += ai * bj
            else:
                res[idx - n] -= ai * bj
    if q is not None:
        return [c % q for c in res]
    return res


def encode_for_inner_product(b: List[int], q: int) -> List[int]:
    n = len(b)
    out = [0] * n
    out[0] = b[0] % q
    for i in range(1, n):
        out[n - i] = (-b[i]) % q
    return out
