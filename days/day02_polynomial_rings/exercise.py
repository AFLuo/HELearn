"""Day 02 Exercise: Quotient Rings R_q = Z_q[X]/(X^N + 1) & Coefficient Inner-Product Packing."""

from __future__ import annotations

from typing import List

# centered_mod is only used in computing the norm of a polynomial, so the ring outputs expect the coefficients to be mod q.

def centered_mod(x: int, q: int) -> int:
    """Map x mod q into centered interval [-(q//2), (q-1)//2] (or [-q//2, q//2-1] if q even)."""
    # TODO
    r = x % q
    if r < (q // 2 + q % 2):
        return r
    else:   
        return r - q


def poly_inf_norm(poly: List[int], q: int | None = None) -> int:
    """Return infinity norm max_i |coeff_i| (centered mod q if q is provided)."""
    # TODO
    if q is not None:
        poly = [centered_mod(c, q) for c in poly]
    return max(abs(c) for c in poly)


def negacyclic_mul(a: List[int], b: List[int], q: int | None = None) -> List[int]:
    """Multiply polynomials a, b in Z[X]/(X^N + 1) (or mod q if q is given)."""
    # TODO: Remember X^N == -1 mod (X^N + 1)!
    if q is not None:
        a_prime = [c % q for c in a]
        b_prime = [c % q for c in b]
    else:
        a_prime = a
        b_prime = b
    c = [0, ] * len(a)
    for i in range(len(a)):
        # c[i] is the convolution of all indices before i subtracted by the convolution of all indices after i (negacyclic).
        for j in range(len(a)):
            k = (i - j) % len(a)
            if i >= j:
                c[i] += a_prime[j] * b_prime[k]
            else:
                c[i] -= a_prime[j] * b_prime[k]
    if q is not None:
        c = [c_i % q for c_i in c]
    return c



def encode_for_inner_product(b: List[int], q: int) -> List[int]:
    """Encode vector b into polynomial B(X) so that (A(X)*B(X))[0] == sum(a_i * b_i) mod q."""
    # TODO: B_0 = b_0, and for i in 1..N-1: B_{N-i} = -b_i mod q.
    B = [0] * len(b)
    B[0] = b[0] % q
    for i in range(1, len(b)):
        B[len(b) - i] = (-b[i]) % q
    return B
