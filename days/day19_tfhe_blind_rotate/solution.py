"""Day 19 Reference Solution."""

from __future__ import annotations

from typing import List, Tuple

from he_core.math_utils import rounded_div
from he_core.tfhe import LWECiphertext, RLWECt, TFHEScheme


def multiply_by_x_power(poly: List[int], exp: int, q: int) -> List[int]:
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


def blind_rotate(
    lwe_ct: LWECiphertext,
    test_poly: List[int],
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    tfhe: TFHEScheme,
) -> RLWECt:
    N = tfhe.rlwe_n
    two_n = 2 * N
    Q = tfhe.rlwe_q

    b_tilde = rounded_div(lwe_ct.b * two_n, lwe_ct.q) % two_n
    a_tilde = [rounded_div(ai * two_n, lwe_ct.q) % two_n for ai in lwe_ct.a]

    acc = RLWECt(
        a=[0] * N,
        b=multiply_by_x_power(test_poly, (-b_tilde) % two_n, Q),
        q=Q,
    )
    for ai, bk_i in zip(a_tilde, bk):
        if ai == 0:
            continue
        acc_rot = RLWECt(
            a=multiply_by_x_power(acc.a, ai, Q),
            b=multiply_by_x_power(acc.b, ai, Q),
            q=Q,
        )
        acc = tfhe.cmux(bk_i, acc, acc_rot)
    return acc
