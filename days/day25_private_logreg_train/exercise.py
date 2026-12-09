"""Day 25 Exercise: Private Mini-Batch Logistic Regression Training Step in CKKS."""

from __future__ import annotations

from typing import Dict, List

from he_core.ckks import CKKSCiphertext, CKKSScheme


def ckks_dot_product_broadcast(
    ct_a: CKKSCiphertext,
    ct_b: CKKSCiphertext,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    """Compute <a, b> and broadcast the scalar sum across all ckks.slots using log2(slots) rotations."""
    # TODO: prod = ckks.mul(ct_a, ct_b, rlk_dict); then rotate by step = 1, 2, 4, ... < ckks.slots and add!
    raise NotImplementedError


def encrypted_logreg_step(
    ct_w: CKKSCiphertext,
    batch_ct_x: List[CKKSCiphertext],
    batch_ct_y: List[CKKSCiphertext],
    lr: float,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    """Perform one encrypted mini-batch SGD step:
    w_new = w - (lr / B) * sum_i (sigma_deg3(<w, x_i>) - y_i) * x_i
    where sigma_deg3(z) = 0.5 + 0.25*z - (1/48)*z^3.
    """
    # TODO
    raise NotImplementedError
