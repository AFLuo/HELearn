"""Day 26 Reference Solution."""

from __future__ import annotations

import random
from typing import Dict, List

from he_core.bfv import BFVScheme
from he_core.rlwe import RLWECiphertext


def poly_from_roots(roots: List[int], t: int) -> List[int]:
    coeffs = [1]
    for r in roots:
        nxt = [0] * (len(coeffs) + 1)
        for i, c in enumerate(coeffs):
            nxt[i] = (nxt[i] - c * r) % t
            nxt[i + 1] = (nxt[i + 1] + c) % t
        coeffs = nxt
    return coeffs


def eval_poly_bfv_tree(ct_x: RLWECiphertext, coeffs: List[int], bfv: BFVScheme, rlk: tuple) -> RLWECiphertext:
    deg = len(coeffs) - 1
    powers: Dict[int, RLWECiphertext] = {1: ct_x}
    for k in range(2, deg + 1):
        a = k // 2
        b = k - a
        powers[k] = bfv.mul(powers[a], powers[b], rlk)

    acc: RLWECiphertext | None = None
    for k in range(1, deg + 1):
        c = coeffs[k] % bfv.t
        if c == 0:
            continue
        pt_c = bfv.encode_batch([c] * bfv.n)
        term = bfv.mul_plain(powers[k], pt_c)
        acc = term if acc is None else bfv.add(acc, term)

    c0 = coeffs[0] % bfv.t
    pt_c0 = bfv.encode_batch([c0] * bfv.n)
    if acc is None:
        # Constant polynomial: zero out ct_x and add c0
        z = bfv.mul_plain(ct_x, bfv.encode_batch([0] * bfv.n))
        return bfv.add_plain(z, pt_c0)
    return bfv.add_plain(acc, pt_c0)


def fhe_psi_server(
    ct_query: RLWECiphertext,
    server_set: List[int],
    bfv: BFVScheme,
    rlk: tuple,
    rng: random.Random | None = None,
) -> RLWECiphertext:
    r_gen = rng if rng is not None else random
    poly = poly_from_roots(server_set, bfv.t)
    ct_eval = eval_poly_bfv_tree(ct_query, poly, bfv, rlk)
    rand_mask = [r_gen.randrange(1, bfv.t) for _ in range(bfv.n)]
    return bfv.mul_plain(ct_eval, bfv.encode_batch(rand_mask))


def fhe_psi_client_extract(
    ct_resp: RLWECiphertext,
    client_items: List[int],
    sk: List[int],
    bfv: BFVScheme,
) -> List[int]:
    slots = bfv.decode_batch(bfv.decrypt(ct_resp, sk))
    return [item for item, slot_val in zip(client_items, slots) if slot_val == 0]
