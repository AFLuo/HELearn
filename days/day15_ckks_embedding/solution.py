"""Day 15 Reference Solution."""

from __future__ import annotations

import cmath
import math
from typing import List

import numpy as np


def ckks_roots(n: int) -> List[complex]:
    slots = n // 2
    return [cmath.exp(1j * math.pi * pow(5, j, 2 * n) / n) for j in range(slots)]


def _vander_matrix(n: int) -> np.ndarray:
    roots = ckks_roots(n)
    all_roots = roots + [r.conjugate() for r in roots]
    return np.array([[r**k for k in range(n)] for r in all_roots], dtype=np.complex128)


def canonical_encode(values: List[complex | float], n: int, scale: float) -> List[int]:
    slots = n // 2
    if len(values) > slots:
        raise ValueError(f"Too many values ({len(values)} > {slots})")
    padded = [complex(v) for v in values] + [0j] * (slots - len(values))
    full = np.array(padded + [v.conjugate() for v in padded], dtype=np.complex128)
    vander = _vander_matrix(n)
    coeffs = np.linalg.solve(vander, full)
    return [int(round(float(np.real(c)) * scale)) for c in coeffs]


def canonical_decode(poly: List[int], n: int, scale: float) -> List[complex]:
    slots = n // 2
    vander = _vander_matrix(n)[:slots]
    evals = vander @ np.array(poly, dtype=np.float64)
    return [complex(v / scale) for v in evals]


def encoding_max_error(values: List[float], n: int, scale: float) -> float:
    poly = canonical_encode(values, n, scale)
    dec = canonical_decode(poly, n, scale)
    return max(abs(dec[i].real - values[i]) for i in range(len(values)))
