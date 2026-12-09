"""Day 14 Reference Solution."""

from __future__ import annotations

from typing import Dict, List, Tuple

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext


def extract_diagonals(matrix: List[List[int]], t: int) -> List[List[int]]:
    d = len(matrix)
    return [[matrix[j][(j + k) % d] % t for j in range(d)] for k in range(d)]


def halevi_shoup_matvec(
    matrix: List[List[int]],
    ct_vec: RLWECiphertext,
    bfv: BFVScheme,
    rot_keys: Dict[int, Tuple[int, Tuple[int, list]]],
) -> RLWECiphertext:
    d = len(matrix)
    if d != bfv.n // 2:
        raise ValueError(f"Expected d={bfv.n // 2}, got {d}")
    diags = extract_diagonals(matrix, bfv.t)

    acc: RLWECiphertext | None = None
    for k in range(d):
        v_rot = ct_vec if k == 0 else bfv.rotate_slots(ct_vec, rot_keys[k])
        pt_diag = bfv.encode_batch(diags[k] + [0] * d)
        term = bfv.mul_plain(v_rot, pt_diag)
        acc = term if acc is None else bfv.add(acc, term)
    assert acc is not None
    return acc


def pir_retrieve_vector(
    db_columns: List[List[int]],
    ct_one_hot: RLWECiphertext,
    bfv: BFVScheme,
    rot_keys: Dict[int, Tuple[int, Tuple[int, list]]],
) -> RLWECiphertext:
    return halevi_shoup_matvec(db_columns, ct_one_hot, bfv, rot_keys)
