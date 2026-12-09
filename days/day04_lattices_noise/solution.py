"""Day 04 Reference Solution."""

from __future__ import annotations

import random
from typing import List, Tuple


def sample_cbd(size: int, eta: int = 2, rng: random.Random | None = None) -> List[int]:
    r = rng if rng is not None else random
    out: List[int] = []
    for _ in range(size):
        a = sum(r.getrandbits(1) for _ in range(eta))
        b = sum(r.getrandbits(1) for _ in range(eta))
        out.append(a - b)
    return out


def sample_rounded_gaussian(size: int, sigma: float = 3.2, rng: random.Random | None = None) -> List[int]:
    r = rng if rng is not None else random
    return [int(round(r.gauss(0.0, sigma))) for _ in range(size)]


def empirical_variance(samples: List[int]) -> float:
    n = len(samples)
    mean = sum(samples) / n
    return sum((x - mean) ** 2 for x in samples) / n


def _norm2(v: Tuple[int, int]) -> int:
    return v[0] * v[0] + v[1] * v[1]


def gauss_reduce_2d(u: Tuple[int, int], v: Tuple[int, int]) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    u_vec = (u[0], u[1])
    v_vec = (v[0], v[1])
    while True:
        if _norm2(v_vec) < _norm2(u_vec):
            u_vec, v_vec = v_vec, u_vec
        dot = u_vec[0] * v_vec[0] + u_vec[1] * v_vec[1]
        uu = _norm2(u_vec)
        mu = round(dot / uu)
        if mu == 0:
            return u_vec, v_vec
        v_vec = (v_vec[0] - mu * u_vec[0], v_vec[1] - mu * u_vec[1])


def babai_nearest_plane_2d(u: Tuple[int, int], v: Tuple[int, int], target: Tuple[int, int]) -> Tuple[int, int]:
    u_red, v_red = gauss_reduce_2d(u, v)
    det = u_red[0] * v_red[1] - u_red[1] * v_red[0]
    if det == 0:
        raise ValueError("Linearly dependent basis")
    c1 = (target[0] * v_red[1] - target[1] * v_red[0]) / det
    c2 = (u_red[0] * target[1] - u_red[1] * target[0]) / det
    z1 = round(c1)
    z2 = round(c2)
    return (z1 * u_red[0] + z2 * v_red[0], z1 * u_red[1] + z2 * v_red[1])
