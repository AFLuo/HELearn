"""Day 30 Reference Solution."""

from __future__ import annotations

import random
from typing import Dict, List, Tuple

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


def multiparty_ckks_setup(
    num_parties: int, ckks: CKKSScheme, rng: random.Random | None = None
) -> Tuple[List[List[int]], Tuple[List[int], List[int]], dict, Dict[int, dict]]:
    r = rng if rng is not None else ckks.rng
    q_top = ckks.q_chain[ckks.max_level]
    n = ckks.n
    a = sample_uniform(n, q_top, rng=r)

    shares: List[List[int]] = []
    p0_sum = [0] * n
    sk_joint = [0] * n
    for _ in range(num_parties):
        s_i = sample_ternary(n, rng=r)
        e_i = sample_cbd(n, eta=ckks.eta, rng=r)
        p0_i = poly_add(poly_neg(poly_mul_schoolbook(a, s_i, q_top), q_top), e_i, q_top)
        p0_sum = poly_add(p0_sum, p0_i, q_top)
        sk_joint = poly_add(sk_joint, s_i)
        shares.append(s_i)

    rlk_dict = {}
    for lvl, q in enumerate(ckks.q_chain):
        s2 = poly_mul_schoolbook(sk_joint, sk_joint, q)
        rlk_dict[lvl] = ckks._ksk_gen(s2, sk_joint, q)

    rot_keys_pow2: Dict[int, dict] = {}
    step = 1
    while step < ckks.slots:
        rot_keys_pow2[step] = ckks.gen_rot_keys(sk_joint, step)
        step *= 2

    return shares, (p0_sum, a), rlk_dict, rot_keys_pow2


def _dot_broadcast(
    ct_x: CKKSCiphertext,
    weights: List[float],
    ckks: CKKSScheme,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    acc = ckks.mul_plain(ct_x, weights, auto_rescale=True)
    step = 1
    while step < ckks.slots:
        acc = ckks.add(acc, ckks.rotate(acc, rot_keys_pow2[step]))
        step *= 2
    return acc


def _sigma_deg3(ct_z: CKKSCiphertext, ckks: CKKSScheme, rlk_dict: dict) -> CKKSCiphertext:
    slots = ckks.slots
    z2 = ckks.mul(ct_z, ct_z, rlk_dict, auto_rescale=True)
    c3z = ckks.mul_plain(ct_z, [-1.0 / 48.0] * slots, auto_rescale=True)
    term3 = ckks.mul(z2, c3z, rlk_dict, auto_rescale=True)
    term1 = ckks.mul_plain(ct_z, [0.25] * slots, auto_rescale=True)
    return ckks.add_plain(ckks.add(term3, term1), [0.5] * slots)


def server_score_and_aggregate(
    client_cts: List[CKKSCiphertext],
    weights: List[float],
    bias: float,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    slots = ckks.slots
    M = len(client_cts)
    prob_sum: CKKSCiphertext | None = None

    for ct_x in client_cts:
        ct_dot = _dot_broadcast(ct_x, weights, ckks, rot_keys_pow2)
        ct_z = ckks.add_plain(ct_dot, [bias] * slots)
        ct_p = _sigma_deg3(ct_z, ckks, rlk_dict)
        prob_sum = ct_p if prob_sum is None else ckks.add(prob_sum, ct_p)

    assert prob_sum is not None
    return ckks.mul_plain(prob_sum, [1.0 / M] * slots, auto_rescale=True)


def threshold_ckks_partial_decrypt(
    ct: CKKSCiphertext, s_i: List[int], smudge_sigma: float, rng: random.Random | None = None
) -> List[int]:
    r = rng if rng is not None else random
    prod = poly_mul_schoolbook(ct.c1, s_i, ct.q)
    if smudge_sigma <= 0.0:
        return prod
    noise = [int(round(r.gauss(0.0, smudge_sigma))) for _ in range(len(prod))]
    return poly_add(prod, noise, ct.q)


def threshold_ckks_combine(
    ct: CKKSCiphertext, partials: List[List[int]], ckks: CKKSScheme, round_decimals: int = 3
) -> float:
    acc = list(ct.c0)
    for p in partials:
        acc = poly_add(acc, p, ct.q)
    centered = [centered_mod(x, ct.q) for x in acc]
    decoded = ckks.decode(centered, ct.scale)
    return round(decoded[0].real, round_decimals)
