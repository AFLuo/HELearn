"""Polynomial arithmetic over R = Z[X]/(X^N + 1) and R_q = Z_q[X]/(X^N + 1)."""

from __future__ import annotations

from typing import List

from .math_utils import centered_mod


def poly_add(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    """Add two polynomials of the same degree N, optionally mod q."""
    if len(a) != len(b):
        raise ValueError(f"Degree mismatch: {len(a)} vs {len(b)}")
    if q is None:
        return [x + y for x, y in zip(a, b)]
    return [(x + y) % q for x, y in zip(a, b)]


def poly_sub(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    """Subtract polynomial b from a, optionally mod q."""
    if len(a) != len(b):
        raise ValueError(f"Degree mismatch: {len(a)} vs {len(b)}")
    if q is None:
        return [x - y for x, y in zip(a, b)]
    return [(x - y) % q for x, y in zip(a, b)]


def poly_neg(a: List[int], q: int | None = None) -> List[int]:
    """Negate polynomial a, optionally mod q."""
    if q is None:
        return [-x for x in a]
    return [(-x) % q for x in a]


def poly_scalar_mul(a: List[int], s: int, q: int | None = None) -> List[int]:
    """Multiply polynomial a by integer scalar s, optionally mod q."""
    if q is None:
        return [x * s for x in a]
    return [(x * s) % q for x in a]


def poly_mul_schoolbook(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    """Negacyclic polynomial multiplication in Z[X]/(X^N + 1) or R_q."""
    n = len(a)
    if len(b) != n:
        raise ValueError(f"Degree mismatch: {len(a)} vs {len(b)}")
    res = [0] * n
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            idx = i + j
            if idx < n:
                res[idx] += ai * bj
            else:
                res[idx - n] -= ai * bj
    if q is not None:
        res = [x % q for x in res]
    return res


def poly_automorphism(a: List[int], k: int, q: int | None = None) -> List[int]:
    """Apply Galois automorphism sigma_k: X -> X^k mod (X^N + 1) for odd k."""
    n = len(a)
    if k % 2 == 0:
        raise ValueError(f"Automorphism index k={k} must be odd (coprime to 2N={2 * n})")
    res = [0] * n
    two_n = 2 * n
    for i, coeff in enumerate(a):
        exp = (i * k) % two_n
        if exp < n:
            res[exp] += coeff
        else:
            res[exp - n] -= coeff
    if q is not None:
        res = [x % q for x in res]
    return res


def poly_inf_norm(a: List[int], q: int | None = None) -> int:
    """Infinity norm of polynomial coefficients (centered mod q if q is given)."""
    if not a:
        return 0
    if q is None:
        return max(abs(x) for x in a)
    return max(abs(centered_mod(x, q)) for x in a)
