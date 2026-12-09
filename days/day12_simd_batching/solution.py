"""Day 12 Reference Solution."""

from __future__ import annotations

from typing import Dict, List

from he_core.bfv import BFVScheme
from he_core.ntt import NTTContext
from he_core.rlwe import RLWECiphertext


def _exp_to_ntt_index(n: int) -> Dict[int, int]:
    return {(2 * idx + 1) % (2 * n): idx for idx in range(n)}


def batch_encode(slots: List[int], n: int, t: int) -> List[int]:
    ntt_t = NTTContext(n, t)
    padded = [x % t for x in slots[:n]] + [0] * max(0, n - len(slots))
    exp_map = _exp_to_ntt_index(n)
    evals = [0] * n
    half = n // 2
    g = 5 if n >= 4 else 1
    for row in range(2):
        sign = 1 if row == 0 else -1
        for j in range(half):
            slot_idx = row * half + j
            odd_exp = (sign * pow(g, j, 2 * n)) % (2 * n)
            evals[exp_map[odd_exp]] = padded[slot_idx]
    return ntt_t.inverse(evals)


def batch_decode(poly: List[int], n: int, t: int) -> List[int]:
    ntt_t = NTTContext(n, t)
    evals = ntt_t.forward([x % t for x in poly])
    exp_map = _exp_to_ntt_index(n)
    slots = [0] * n
    half = n // 2
    g = 5 if n >= 4 else 1
    for row in range(2):
        sign = 1 if row == 0 else -1
        for j in range(half):
            slot_idx = row * half + j
            odd_exp = (sign * pow(g, j, 2 * n)) % (2 * n)
            slots[slot_idx] = evals[exp_map[odd_exp]]
    return slots


def batched_quadratic_eval(ct_x: RLWECiphertext, bfv: BFVScheme, rlk: tuple) -> RLWECiphertext:
    x2 = bfv.mul(ct_x, ct_x, rlk)
    pt_three = batch_encode([3] * bfv.n, bfv.n, bfv.t)
    pt_one = batch_encode([1] * bfv.n, bfv.n, bfv.t)
    three_x = bfv.mul_plain(ct_x, pt_three)
    return bfv.add_plain(bfv.add(x2, three_x), pt_one)
