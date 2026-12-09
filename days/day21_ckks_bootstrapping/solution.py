"""Day 21 Reference Solution."""

from __future__ import annotations

import math
from typing import Dict, List

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme


def fit_chebyshev_sin_mod(k_bound: int, degree: int) -> np.ndarray:
    bound = k_bound + 0.1
    xs = np.linspace(-bound, bound, max(200, 10 * degree))
    ys = np.sin(2.0 * math.pi * xs) / (2.0 * math.pi)
    cheb = np.polynomial.chebyshev.Chebyshev.fit(xs, ys, deg=degree, domain=[-bound, bound])
    return cheb.coef


def eval_chebyshev_mod(t: float, coeffs: np.ndarray, domain_bound: float) -> float:
    u = t / domain_bound
    if len(coeffs) == 0:
        return 0.0
    if len(coeffs) == 1:
        return float(coeffs[0])
    t0 = 1.0
    t1 = u
    acc = float(coeffs[0]) * t0 + float(coeffs[1]) * t1
    for c in coeffs[2:]:
        t2 = 2.0 * u * t1 - t0
        acc += float(c) * t2
        t0, t1 = t1, t2
    return acc


def ckks_linear_transform(
    matrix: np.ndarray,
    ct_vec: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
) -> CKKSCiphertext:
    d = ckks.slots
    acc: CKKSCiphertext | None = None
    for k in range(d):
        diag = [float(matrix[j, (j + k) % d]) for j in range(d)]
        v_rot = ct_vec if k == 0 else ckks.rotate(ct_vec, rot_keys[k])
        term = ckks.mul_plain(v_rot, diag, auto_rescale=True)
        acc = term if acc is None else ckks.add(acc, term)
    assert acc is not None
    return acc
