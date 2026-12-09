"""Day 25 Reference Solution."""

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
    acc = ckks.mul(ct_a, ct_b, rlk_dict, auto_rescale=True)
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


def encrypted_logreg_step(
    ct_w: CKKSCiphertext,
    batch_ct_x: List[CKKSCiphertext],
    batch_ct_y: List[CKKSCiphertext],
    lr: float,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys_pow2: Dict[int, dict],
) -> CKKSCiphertext:
    slots = ckks.slots
    B = len(batch_ct_x)
    grad_acc: CKKSCiphertext | None = None

    for ct_x, ct_y in zip(batch_ct_x, batch_ct_y):
        ct_z = ckks_dot_product_broadcast(ct_w, ct_x, ckks, rlk_dict, rot_keys_pow2)
        y_hat = _sigma_deg3(ct_z, ckks, rlk_dict)
        err = ckks.sub(y_hat, ct_y)
        grad_i = ckks.mul(err, ct_x, rlk_dict, auto_rescale=True)
        grad_acc = grad_i if grad_acc is None else ckks.add(grad_acc, grad_i)

    assert grad_acc is not None
    step_vec = ckks.mul_plain(grad_acc, [-lr / B] * slots, auto_rescale=True)
    return ckks.add(ct_w, step_vec)
