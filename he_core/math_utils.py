"""Modular arithmetic, prime utilities, and noise sampling for lattice-based HE."""

from __future__ import annotations

import math
import random
from typing import List, Optional


def centered_mod(x: int, q: int) -> int:
    """Reduce integer x modulo q into the centered range [-q//2, (q-1)//2]."""
    r = x % q
    if r >= (q + 1) // 2:
        r -= q
    return r


def centered_mod_vec(vec: List[int], q: int) -> List[int]:
    """Apply centered_mod elementwise to a list of integers."""
    return [centered_mod(x, q) for x in vec]


def inv_mod(a: int, m: int) -> int:
    """Compute modular multiplicative inverse of a modulo m using Extended GCD."""
    g, x, _ = _egcd(a % m, m)
    if g != 1:
        raise ValueError(f"{a} has no inverse modulo {m} (gcd={g})")
    return x % m


def _egcd(a: int, b: int) -> tuple[int, int, int]:
    if a == 0:
        return b, 0, 1
    g, y, x = _egcd(b % a, a)
    return g, x - (b // a) * y, y


def is_prime(n: int) -> bool:
    """Deterministic trial-division primality test (sufficient for educational prime sizes)."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def find_primitive_2n_root(n: int, q: int) -> int:
    """Find a primitive 2n-th root of unity modulo prime q (requires q == 1 mod 2n)."""
    if not is_prime(q):
        raise ValueError(f"q={q} must be prime")
    if (q - 1) % (2 * n) != 0:
        raise ValueError(f"q-1={q - 1} must be divisible by 2n={2 * n}")

    # Factor q - 1 to find a generator g of Z_q^*
    phi = q - 1
    factors = set()
    tmp = phi
    d = 2
    while d * d <= tmp:
        while tmp % d == 0:
            factors.add(d)
            tmp //= d
        d += 1
    if tmp > 1:
        factors.add(tmp)

    for g in range(2, q):
        if all(pow(g, phi // f, q) != 1 for f in factors):
            psi = pow(g, phi // (2 * n), q)
            if pow(psi, n, q) == q - 1:
                return psi
    raise RuntimeError(f"Failed to find primitive 2n-th root of unity for n={n}, q={q}")


def sample_uniform(size: int, q: int, rng: Optional[random.Random] = None) -> List[int]:
    """Sample `size` uniform integers in [0, q - 1]."""
    r = rng if rng is not None else random
    return [r.randrange(q) for _ in range(size)]


def sample_ternary(size: int, rng: Optional[random.Random] = None, p_nonzero: float = 0.5) -> List[int]:
    """Sample `size` ternary coefficients in {-1, 0, 1}."""
    r = rng if rng is not None else random
    out: List[int] = []
    half_nz = p_nonzero / 2.0
    for _ in range(size):
        u = r.random()
        if u < half_nz:
            out.append(-1)
        elif u < p_nonzero:
            out.append(1)
        else:
            out.append(0)
    return out


def sample_cbd(size: int, eta: int = 2, rng: Optional[random.Random] = None) -> List[int]:
    """Sample `size` integers from Centered Binomial Distribution B_eta (variance = eta / 2)."""
    r = rng if rng is not None else random
    out: List[int] = []
    for _ in range(size):
        a = sum(r.getrandbits(1) for _ in range(eta))
        b = sum(r.getrandbits(1) for _ in range(eta))
        out.append(a - b)
    return out


def sample_gaussian(size: int, sigma: float = 3.2, rng: Optional[random.Random] = None) -> List[int]:
    """Sample `size` rounded Gaussian integers with standard deviation sigma."""
    r = rng if rng is not None else random
    return [int(round(r.gauss(0.0, sigma))) for _ in range(size)]


def rounded_div(num: int, den: int) -> int:
    """Exact nearest-integer division num / den (ties away from zero or half-up consistently)."""
    # Exact integer arithmetic avoiding float precision loss for large ints
    q, rem = divmod(abs(num), den)
    if 2 * rem >= den:
        q += 1
    return -q if (num < 0) ^ (den < 0) else q
