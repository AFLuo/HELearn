"""Day 18 Reference Solution."""

from __future__ import annotations

from typing import List, Tuple

from he_core.poly import poly_add, poly_mul_schoolbook, poly_scalar_mul, poly_sub
from he_core.rlwe import balanced_digit_decompose, gadget_ell
from he_core.tfhe import RLWECt, TFHEScheme


def rgsw_encrypt(
    m_poly: List[int], sk: List[int], tfhe: TFHEScheme
) -> Tuple[List[RLWECt], List[RLWECt]]:
    Q = tfhe.rlwe_q
    N = tfhe.rlwe_n
    ell = gadget_ell(tfhe.base, Q)
    zeros = [0] * N
    top_rows: List[RLWECt] = []
    bot_rows: List[RLWECt] = []
    power = 1
    for _ in range(ell):
        z0 = tfhe.rlwe_encrypt(zeros, sk)
        m_scaled = poly_scalar_mul(m_poly, power, Q)
        top_rows.append(RLWECt(a=poly_add(z0.a, m_scaled, Q), b=z0.b, q=Q))

        z1 = tfhe.rlwe_encrypt(zeros, sk)
        bot_rows.append(RLWECt(a=z1.a, b=poly_add(z1.b, m_scaled, Q), q=Q))
        power = (power * tfhe.base) % Q
    return top_rows, bot_rows


def external_product(
    ct: RLWECt, rgsw: Tuple[List[RLWECt], List[RLWECt]], base: int
) -> RLWECt:
    Q = ct.q
    N = len(ct.a)
    top_rows, bot_rows = rgsw
    ell = len(top_rows)
    da = balanced_digit_decompose(ct.a, base, Q, ell=ell)
    db = balanced_digit_decompose(ct.b, base, Q, ell=ell)

    acc_a = [0] * N
    acc_b = [0] * N
    for d, row in zip(da, top_rows):
        d_mod = [x % Q for x in d]
        acc_a = poly_add(acc_a, poly_mul_schoolbook(d_mod, row.a, Q), Q)
        acc_b = poly_add(acc_b, poly_mul_schoolbook(d_mod, row.b, Q), Q)
    for d, row in zip(db, bot_rows):
        d_mod = [x % Q for x in d]
        acc_a = poly_add(acc_a, poly_mul_schoolbook(d_mod, row.a, Q), Q)
        acc_b = poly_add(acc_b, poly_mul_schoolbook(d_mod, row.b, Q), Q)
    return RLWECt(a=acc_a, b=acc_b, q=Q)


def cmux(
    sel_rgsw: Tuple[List[RLWECt], List[RLWECt]], ct0: RLWECt, ct1: RLWECt, base: int
) -> RLWECt:
    Q = ct0.q
    diff = RLWECt(a=poly_sub(ct1.a, ct0.a, Q), b=poly_sub(ct1.b, ct0.b, Q), q=Q)
    prod = external_product(diff, sel_rgsw, base)
    return RLWECt(a=poly_add(ct0.a, prod.a, Q), b=poly_add(ct0.b, prod.b, Q), q=Q)
