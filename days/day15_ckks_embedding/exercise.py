"""Day 15 Exercise: CKKS Canonical Embedding & Precision Analysis."""

from __future__ import annotations

import cmath
import math
from typing import List

import numpy as np


def ckks_roots(n: int) -> List[complex]:
    """Return N/2 primitive roots of X^N + 1 in C ordered by exp(i * pi * (5^j mod 2N) / N)."""
    # TODO
    raise NotImplementedError


def canonical_encode(values: List[complex | float], n: int, scale: float) -> List[int]:
    """Encode <= N/2 values into length-N integer polynomial via inverse Vandermonde + scale rounding."""
    # TODO: Build all_roots = roots + [r.conjugate() for r in roots],
    # Vandermonde V[i, k] = all_roots[i]**k, solve V @ c = [values, conj(values)],
    # take real part, multiply by `scale`, and round to int.
    raise NotImplementedError


def canonical_decode(poly: List[int], n: int, scale: float) -> List[complex]:
    """Decode length-N integer polynomial back to N/2 complex slots divided by scale."""
    # TODO
    raise NotImplementedError


def encoding_max_error(values: List[float], n: int, scale: float) -> float:
    """Measure max |real(decode(encode(values))) - values|."""
    # TODO
    raise NotImplementedError
