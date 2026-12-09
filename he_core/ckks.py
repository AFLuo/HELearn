"""Reference CKKS approximate HE scheme with Canonical Embedding, Rescaling, and Rotations."""

from __future__ import annotations

import cmath
import math
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from .poly import poly_add, poly_automorphism, poly_mul_schoolbook, poly_neg, poly_scalar_mul, poly_sub
from .rlwe import balanced_digit_decompose, gadget_ell


@dataclass
class CKKSCiphertext:
    c0: List[int]
    c1: List[int]
    level: int
    q: int
    scale: float


class CKKSScheme:
    """Reference CKKS over R_{q_l} with N/2 complex slots and canonical embedding."""

    def __init__(
        self,
        n: int = 16,
        primes: List[int] | None = None,
        scale: float = float(1 << 20),
        base: int = 256,
        eta: int = 2,
        seed: int | None = None,
    ) -> None:
        if n < 4 or (n & (n - 1)) != 0:
            raise ValueError("N must be a power of 2 >= 4")
        self.n = n
        self.slots = n // 2
        # Base prime p0 (~30b) + rescaling primes (~20b) close to scale = 2^20
        self.primes = primes if primes is not None else [1073748737, 1049089, 1049857, 1051649]
        self.max_level = len(self.primes) - 1
        self.q_chain: List[int] = []
        acc = 1
        for p in self.primes:
            acc *= p
            self.q_chain.append(acc)
        self.default_scale = scale
        self.base = base
        self.eta = eta
        self.rng = random.Random(seed)
        self.rot_gen = 5

        # Precompute roots of X^N + 1 in C ordered by 5^j mod 2N for cyclic slot rotation
        self.roots: List[complex] = []
        for j in range(self.slots):
            exp = pow(self.rot_gen, j, 2 * self.n)
            self.roots.append(cmath.exp(1j * math.pi * exp / self.n))
        all_roots = self.roots + [r.conjugate() for r in self.roots]
        # Vandermonde matrix V[i, k] = all_roots[i] ** k
        self._vander = np.array([[r**k for k in range(self.n)] for r in all_roots], dtype=np.complex128)
        self._vander_inv = np.linalg.inv(self._vander)

    def encode(self, values: List[complex | float], scale: float | None = None) -> List[int]:
        """Encode up to N/2 real/complex numbers into integer polynomial via canonical embedding."""
        sc = self.default_scale if scale is None else scale
        if len(values) > self.slots:
            raise ValueError(f"At most {self.slots} slots supported, got {len(values)}")
        padded = [complex(v) for v in values] + [0j] * (self.slots - len(values))
        full = np.array(padded + [v.conjugate() for v in padded], dtype=np.complex128)
        coeffs_real = np.real(self._vander_inv @ full)
        return [int(round(float(c) * sc)) for c in coeffs_real]

    def decode(self, poly: List[int], scale: float | None = None) -> List[complex]:
        """Decode integer polynomial back into N/2 complex slots."""
        sc = self.default_scale if scale is None else scale
        coeffs = np.array(poly, dtype=np.float64)
        evals = self._vander[: self.slots] @ coeffs
        return [complex(v / sc) for v in evals]

    def _mul_q(self, a: List[int], b: List[int], q: int) -> List[int]:
        return poly_mul_schoolbook(a, b, q)

    def _ksk_gen(self, s_old: List[int], s_new: List[int], q: int) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
        ell = gadget_ell(self.base, q)
        ksk = []
        power = 1
        for _ in range(ell):
            a = sample_uniform(self.n, q, rng=self.rng)
            e = sample_cbd(self.n, eta=self.eta, rng=self.rng)
            a_s = self._mul_q(a, s_new, q)
            term = poly_scalar_mul(s_old, power, q)
            k0 = poly_add(poly_add(poly_neg(a_s, q), e, q), term, q)
            ksk.append((k0, a))
            power = (power * self.base) % q
        return self.base, ksk

    def _apply_ksk(
        self,
        c0_base: List[int],
        c1_base: List[int],
        to_switch: List[int],
        ksk_bundle: Tuple[int, List[Tuple[List[int], List[int]]]],
        q: int,
    ) -> Tuple[List[int], List[int]]:
        base, ksk = ksk_bundle
        digits = balanced_digit_decompose(to_switch, base, q, ell=len(ksk))
        c0 = list(c0_base)
        c1 = list(c1_base)
        for d_i, (k0_i, k1_i) in zip(digits, ksk):
            d_mod = [x % q for x in d_i]
            c0 = poly_add(c0, self._mul_q(d_mod, k0_i, q), q)
            c1 = poly_add(c1, self._mul_q(d_mod, k1_i, q), q)
        return c0, c1

    def keygen(self) -> Tuple[List[int], Tuple[List[int], List[int]], dict]:
        sk = sample_ternary(self.n, rng=self.rng)
        q_top = self.q_chain[self.max_level]
        a = sample_uniform(self.n, q_top, rng=self.rng)
        e = sample_cbd(self.n, eta=self.eta, rng=self.rng)
        p0 = poly_add(poly_neg(self._mul_q(a, sk, q_top), q_top), e, q_top)
        pk = (p0, a)
        rlk_dict = {}
        for lvl, q in enumerate(self.q_chain):
            s2 = self._mul_q(sk, sk, q)
            rlk_dict[lvl] = self._ksk_gen(s2, sk, q)
        return sk, pk, rlk_dict

    def gen_rot_keys(self, sk: List[int], step: int) -> Dict[int, Tuple[int, Tuple[int, list]]]:
        """Generate rotation keys across all levels for cyclic slot shift `step`."""
        k = pow(self.rot_gen, step % self.slots, 2 * self.n)
        keys = {}
        for lvl, q in enumerate(self.q_chain):
            sk_rot = poly_automorphism(sk, k, q)
            keys[lvl] = (k, self._ksk_gen(sk_rot, sk, q))
        return keys

    def encrypt(self, values: List[complex | float], pk: Tuple[List[int], List[int]], level: int | None = None) -> CKKSCiphertext:
        lvl = self.max_level if level is None else level
        q = self.q_chain[lvl]
        encoded = self.encode(values, self.default_scale)
        p0, p1 = pk
        u = sample_ternary(self.n, rng=self.rng)
        e1 = sample_cbd(self.n, eta=self.eta, rng=self.rng)
        e2 = sample_cbd(self.n, eta=self.eta, rng=self.rng)
        p0_l = [x % q for x in p0]
        p1_l = [x % q for x in p1]
        c0 = poly_add(poly_add(self._mul_q(p0_l, u, q), e1, q), [x % q for x in encoded], q)
        c1 = poly_add(self._mul_q(p1_l, u, q), e2, q)
        return CKKSCiphertext(c0=c0, c1=c1, level=lvl, q=q, scale=self.default_scale)

    def decrypt(self, ct: CKKSCiphertext, sk: List[int]) -> List[complex]:
        raw = poly_add(ct.c0, self._mul_q(ct.c1, sk, ct.q), ct.q)
        centered = [centered_mod(x, ct.q) for x in raw]
        return self.decode(centered, ct.scale)

    def mod_drop(self, ct: CKKSCiphertext) -> CKKSCiphertext:
        """Drop modulus level WITHOUT dividing by prime (to align levels when scales match)."""
        if ct.level <= 0:
            raise ValueError("Cannot drop below level 0")
        new_lvl = ct.level - 1
        q_new = self.q_chain[new_lvl]
        return CKKSCiphertext(
            c0=[x % q_new for x in ct.c0],
            c1=[x % q_new for x in ct.c1],
            level=new_lvl,
            q=q_new,
            scale=ct.scale,
        )

    def rescale(self, ct: CKKSCiphertext) -> CKKSCiphertext:
        """Divide ciphertext by top prime p_l and drop level l -> l-1."""
        if ct.level <= 0:
            raise ValueError("Cannot rescale below level 0")
        p_top = self.primes[ct.level]
        q_old = ct.q
        new_lvl = ct.level - 1
        q_new = self.q_chain[new_lvl]

        def _div_p(poly: List[int]) -> List[int]:
            return [rounded_div(centered_mod(x, q_old), p_top) % q_new for x in poly]

        return CKKSCiphertext(
            c0=_div_p(ct.c0),
            c1=_div_p(ct.c1),
            level=new_lvl,
            q=q_new,
            scale=ct.scale / float(p_top),
        )

    def _align_for_add(self, ct1: CKKSCiphertext, ct2: CKKSCiphertext) -> Tuple[CKKSCiphertext, CKKSCiphertext]:
        a, b = ct1, ct2
        while a.level > b.level:
            a = self.mod_drop(a)
        while b.level > a.level:
            b = self.mod_drop(b)
        return a, b

    def add(self, ct1: CKKSCiphertext, ct2: CKKSCiphertext) -> CKKSCiphertext:
        a, b = self._align_for_add(ct1, ct2)
        return CKKSCiphertext(
            c0=poly_add(a.c0, b.c0, a.q),
            c1=poly_add(a.c1, b.c1, a.q),
            level=a.level,
            q=a.q,
            scale=a.scale,
        )

    def sub(self, ct1: CKKSCiphertext, ct2: CKKSCiphertext) -> CKKSCiphertext:
        a, b = self._align_for_add(ct1, ct2)
        return CKKSCiphertext(
            c0=poly_sub(a.c0, b.c0, a.q),
            c1=poly_sub(a.c1, b.c1, a.q),
            level=a.level,
            q=a.q,
            scale=a.scale,
        )

    def add_plain(self, ct: CKKSCiphertext, values: List[complex | float]) -> CKKSCiphertext:
        pt = self.encode(values, ct.scale)
        return CKKSCiphertext(
            c0=poly_add(ct.c0, [x % ct.q for x in pt], ct.q),
            c1=list(ct.c1),
            level=ct.level,
            q=ct.q,
            scale=ct.scale,
        )

    def mul_plain(self, ct: CKKSCiphertext, values: List[complex | float], auto_rescale: bool = True) -> CKKSCiphertext:
        pt = self.encode(values, self.default_scale)
        pt_mod = [x % ct.q for x in pt]
        out = CKKSCiphertext(
            c0=self._mul_q(ct.c0, pt_mod, ct.q),
            c1=self._mul_q(ct.c1, pt_mod, ct.q),
            level=ct.level,
            q=ct.q,
            scale=ct.scale * self.default_scale,
        )
        if auto_rescale and out.level > 0:
            out = self.rescale(out)
        return out

    def mul(self, ct1: CKKSCiphertext, ct2: CKKSCiphertext, rlk_dict: dict, auto_rescale: bool = True) -> CKKSCiphertext:
        a, b = self._align_for_add(ct1, ct2)
        q = a.q
        d0 = self._mul_q(a.c0, b.c0, q)
        d1 = poly_add(self._mul_q(a.c0, b.c1, q), self._mul_q(a.c1, b.c0, q), q)
        d2 = self._mul_q(a.c1, b.c1, q)
        c0, c1 = self._apply_ksk(d0, d1, d2, rlk_dict[a.level], q)
        out = CKKSCiphertext(
            c0=c0,
            c1=c1,
            level=a.level,
            q=q,
            scale=a.scale * b.scale,
        )
        if auto_rescale and out.level > 0:
            out = self.rescale(out)
        return out

    def rotate(self, ct: CKKSCiphertext, rot_keys: Dict[int, Tuple[int, Tuple[int, list]]]) -> CKKSCiphertext:
        k, rk = rot_keys[ct.level]
        c0_rot = poly_automorphism(ct.c0, k, ct.q)
        c1_rot = poly_automorphism(ct.c1, k, ct.q)
        c0, c1 = self._apply_ksk(c0_rot, [0] * self.n, c1_rot, rk, ct.q)
        return CKKSCiphertext(c0=c0, c1=c1, level=ct.level, q=ct.q, scale=ct.scale)
