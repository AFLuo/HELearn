"""Day 16 Reference Solution."""

from __future__ import annotations

from typing import List

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, rounded_div
from he_core.poly import poly_add


def ckks_mod_drop(ct: CKKSCiphertext, q_chain: List[int]) -> CKKSCiphertext:
    if ct.level <= 0:
        raise ValueError("Cannot drop below level 0")
    new_lvl = ct.level - 1
    q_new = q_chain[new_lvl]
    return CKKSCiphertext(
        c0=[x % q_new for x in ct.c0],
        c1=[x % q_new for x in ct.c1],
        level=new_lvl,
        q=q_new,
        scale=ct.scale,
    )


def ckks_rescale(ct: CKKSCiphertext, primes: List[int], q_chain: List[int]) -> CKKSCiphertext:
    if ct.level <= 0:
        raise ValueError("Cannot rescale below level 0")
    p_top = primes[ct.level]
    q_old = ct.q
    new_lvl = ct.level - 1
    q_new = q_chain[new_lvl]
    c0_new = [rounded_div(centered_mod(x, q_old), p_top) % q_new for x in ct.c0]
    c1_new = [rounded_div(centered_mod(x, q_old), p_top) % q_new for x in ct.c1]
    return CKKSCiphertext(
        c0=c0_new,
        c1=c1_new,
        level=new_lvl,
        q=q_new,
        scale=ct.scale / float(p_top),
    )


def ckks_level_aligned_add(ct1: CKKSCiphertext, ct2: CKKSCiphertext, q_chain: List[int]) -> CKKSCiphertext:
    a, b = ct1, ct2
    while a.level > b.level:
        a = ckks_mod_drop(a, q_chain)
    while b.level > a.level:
        b = ckks_mod_drop(b, q_chain)
    return CKKSCiphertext(
        c0=poly_add(a.c0, b.c0, a.q),
        c1=poly_add(a.c1, b.c1, a.q),
        level=a.level,
        q=a.q,
        scale=a.scale,
    )


def encrypted_sigmoid_deg3(ct_x: CKKSCiphertext, ckks: CKKSScheme, rlk_dict: dict) -> CKKSCiphertext:
    slots = ckks.slots
    ct_x2 = ckks.mul(ct_x, ct_x, rlk_dict, auto_rescale=False)
    ct_x2 = ckks_rescale(ct_x2, ckks.primes, ckks.q_chain)

    ct_c3_x = ckks.mul_plain(ct_x, [-1.0 / 48.0] * slots, auto_rescale=False)
    ct_c3_x = ckks_rescale(ct_c3_x, ckks.primes, ckks.q_chain)

    term3 = ckks.mul(ct_x2, ct_c3_x, rlk_dict, auto_rescale=False)
    term3 = ckks_rescale(term3, ckks.primes, ckks.q_chain)

    term1 = ckks.mul_plain(ct_x, [0.25] * slots, auto_rescale=False)
    term1 = ckks_rescale(term1, ckks.primes, ckks.q_chain)

    combined = ckks_level_aligned_add(term3, term1, ckks.q_chain)
    return ckks.add_plain(combined, [0.5] * slots)
