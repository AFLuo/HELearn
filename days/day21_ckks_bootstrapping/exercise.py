"""Day 21 Exercise: Core Components of CKKS Bootstrapping (EvalMod & CoeffToSlot)."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme


def fit_chebyshev_sin_mod(k_bound: int, degree: int) -> np.ndarray:
    """Fit Chebyshev series approximating f(t) = sin(2*pi*t) / (2*pi) on [-k_bound - 0.1, k_bound + 0.1].

    Returns Chebyshev coefficients c_0..c_degree in the Chebyshev basis T_k on [a, b] = [-B, B].
    Hint: numpy.polynomial.chebyshev.Chebyshev.fit(xs, ys, deg=degree, domain=[-B, B]).
    """
    # TODO
    raise NotImplementedError


def eval_chebyshev_mod(t: float, coeffs: np.ndarray, domain_bound: float) -> float:
    """Evaluate Chebyshev series with `coeffs` at `t` mapped from [-domain_bound, domain_bound] to [-1, 1]."""
    # TODO: Use recurrence T_0(u)=1, T_1(u)=u, T_k(u)=2*u*T_{k-1}(u) - T_{k-2}(u) where u = t / domain_bound.
    raise NotImplementedError


def ckks_linear_transform(
    matrix: np.ndarray,
    ct_vec: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
) -> CKKSCiphertext:
    """Apply real d x d linear transform (used in CoeffToSlot / SlotToCoeff) via Halevi-Shoup diagonals."""
    # TODO: Compute d diagonals of `matrix` (d = ckks.slots), rotate ct_vec by k,
    # multiply by plaintext diagonal, and accumulate!
    raise NotImplementedError
