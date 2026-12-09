"""Day 20 Reference Solution."""

from __future__ import annotations

from typing import Callable, List, Tuple

from he_core.math_utils import rounded_div
from he_core.rlwe import balanced_digit_decompose
from he_core.tfhe import LWECiphertext, RLWECt, TFHEScheme


def sample_extract(acc: RLWECt) -> LWECiphertext:
    N = len(acc.a)
    Q = acc.q
    a_lwe = [0] * N
    a_lwe[0] = acc.a[0] % Q
    for k in range(1, N):
        a_lwe[k] = (-acc.a[N - k]) % Q
    return LWECiphertext(a=a_lwe, b=acc.b[0] % Q, q=Q)


def lwe_key_switch(
    ct_in: LWECiphertext,
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    ksk_base, ksk = ksk_bundle
    Q = ct_in.q
    ell = len(ksk[0])
    a_out = [0] * tfhe.lwe_n
    b_out = ct_in.b % Q

    for a_k, ksk_row in zip(ct_in.a, ksk):
        digits = balanced_digit_decompose([a_k], ksk_base, Q, ell=ell)
        for d_list, kct in zip(digits, ksk_row):
            d = d_list[0]
            if d == 0:
                continue
            for j in range(tfhe.lwe_n):
                a_out[j] = (a_out[j] - d * kct.a[j]) % Q
            b_out = (b_out - d * kct.b) % Q

    a_final = [rounded_div(ai * tfhe.lwe_q, Q) % tfhe.lwe_q for ai in a_out]
    b_final = rounded_div(b_out * tfhe.lwe_q, Q) % tfhe.lwe_q
    return LWECiphertext(a=a_final, b=b_final, q=tfhe.lwe_q)


def programmable_bootstrap(
    lwe_ct: LWECiphertext,
    lut_fn: Callable[[int], int],
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    N = tfhe.rlwe_n
    Q = tfhe.rlwe_q
    test_poly = [lut_fn(k) % Q for k in range(N)]
    acc = tfhe.blind_rotate(lwe_ct, test_poly, bk)
    extracted = sample_extract(acc)
    return lwe_key_switch(extracted, ksk_bundle, tfhe)


def homomorphic_nand(
    ct1: LWECiphertext,
    ct2: LWECiphertext,
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    q = tfhe.lwe_q
    ct_sum = LWECiphertext(
        a=[(x + y) % q for x, y in zip(ct1.a, ct2.a)],
        b=(ct1.b + ct2.b) % q,
        q=q,
    )
    two_n = 2 * tfhe.rlwe_n
    Q = tfhe.rlwe_q

    def nand_lut(k: int) -> int:
        # Inputs map to centers 8 (0+0), 16 (0+1), 24 (1+1). Threshold at 20!
        out_bit = 1 if k < 20 else 0
        return rounded_div((4 + 8 * out_bit) * Q, two_n)

    return programmable_bootstrap(ct_sum, nand_lut, bk, ksk_bundle, tfhe)
