"""Day 28 Reference Solution."""

from __future__ import annotations

import random
from typing import List

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, inv_mod
from he_core.ntt import NTTContext
from he_core.poly import poly_add, poly_mul_schoolbook, poly_sub


def poly_inv_mod_q(poly: List[int], ntt: NTTContext) -> List[int]:
    evals = ntt.forward([x % ntt.q for x in poly])
    inv_evals = [inv_mod(e, ntt.q) for e in evals]
    return ntt.inverse(inv_evals)


def li_micciancio_recover_key(
    ct: CKKSCiphertext,
    oracle_z: List[complex],
    ckks: CKKSScheme,
    ntt: NTTContext,
) -> List[int]:
    phi_hat = ckks.encode(oracle_z, scale=ct.scale)
    rhs = poly_sub(phi_hat, ct.c0, ct.q)
    c1_inv = poly_inv_mod_q(ct.c1, ntt)
    s_mod = ntt.mul(rhs, c1_inv)
    return [centered_mod(x, ct.q) for x in s_mod]


def protected_ckks_decrypt(
    ct: CKKSCiphertext,
    sk: List[int],
    ckks: CKKSScheme,
    flood_sigma: float = 5000.0,
    round_decimals: int = 3,
    rng: random.Random | None = None,
) -> List[float]:
    r = rng if rng is not None else random
    raw = poly_add(ct.c0, poly_mul_schoolbook(ct.c1, sk, ct.q), ct.q)
    flooded = [centered_mod(x, ct.q) + int(round(r.gauss(0.0, flood_sigma))) for x in raw]
    dec = ckks.decode(flooded, ct.scale)
    return [round(v.real, round_decimals) for v in dec]
