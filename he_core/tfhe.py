"""Reference TFHE/CGGI primitives: LWE, RLWE, RGSW, External Product, CMux, Blind Rotation, PBS."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, List, Tuple

from .math_utils import centered_mod, rounded_div, sample_cbd, sample_uniform
from .poly import poly_add, poly_mul_schoolbook, poly_neg, poly_scalar_mul, poly_sub
from .rlwe import balanced_digit_decompose, gadget_ell


@dataclass
class LWECiphertext:
    a: List[int]
    b: int
    q: int


@dataclass
class RLWECt:
    """TFHE-convention RLWE: b - a*S = msg + e (mod Q)."""

    a: List[int]
    b: List[int]
    q: int


def multiply_by_x_power(poly: List[int], exp: int, q: int) -> List[int]:
    """Multiply poly by X^exp modulo (X^N + 1) and q."""
    n = len(poly)
    e = exp % (2 * n)
    if e == 0:
        return [x % q for x in poly]
    out = [0] * n
    for i, c in enumerate(poly):
        idx = (i + e) % (2 * n)
        if idx < n:
            out[idx] = c % q
        else:
            out[idx - n] = (-c) % q
    return out


class TFHEScheme:
    """Educational TFHE/CGGI implementation over R_Q = Z_Q[X]/(X^N + 1)."""

    def __init__(
        self,
        lwe_n: int = 12,
        lwe_q: int = 1 << 16,
        rlwe_n: int = 32,
        rlwe_q: int = 1 << 24,
        base: int = 64,
        eta_lwe: int = 1,
        eta_rlwe: int = 1,
        seed: int | None = None,
    ) -> None:
        self.lwe_n = lwe_n
        self.lwe_q = lwe_q
        self.rlwe_n = rlwe_n
        self.rlwe_q = rlwe_q
        self.base = base
        self.eta_lwe = eta_lwe
        self.eta_rlwe = eta_rlwe
        self.rng = random.Random(seed)
        self.ell = gadget_ell(base, rlwe_q)

    def lwe_keygen(self) -> List[int]:
        return [self.rng.randint(0, 1) for _ in range(self.lwe_n)]

    def rlwe_keygen(self) -> List[int]:
        return [self.rng.randint(0, 1) for _ in range(self.rlwe_n)]

    def lwe_encrypt(self, mu: int, sk: List[int], q: int | None = None) -> LWECiphertext:
        """Encrypt encoded torus integer mu mod q: b = <a, s> + e + mu (mod q)."""
        mod_q = self.lwe_q if q is None else q
        a = sample_uniform(len(sk), mod_q, rng=self.rng)
        e = sample_cbd(1, eta=self.eta_lwe, rng=self.rng)[0]
        dot = sum(ai * si for ai, si in zip(a, sk))
        b = (dot + e + mu) % mod_q
        return LWECiphertext(a=a, b=b, q=mod_q)

    def lwe_decrypt_phase(self, ct: LWECiphertext, sk: List[int]) -> int:
        """Return centered (b - <a, s>) mod q."""
        dot = sum(ai * si for ai, si in zip(ct.a, sk))
        return centered_mod(ct.b - dot, ct.q)

    def rlwe_encrypt(self, msg_poly: List[int], sk: List[int]) -> RLWECt:
        """Encrypt msg_poly in R_Q: b = a*S + e + msg_poly (mod Q)."""
        Q = self.rlwe_q
        a = sample_uniform(self.rlwe_n, Q, rng=self.rng)
        e = sample_cbd(self.rlwe_n, eta=self.eta_rlwe, rng=self.rng)
        a_s = poly_mul_schoolbook(a, sk, Q)
        b = poly_add(poly_add(a_s, e, Q), msg_poly, Q)
        return RLWECt(a=a, b=b, q=Q)

    def rlwe_decrypt_phase(self, ct: RLWECt, sk: List[int]) -> List[int]:
        """Compute centered (b - a*S) mod Q."""
        a_s = poly_mul_schoolbook(ct.a, sk, ct.q)
        diff = poly_sub(ct.b, a_s, ct.q)
        return [centered_mod(x, ct.q) for x in diff]

    def rgsw_encrypt(self, m_poly: List[int], sk: List[int]) -> Tuple[List[RLWECt], List[RLWECt]]:
        """Encrypt m_poly as RGSW = Z + m * G with balanced base-B gadget."""
        Q = self.rlwe_q
        zeros = [0] * self.rlwe_n
        top_rows: List[RLWECt] = []
        bot_rows: List[RLWECt] = []
        power = 1
        for _ in range(self.ell):
            z0 = self.rlwe_encrypt(zeros, sk)
            m_scaled = poly_scalar_mul(m_poly, power, Q)
            top_rows.append(RLWECt(a=poly_add(z0.a, m_scaled, Q), b=z0.b, q=Q))

            z1 = self.rlwe_encrypt(zeros, sk)
            bot_rows.append(RLWECt(a=z1.a, b=poly_add(z1.b, m_scaled, Q), q=Q))
            power = (power * self.base) % Q
        return top_rows, bot_rows

    def external_product(self, ct: RLWECt, rgsw: Tuple[List[RLWECt], List[RLWECt]]) -> RLWECt:
        """Compute RLWE x RGSW -> RLWE with small additive noise growth."""
        Q = self.rlwe_q
        top_rows, bot_rows = rgsw
        da = balanced_digit_decompose(ct.a, self.base, Q, ell=self.ell)
        db = balanced_digit_decompose(ct.b, self.base, Q, ell=self.ell)

        acc_a = [0] * self.rlwe_n
        acc_b = [0] * self.rlwe_n
        for d, row in zip(da, top_rows):
            d_mod = [x % Q for x in d]
            acc_a = poly_add(acc_a, poly_mul_schoolbook(d_mod, row.a, Q), Q)
            acc_b = poly_add(acc_b, poly_mul_schoolbook(d_mod, row.b, Q), Q)
        for d, row in zip(db, bot_rows):
            d_mod = [x % Q for x in d]
            acc_a = poly_add(acc_a, poly_mul_schoolbook(d_mod, row.a, Q), Q)
            acc_b = poly_add(acc_b, poly_mul_schoolbook(d_mod, row.b, Q), Q)
        return RLWECt(a=acc_a, b=acc_b, q=Q)

    def cmux(self, sel_rgsw: Tuple[List[RLWECt], List[RLWECt]], ct0: RLWECt, ct1: RLWECt) -> RLWECt:
        """Homomorphic multiplexer: returns ct0 if sel==0 else ct1."""
        Q = self.rlwe_q
        diff = RLWECt(a=poly_sub(ct1.a, ct0.a, Q), b=poly_sub(ct1.b, ct0.b, Q), q=Q)
        prod = self.external_product(diff, sel_rgsw)
        return RLWECt(a=poly_add(ct0.a, prod.a, Q), b=poly_add(ct0.b, prod.b, Q), q=Q)

    def gen_bootstrapping_key(self, lwe_sk: List[int], rlwe_sk: List[int]) -> List[Tuple[List[RLWECt], List[RLWECt]]]:
        """Encrypt each binary bit of lwe_sk as an RGSW ciphertext under rlwe_sk."""
        bk = []
        for si in lwe_sk:
            m = [si] + [0] * (self.rlwe_n - 1)
            bk.append(self.rgsw_encrypt(m, rlwe_sk))
        return bk

    def gen_lwe_ksk(
        self,
        rlwe_sk: List[int],
        lwe_sk: List[int],
        ksk_base: int = 8,
    ) -> Tuple[int, List[List[LWECiphertext]]]:
        """Key-switching key from flattened rlwe_sk (mod Q) to lwe_sk (mod Q)."""
        Q = self.rlwe_q
        ell = gadget_ell(ksk_base, Q)
        ksk: List[List[LWECiphertext]] = []
        for s_k in rlwe_sk:
            row: List[LWECiphertext] = []
            power = 1
            for _ in range(ell):
                row.append(self.lwe_encrypt((s_k * power) % Q, lwe_sk, q=Q))
                power = (power * ksk_base) % Q
            ksk.append(row)
        return ksk_base, ksk

    def blind_rotate(
        self,
        lwe_ct: LWECiphertext,
        test_poly: List[int],
        bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    ) -> RLWECt:
        """Rotate test_poly by -(b_tilde - <a_tilde, s>) in the exponent of X."""
        two_n = 2 * self.rlwe_n
        Q = self.rlwe_q
        b_tilde = rounded_div(lwe_ct.b * two_n, lwe_ct.q) % two_n
        a_tilde = [rounded_div(ai * two_n, lwe_ct.q) % two_n for ai in lwe_ct.a]

        init_poly = multiply_by_x_power(test_poly, (-b_tilde) % two_n, Q)
        acc = RLWECt(a=[0] * self.rlwe_n, b=init_poly, q=Q)

        for ai, bk_i in zip(a_tilde, bk):
            if ai == 0:
                continue
            acc_rot = RLWECt(
                a=multiply_by_x_power(acc.a, ai, Q),
                b=multiply_by_x_power(acc.b, ai, Q),
                q=Q,
            )
            acc = self.cmux(bk_i, acc, acc_rot)
        return acc

    def sample_extract(self, acc: RLWECt) -> LWECiphertext:
        """Extract constant-term LWE ciphertext (under flattened rlwe_sk) from RLWE accumulator."""
        N = self.rlwe_n
        Q = acc.q
        a_lwe = [0] * N
        a_lwe[0] = acc.a[0] % Q
        for k in range(1, N):
            a_lwe[k] = (-acc.a[N - k]) % Q
        return LWECiphertext(a=a_lwe, b=acc.b[0] % Q, q=Q)

    def lwe_key_switch(
        self,
        ct_in: LWECiphertext,
        ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    ) -> LWECiphertext:
        """Switch LWE ciphertext from rlwe_sk back to lwe_sk and mod-switch to lwe_q."""
        ksk_base, ksk = ksk_bundle
        Q = ct_in.q
        ell = len(ksk[0])
        a_out = [0] * self.lwe_n
        b_out = ct_in.b % Q

        for a_k, ksk_row in zip(ct_in.a, ksk):
            digits = balanced_digit_decompose([a_k], ksk_base, Q, ell=ell)
            for d_list, kct in zip(digits, ksk_row):
                d = d_list[0]
                if d == 0:
                    continue
                for j in range(self.lwe_n):
                    a_out[j] = (a_out[j] - d * kct.a[j]) % Q
                b_out = (b_out - d * kct.b) % Q

        # Mod-switch from Q down to self.lwe_q
        a_final = [rounded_div(ai * self.lwe_q, Q) % self.lwe_q for ai in a_out]
        b_final = rounded_div(b_out * self.lwe_q, Q) % self.lwe_q
        return LWECiphertext(a=a_final, b=b_final, q=self.lwe_q)

    def programmable_bootstrap(
        self,
        lwe_ct: LWECiphertext,
        lut_fn: Callable[[int], int],
        bk: List[Tuple[List[RLWECt], List[RLWECt]]],
        ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    ) -> LWECiphertext:
        """Evaluate arbitrary LUT on phase(lwe_ct) in [0, N-1] via BlindRotate + SampleExtract + KeySwitch."""
        N = self.rlwe_n
        Q = self.rlwe_q
        # Build test polynomial whose k-th coefficient equals lut_fn(k) mod Q
        test_poly = [lut_fn(k) % Q for k in range(N)]
        acc = self.blind_rotate(lwe_ct, test_poly, bk)
        extracted = self.sample_extract(acc)
        return self.lwe_key_switch(extracted, ksk_bundle)
