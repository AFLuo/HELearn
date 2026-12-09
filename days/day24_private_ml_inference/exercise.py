"""Day 24 Exercise: Encrypted 2-Layer MLP Inference over CKKS."""

from __future__ import annotations

from typing import Dict, List

import numpy as np

from he_core.ckks import CKKSCiphertext, CKKSScheme


def ckks_matvec_bias(
    W: np.ndarray,
    b: np.ndarray,
    ct_x: CKKSCiphertext,
    ckks: CKKSScheme,
    rot_keys: Dict[int, dict],
) -> CKKSCiphertext:
    """Compute encrypted W @ x + b using Halevi-Shoup diagonal multiplication (d = ckks.slots)."""
    # TODO:
    # 1. For k in range(d): diag_k = [W[j, (j+k)%d] for j in range(d)].
    # 2. Rotate ct_x by k (no rotation for k==0), mul_plain by diag_k, accumulate.
    # 3. Add bias vector b via ckks.add_plain.
    raise NotImplementedError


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
    """Evaluate 2-layer MLP: y = W2 @ ((W1 @ x + b1)^2) + b2."""
    # TODO
    raise NotImplementedError
