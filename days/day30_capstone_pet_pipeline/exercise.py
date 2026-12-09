"""Day 30 Final Capstone: Multi-Party Encrypted Scoring, Aggregation & Threshold Decryption."""

from __future__ import annotations

import random
from typing import Dict, List, Tuple

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, sample_cbd, sample_ternary, sample_uniform
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


def multiparty_ckks_setup(
    num_parties: int, ckks: CKKSScheme, rng: random.Random | None = None
) -> Tuple[List[List[int]], Tuple[List[int], List[int]], dict, Dict[int, dict]]:
    """Generate (secret_shares, joint_pk, rlk_dict, rot_keys_pow2) for joint key s = sum(shares)."""
    # TODO:
    # 1. Sample CRS a uniform mod q_top = ckks.q_chain[ckks.max_level].
    # 2. Each party samples ternary s_i and e_i, computes p0_i = (-a*s_i + e_i) mod q_top.
    # 3. Joint pk = (sum p0_i mod q_top, a). Joint sk = sum(s_i) (exact polynomial sum).
    # 4. Generate rlk_dict across levels for s^2 -> s and power-of-2 rot_keys for s using ckks!
    raise NotImplementedError


def server_score_and_aggregate(
    client_cts: List[CKKSCiphertext],
    weights: List[float],
    bias: float,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    """Compute encrypted mean risk score (1/M) * sum_i sigma_deg3(<weights, x_i> + bias).

    sigma_deg3(z) = 0.5 + 0.25*z - (1/48)*z^3.
    """
    # TODO
    raise NotImplementedError


def threshold_ckks_partial_decrypt(
    ct: CKKSCiphertext, s_i: List[int], smudge_sigma: float, rng: random.Random | None = None
) -> List[int]:
    """Compute smudged partial decryption d_i = c1 * s_i + e_smudge (mod ct.q)."""
    # TODO
    raise NotImplementedError


def threshold_ckks_combine(
    ct: CKKSCiphertext, partials: List[List[int]], ckks: CKKSScheme, round_decimals: int = 3
) -> float:
    """Combine partials with ct.c0, decode slot 0, and return rounded real scalar."""
    # TODO
    raise NotImplementedError
