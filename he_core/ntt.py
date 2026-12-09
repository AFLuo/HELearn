"""Negacyclic Number Theoretic Transform (NTT) over Z_q[X]/(X^N + 1)."""

from __future__ import annotations

from typing import List

from .math_utils import find_primitive_2n_root, inv_mod


def _bit_reverse_copy(a: List[int]) -> List[int]:
    n = len(a)
    bits = n.bit_length() - 1
    out = [0] * n
    for i in range(n):
        rev = int(f"{i:0{bits}b}"[::-1], 2) if bits > 0 else 0
        out[rev] = a[i]
    return out


class NTTContext:
    """Precomputed NTT tables for R_q = Z_q[X]/(X^N + 1) with N=2^k and q == 1 (mod 2N)."""

    def __init__(self, n: int, q: int, psi: int | None = None) -> None:
        if n <= 0 or (n & (n - 1)) != 0:
            raise ValueError(f"N={n} must be a positive power of 2")
        self.n = n
        self.q = q
        self.psi = psi if psi is not None else find_primitive_2n_root(n, q)
        self.psi_inv = inv_mod(self.psi, q)
        self.omega = (self.psi * self.psi) % q
        self.omega_inv = inv_mod(self.omega, q)
        self.n_inv = inv_mod(n, q)

        self.psi_powers = [1] * n
        self.psi_inv_powers = [1] * n
        for i in range(1, n):
            self.psi_powers[i] = (self.psi_powers[i - 1] * self.psi) % q
            self.psi_inv_powers[i] = (self.psi_inv_powers[i - 1] * self.psi_inv) % q

    def forward(self, poly: List[int]) -> List[int]:
        """Compute negacyclic NTT of length-N polynomial mod q."""
        if len(poly) != self.n:
            raise ValueError(f"Expected length {self.n}, got {len(poly)}")
        q = self.q
        n = self.n
        # Twist by psi^i to convert negacyclic convolution into cyclic convolution
        twisted = [(poly[i] * self.psi_powers[i]) % q for i in range(n)]
        a = _bit_reverse_copy(twisted)

        length = 2
        while length <= n:
            half = length // 2
            w_step = pow(self.omega, n // length, q)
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

    def inverse(self, evals: List[int]) -> List[int]:
        """Compute inverse negacyclic NTT back to coefficient form mod q."""
        if len(evals) != self.n:
            raise ValueError(f"Expected length {self.n}, got {len(evals)}")
        q = self.q
        n = self.n
        a = _bit_reverse_copy(evals)

        length = 2
        while length <= n:
            half = length // 2
            w_step = pow(self.omega_inv, n // length, q)
            for start in range(0, n, length):
                w = 1
                for j in range(half):
                    u = a[start + j]
                    v = (a[start + j + half] * w) % q
                    a[start + j] = (u + v) % q
                    a[start + j + half] = (u - v) % q
                    w = (w * w_step) % q
            length *= 2

        return [(a[i] * self.n_inv * self.psi_inv_powers[i]) % q for i in range(n)]

    def mul(self, a: List[int], b: List[int]) -> List[int]:
        """Multiply two polynomials in Z_q[X]/(X^N + 1) using NTT."""
        fa = self.forward(a)
        fb = self.forward(b)
        fc = [(x * y) % self.q for x, y in zip(fa, fb)]
        return self.inverse(fc)
