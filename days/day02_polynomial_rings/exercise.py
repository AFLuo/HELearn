"""Day 02 Exercise: Quotient Rings R_q = Z_q[X]/(X^N + 1) & Coefficient Inner-Product Packing."""

from __future__ import annotations

from typing import List


def centered_mod(x: int, q: int) -> int:
    """Map x mod q into centered interval [-(q//2), (q-1)//2] (or [-q//2, q//2-1] if q even)."""
    # TODO
    raise NotImplementedError


def poly_inf_norm(poly: List[int], q: int | None = None) -> int:
    """Return infinity norm max_i |coeff_i| (centered mod q if q is provided)."""
    # TODO
    raise NotImplementedError


def negacyclic_mul(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    """Multiply polynomials a, b in Z[X]/(X^N + 1) (or mod q if q is given)."""
    # TODO: Remember X^N == -1 mod (X^N + 1)!
    raise NotImplementedError


def encode_for_inner_product(b: List[int], q: int) -> List[int]:
    """Encode vector b into polynomial B(X) so that (A(X)*B(X))[0] == sum(a_i * b_i) mod q."""
    # TODO: B_0 = b_0, and for i in 1..N-1: B_{N-i} = -b_i mod q.
    raise NotImplementedError
