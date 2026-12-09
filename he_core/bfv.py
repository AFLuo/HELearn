"""Reference BFV scheme with SIMD CRT batching and Galois slot rotations."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .math_utils import centered_mod, inv_mod, is_prime, rounded_div
from .ntt import NTTContext
from .poly import poly_add, poly_automorphism, poly_mul_schoolbook, poly_neg, poly_scalar_mul, poly_sub
from .rlwe import (
    RLWECiphertext,
    apply_automorphism_ct,
    apply_key_switch,
    key_switch_keygen,
    rlwe_decrypt_raw,
    rlwe_encrypt_pk,
    rlwe_encrypt_sk,
    rlwe_keygen_pk,
    rlwe_keygen_sk,
    rlwe_mul,
)


class BFVScheme:
    """Educational reference BFV scheme over R_q = Z_q[X]/(X^N + 1) with plaintext mod t."""

    def __init__(
        self,
        n: int = 16,
        q: int = 1073748737,
        t: int = 257,
        base: int = 256,
        eta: int = 2,
        seed: int | None = None,
    ) -> None:
        self.n = n
        self.q = q
        self.t = t
        self.delta = q // t
        self.base = base
        self.eta = eta
        self.rng = random.Random(seed)
        self.ntt_q = NTTContext(n, q) if is_prime(q) and (q - 1) % (2 * n) == 0 else None
        # For SIMD batching: t == 1 (mod 2N)
        self.ntt_t = NTTContext(n, t) if is_prime(t) and (t - 1) % (2 * n) == 0 else None
        # Generator g = 5 mod 2N generates cyclic subgroup of order N/2 disjoint from {-1}
        self.rot_gen = 5 if n >= 4 else 1

    def keygen(self) -> Tuple[List[int], Tuple[List[int], List[int]], Tuple[int, list]]:
        """Generate (sk, pk, relin_key)."""
        sk = rlwe_keygen_sk(self.n, self.rng)
        pk = rlwe_keygen_pk(sk, self.q, self.eta, self.rng, self.ntt_q)
        s2 = rlwe_mul(sk, sk, self.q, self.ntt_q)
        rlk = key_switch_keygen(s2, sk, self.q, self.base, self.eta, self.rng, self.ntt_q)
        return sk, pk, rlk

    def gen_rot_key(self, sk: List[int], step: int) -> Tuple[int, Tuple[int, list]]:
        """Generate rotation key for shifting packed slots left by `step`."""
        k = pow(self.rot_gen, step % (self.n // 2), 2 * self.n)
        sk_rot = poly_automorphism(sk, k, self.q)
        return k, key_switch_keygen(sk_rot, sk, self.q, self.base, self.eta, self.rng, self.ntt_q)

    def encode_coeffs(self, coeffs: List[int]) -> List[int]:
        """Pad/reduce coefficient list mod t."""
        padded = list(coeffs[: self.n]) + [0] * max(0, self.n - len(coeffs))
        return [x % self.t for x in padded]

    def encode_batch(self, slots: List[int]) -> List[int]:
        """Encode N slots into R_t using plaintext NTT (requires t == 1 mod 2N)."""
        if self.ntt_t is None:
            raise ValueError(f"Plaintext modulus t={self.t} does not support batching (t != 1 mod 2N)")
        padded = [x % self.t for x in slots[: self.n]] + [0] * max(0, self.n - len(slots))
        # Order evaluation points by powers of rot_gen and -rot_gen so X -> X^rot_gen rotates slots!
        # Let's map slot index to NTT evaluation index using the Galois permutation.
        evals = [0] * self.n
        half = self.n // 2
        g = self.rot_gen
        # Build standard 2x(N/2) matrix slot ordering using primitive 2N-th root psi_t
        psi = self.ntt_t.psi
        # Map each slot to a power psi^(g^j) and psi^(-g^j)
        # In NTTContext.forward, output index idx corresponds to evaluation at psi^(2*idx + 1)
        exp_to_ntt_idx: Dict[int, int] = {}
        for idx in range(self.n):
            odd_exp = (2 * idx + 1) % (2 * self.n)
            exp_to_ntt_idx[odd_exp] = idx

        for row in range(2):
            sign = 1 if row == 0 else -1
            for j in range(half):
                slot_idx = row * half + j
                odd_exp = (sign * pow(g, j, 2 * self.n)) % (2 * self.n)
                evals[exp_to_ntt_idx[odd_exp]] = padded[slot_idx]
        return self.ntt_t.inverse(evals)

    def decode_batch(self, poly_t: List[int]) -> List[int]:
        """Decode R_t polynomial back into N plaintext slots."""
        if self.ntt_t is None:
            raise ValueError(f"Plaintext modulus t={self.t} does not support batching")
        evals = self.ntt_t.forward([x % self.t for x in poly_t])
        half = self.n // 2
        g = self.rot_gen
        exp_to_ntt_idx: Dict[int, int] = {}
        for idx in range(self.n):
            odd_exp = (2 * idx + 1) % (2 * self.n)
            exp_to_ntt_idx[odd_exp] = idx

        slots = [0] * self.n
        for row in range(2):
            sign = 1 if row == 0 else -1
            for j in range(half):
                slot_idx = row * half + j
                odd_exp = (sign * pow(g, j, 2 * self.n)) % (2 * self.n)
                slots[slot_idx] = evals[exp_to_ntt_idx[odd_exp]]
        return slots

    def encrypt(self, msg_poly: List[int], pk: Tuple[List[int], List[int]]) -> RLWECiphertext:
        """Public-key BFV encryption of plaintext polynomial in R_t."""
        scaled = [(self.delta * (m % self.t)) % self.q for m in msg_poly]
        return rlwe_encrypt_pk(scaled, pk, self.q, self.eta, self.rng, self.ntt_q)

    def encrypt_sk(self, msg_poly: List[int], sk: List[int]) -> RLWECiphertext:
        """Secret-key BFV encryption of plaintext polynomial in R_t."""
        scaled = [(self.delta * (m % self.t)) % self.q for m in msg_poly]
        return rlwe_encrypt_sk(scaled, sk, self.q, self.eta, self.rng, self.ntt_q)

    def decrypt(self, ct: RLWECiphertext, sk: List[int]) -> List[int]:
        """Decrypt BFV ciphertext to coefficients in [0, t-1]."""
        raw = rlwe_decrypt_raw(ct, sk, self.ntt_q)
        return [rounded_div(x * self.t, self.q) % self.t for x in raw]

    def add(self, ct1: RLWECiphertext, ct2: RLWECiphertext) -> RLWECiphertext:
        return RLWECiphertext(
            c0=poly_add(ct1.c0, ct2.c0, self.q),
            c1=poly_add(ct1.c1, ct2.c1, self.q),
            q=self.q,
        )

    def sub(self, ct1: RLWECiphertext, ct2: RLWECiphertext) -> RLWECiphertext:
        return RLWECiphertext(
            c0=poly_sub(ct1.c0, ct2.c0, self.q),
            c1=poly_sub(ct1.c1, ct2.c1, self.q),
            q=self.q,
        )

    def add_plain(self, ct: RLWECiphertext, msg_poly: List[int]) -> RLWECiphertext:
        scaled = [(self.delta * (m % self.t)) % self.q for m in msg_poly]
        return RLWECiphertext(c0=poly_add(ct.c0, scaled, self.q), c1=list(ct.c1), q=self.q)

    def mul_plain(self, ct: RLWECiphertext, msg_poly: List[int]) -> RLWECiphertext:
        m = [x % self.t for x in msg_poly]
        return RLWECiphertext(
            c0=rlwe_mul(ct.c0, m, self.q, self.ntt_q),
            c1=rlwe_mul(ct.c1, m, self.q, self.ntt_q),
            q=self.q,
        )

    def mul(
        self,
        ct1: RLWECiphertext,
        ct2: RLWECiphertext,
        rlk: Tuple[int, list],
    ) -> RLWECiphertext:
        """BFV multiplication: exact Z[X] tensor product scaled by t/q, then relinearize."""
        c0_1 = [centered_mod(x, self.q) for x in ct1.c0]
        c1_1 = [centered_mod(x, self.q) for x in ct1.c1]
        c0_2 = [centered_mod(x, self.q) for x in ct2.c0]
        c1_2 = [centered_mod(x, self.q) for x in ct2.c1]

        # Exact integer polynomial products over Z[X]/(X^N + 1)
        d0_int = poly_mul_schoolbook(c0_1, c0_2, q=None)
        d1_int = poly_add(
            poly_mul_schoolbook(c0_1, c1_2, q=None),
            poly_mul_schoolbook(c1_1, c0_2, q=None),
        )
        d2_int = poly_mul_schoolbook(c1_1, c1_2, q=None)

        d0 = [rounded_div(x * self.t, self.q) % self.q for x in d0_int]
        d1 = [rounded_div(x * self.t, self.q) % self.q for x in d1_int]
        d2 = [rounded_div(x * self.t, self.q) % self.q for x in d2_int]

        return apply_key_switch(d0, d1, d2, rlk, self.q, ntt=self.ntt_q)

    def rotate_slots(
        self,
        ct: RLWECiphertext,
        rot_key_bundle: Tuple[int, Tuple[int, list]],
    ) -> RLWECiphertext:
        """Rotate packed slots using Galois automorphism key."""
        k, rk = rot_key_bundle
        return apply_automorphism_ct(ct, k, rk, ntt=self.ntt_q)
