"""Day 04 Exercise: Noise Sampling (CBD & Gaussian) and 2D Lattice Reduction / CVP."""

from __future__ import annotations

import random
from typing import List, Tuple


def sample_cbd(size: int, eta: int = 2, rng: random.Random | None = None) -> List[int]:
    """Sample `size` integers from Centered Binomial Distribution B_eta."""
    # TODO: Each sample is sum(a_1..a_eta) - sum(b_1..b_eta) for random bits a_i, b_i in {0, 1}.
    raise NotImplementedError


def sample_rounded_gaussian(size: int, sigma: float = 3.2, rng: random.Random | None = None) -> List[int]:
    """Sample `size` rounded Gaussian integers with std dev sigma."""
    # TODO
    raise NotImplementedError


def empirical_variance(samples: List[int]) -> float:
    """Compute sample variance of integer list."""
    # TODO
    raise NotImplementedError


def gauss_reduce_2d(u: Tuple[int, int], v: Tuple[int, int]) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    """Run 2D Gauss lattice basis reduction, returning reduced basis (u_red, v_red) with ||u_red|| <= ||v_red||."""
    # TODO: While True: swap so ||u|| <= ||v||, compute mu = round(<u,v>/<u,u>),
    # if mu == 0 break, else v = v - mu * u.
    raise NotImplementedError


def babai_nearest_plane_2d(u: Tuple[int, int], v: Tuple[int, int], target: Tuple[int, int]) -> Tuple[int, int]:
    """Find lattice vector closest to `target` using reduced 2D basis (u, v) via Babai's rounding."""
    # TODO: Solve B * c = target in R^2 (using determinant of 2x2 matrix [u, v]),
    # round coefficients z = (round(c1), round(c2)), and return z1*u + z2*v.
    raise NotImplementedError
