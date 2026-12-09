"""Day 24 Reference Solution."""

from __future__ import annotations

from typing import Dict

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme


def ckks_matvec_bias(
    W: np.ndarray,
    b: np.ndarray,
    ct_x: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
) -> CKKSCiphertext:
    d = ckks.slots
    acc: CKKSCiphertext | None = None
    for k in range(d):
        diag = [float(W[j, (j + k) % d]) for j in range(d)]
        v_rot = ct_x if k == 0 else ckks.rotate(ct_x, rot_keys[k])
        term = ckks.mul_plain(v_rot, diag, auto_rescale=True)
        acc = term if acc is None else ckks.add(acc, term)
    assert acc is not None
    return ckks.add_plain(acc, [float(v) for v in b])


def encrypted_mlp_forward(
    W1: np.ndarray,
    b1: np.ndarray,
    W2: np.ndarray,
    b2: np.ndarray,
    ct_x: CKKSCiphertext,
    ckks: CKKSScheme,
    rlk_dict: dict,
    rot_keys: Dict[int, dict],
) -> CKKSCiphertext:
    h_pre = ckks_matvec_bias(W1, b1, ct_x, ckks, rot_keys)
    h_act = ckks.mul(h_pre, h_pre, rlk_dict, auto_rescale=True)
    return ckks_matvec_bias(W2, b2, h_act, ckks, rot_keys)
