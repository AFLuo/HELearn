"""Day 03 Exercise: Negacyclic Number Theoretic Transform (NTT)."""

from __future__ import annotations

from typing import List

from he_core.math_utils import inv_mod


def find_primitive_2n_root(n: int, q: int) -> int:
    """Find a primitive 2n-th root of unity psi mod prime q (where q == 1 mod 2n)."""
    # TODO: Find a generator g of Z_q^* (or check candidate psi = g^((q-1)//(2n)) mod q)
    # such that pow(psi, n, q) == q - 1.
    raise NotImplementedError


def ntt_forward(poly: List[int], q: int, psi: int) -> List[int]:
    """Compute negacyclic forward NTT of length-N polynomial mod q."""
    # TODO:
    # 1. Twist poly[i] by psi^i mod q.
    # 2. Bit-reverse the twisted array.
    # 3. Run Cooley-Tukey butterflies using omega = (psi * psi) % q.
    raise NotImplementedError


def ntt_inverse(evals: List[int], q: int, psi: int) -> List[int]:
    """Compute negacyclic inverse NTT back to coefficient form mod q."""
    # TODO:
    # 1. Bit-reverse evals (if using Cooley-Tukey inverse with omega_inv).
    # 2. Run butterflies with omega_inv = inv_mod(psi*psi, q).
    # 3. Multiply by inv_mod(N, q) and untwist by psi_inv^i mod q.
    raise NotImplementedError


def ntt_mul(a: List[int], b: List[int], q: int, psi: int) -> List[int]:
    """Multiply two polynomials in Z_q[X]/(X^N + 1) in O(N log N) using NTT."""
    # TODO
    raise NotImplementedError
