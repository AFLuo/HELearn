"""Day 14 Exercise: Halevi-Shoup Encrypted Matrix-Vector Multiply & PIR."""

from __future__ import annotations

from typing import Dict, List, Tuple

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext


def extract_diagonals(matrix: List[List[int]], t: int) -> List[List[int]]:
    """Extract d cyclic diagonals from a d x d matrix mod t.

    diag_k[j] = matrix[j][(j + k) % d] % t
    """
    # TODO
    raise NotImplementedError


def halevi_shoup_matvec(
    matrix: List[List[int]],
    ct_vec: RLWECiphertext,
    bfv: BFVScheme,
    rot_keys: Dict[int, Tuple[int, Tuple[int, list]]],
) -> RLWECiphertext:
    """Compute encrypted M * v mod t in row 0 (first d = N//2 slots) via Halevi-Shoup diagonals.

    rot_keys maps step in 1..d-1 -> rot_key_bundle from bfv.gen_rot_key(sk, step).
    """
    # TODO:
    # 1. Extract diagonals of size d = bfv.n // 2.
    # 2. For k == 0: rotated_v = ct_vec; for k > 0: rotated_v = bfv.rotate_slots(ct_vec, rot_keys[k]).
    # 3. Encode diag_k into row 0 (pad remaining slots with 0) via bfv.encode_batch, multiply plain, and accumulate!
    raise NotImplementedError


def pir_retrieve_vector(
    db_columns: List[List[int]],
    ct_one_hot: RLWECiphertext,
    bfv: BFVScheme,
    rot_keys: Dict[int, Tuple[int, Tuple[int, list]]],
) -> RLWECiphertext:
    """Retrieve row/record `idx` from d x d database matrix where db_columns[i][j] is feature i of record j.

    Wait: if client wants record idx (the idx-th column of M), M * e_idx yields column idx of M!
    """
    # TODO: Simply call halevi_shoup_matvec(db_columns, ct_one_hot, bfv, rot_keys)!
    raise NotImplementedError
