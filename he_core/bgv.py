"""Reference BGV scheme with LSB noise encoding, modulus switching, and SIMD rotations."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from .math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from .ntt import NTTContext
from .poly import poly_add, poly_automorphism, poly_mul_schoolbook, poly_neg, poly_scalar_mul, poly_sub


@dataclass
class BGVCiphertext:
    c0: List[int]
    c1: List[int]
    level: int
    q: int


class BGVScheme:
    """Reference BGV over R_{q_l} with prime chain [p_0, ..., p_L] where p_i == 1 (mod lcm(2N, t))."""

    def __init__(
        self,
        n: int = 16,
        primes: List[int] | None = None,
        t: int = 257,
        base: int = 16,
        eta: int = 2,
        seed: int | None = None,
    ) -> None:
        self.n = n
        self.t = t
        # Default primes == 1 mod lcm(256, 257) so NTT and BGV mod-switching hold cleanly
        self.primes = primes if primes is not None else [328961, 592129, 1579009]
        self.max_level = len(self.primes) - 1
        self.q_chain: List[int] = []
        acc = 1
        for p in self.primes:
            acc *= p
            self.q_chain.append(acc)
        self.base = base
        self.eta = eta
        self.rng = random.Random(seed)

    def _mul_q(self, a: List[int], b: List[int], q: int) -> List[int]:
        return poly_mul_schoolbook(a, b, q)

    def _ksk_gen(self, s_old: List[int], s_new: List[int], q: int) -> Tuple[int, List[Tuple[List[int], List[int]]]]:
        """BGV key-switching key: noise is scaled by t so mod t vanishes."""
        from .rlwe import gadget_ell

        ell = gadget_ell(self.base, q)
        ksk = []
        power = 1
        for _ in range(ell):
            a = sample_uniform(self.n, q, rng=self.rng)
            e = sample_cbd(self.n, eta=self.eta, rng=self.rng)
            te = poly_scalar_mul(e, self.t, q)
            a_s = self._mul_q(a, s_new, q)
            term = poly_scalar_mul(s_old, power, q)
            k0 = poly_add(poly_add(poly_neg(a_s, q), te, q), term, q)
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
        from .rlwe import balanced_digit_decompose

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
        """Generate (sk, pk_top, relin_keys_by_level)."""
        sk = sample_ternary(self.n, rng=self.rng)
        q_top = self.q_chain[self.max_level]
        a = sample_uniform(self.n, q_top, rng=self.rng)
        e = sample_cbd(self.n, eta=self.eta, rng=self.rng)
        te = poly_scalar_mul(e, self.t, q_top)
        p0 = poly_add(poly_neg(self._mul_q(a, sk, q_top), q_top), te, q_top)
        pk = (p0, a)

        rlk_dict = {}
        for lvl, q in enumerate(self.q_chain):
            s2 = self._mul_q(sk, sk, q)
            rlk_dict[lvl] = self._ksk_gen(s2, sk, q)
        return sk, pk, rlk_dict

    def encrypt(self, msg_poly: List[int], pk: Tuple[List[int], List[int]]) -> BGVCiphertext:
        """Encrypt plaintext polynomial at top level: c0 + c1*s = m + t*e (mod q_L)."""
        q = self.q_chain[self.max_level]
        p0, p1 = pk
        u = sample_ternary(self.n, rng=self.rng)
        e1 = poly_scalar_mul(sample_cbd(self.n, eta=self.eta, rng=self.rng), self.t, q)
        e2 = poly_scalar_mul(sample_cbd(self.n, eta=self.eta, rng=self.rng), self.t, q)
        m = [x % self.t for x in msg_poly]
        c0 = poly_add(poly_add(self._mul_q(p0, u, q), e1, q), m, q)
        c1 = poly_add(self._mul_q(p1, u, q), e2, q)
        return BGVCiphertext(c0=c0, c1=c1, level=self.max_level, q=q)

    def decrypt(self, ct: BGVCiphertext, sk: List[int]) -> List[int]:
        """Decrypt BGV ciphertext: ((c0 + c1*s) mod q_l centered) mod t."""
        raw = poly_add(ct.c0, self._mul_q(ct.c1, sk, ct.q), ct.q)
        return [centered_mod(x, ct.q) % self.t for x in raw]

    def noise_norm(self, ct: BGVCiphertext, sk: List[int]) -> int:
        """Compute ||(c0 + c1*s mod q_l centered)||_inf for debugging noise budget."""
        raw = poly_add(ct.c0, self._mul_q(ct.c1, sk, ct.q), ct.q)
        return max(abs(centered_mod(x, ct.q)) for x in raw)

    def mod_switch(self, ct: BGVCiphertext) -> BGVCiphertext:
        """Drop one prime level from q_l to q_{l-1}, preserving c_i mod t."""
        if ct.level <= 0:
            raise ValueError("Cannot mod-switch below level 0")
        q_old = ct.q
        new_level = ct.level - 1
        q_new = self.q_chain[new_level]

        def _scale_poly(p: List[int]) -> List[int]:
            out = []
            for coeff in p:
                x = centered_mod(coeff, q_old)
                y = rounded_div(x * q_new, q_old)
                # Adjust y by at most t//2 so that y_adj == x (mod t)
                diff = centered_mod(x - y, self.t)
                out.append((y + diff) % q_new)
            return out

        return BGVCiphertext(c0=_scale_poly(ct.c0), c1=_scale_poly(ct.c1), level=new_level, q=q_new)

    def _align_levels(self, ct1: BGVCiphertext, ct2: BGVCiphertext) -> Tuple[BGVCiphertext, BGVCiphertext]:
        a, b = ct1, ct2
        while a.level > b.level:
            a = self.mod_switch(a)
        while b.level > a.level:
            b = self.mod_switch(b)
        return a, b

    def add(self, ct1: BGVCiphertext, ct2: BGVCiphertext) -> BGVCiphertext:
        a, b = self._align_levels(ct1, ct2)
        return BGVCiphertext(
            c0=poly_add(a.c0, b.c0, a.q),
            c1=poly_add(a.c1, b.c1, a.q),
            level=a.level,
            q=a.q,
        )

    def mul(self, ct1: BGVCiphertext, ct2: BGVCiphertext, rlk_dict: dict, auto_mod_switch: bool = True) -> BGVCiphertext:
        a, b = self._align_levels(ct1, ct2)
        q = a.q
        d0 = self._mul_q(a.c0, b.c0, q)
        d1 = poly_add(self._mul_q(a.c0, b.c1, q), self._mul_q(a.c1, b.c0, q), q)
        d2 = self._mul_q(a.c1, b.c1, q)
        c0, c1 = self._apply_ksk(d0, d1, d2, rlk_dict[a.level], q)
        out = BGVCiphertext(c0=c0, c1=c1, level=a.level, q=q)
        if auto_mod_switch and out.level > 0:
            out = self.mod_switch(out)
        return out
