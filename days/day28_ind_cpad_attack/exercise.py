"""Day 28 Exercise: Li-Micciancio IND-CPA^D Key-Recovery Attack on Raw CKKS & Defenses."""

from __future__ import annotations

import random
from typing import List

from he_core.ckks import CKKSCiphertext, CKKSScheme
from he_core.math_utils import centered_mod, inv_mod
from he_core.ntt import NTTContext


def poly_inv_mod_q(poly: List[int], ntt: NTTContext) -> List[int]:
    """Compute multiplicative inverse of poly in Z_q[X]/(X^N + 1) using NTT pointwise inversion."""
    # TODO: evals = ntt.forward(poly); if any eval == 0 raise ValueError; invert each eval mod q; ntt.inverse!
    raise NotImplementedError


def li_micciancio_recover_key(
    ct: CKKSCiphertext,
    oracle_z: List[complex],
    ckks: CKKSScheme,
    ntt: NTTContext,
) -> List[int]:
    """Recover secret key `sk` from ONE raw CKKS decryption output `oracle_z`!

    Hints:
    - Reconstruct phi_hat = ckks.encode(oracle_z, scale=ct.scale) (which computes round(scale * Re(V^-1 [z, conj(z)]))).
    - Compute rhs = (phi_hat - ct.c0) mod ct.q.
    - Solve c1 * s == rhs (mod q) via s = ntt.mul(rhs, poly_inv_mod_q(ct.c1, ntt)).
    - Return centered_mod coefficients!
    """
    # TODO
    raise NotImplementedError


def protected_ckks_decrypt(
    ct: CKKSCiphertext,
    sk: List[int],
    ckks: CKKSScheme,
    flood_sigma: float = 5000.0,
    round_decimals: int = 3,
    rng: random.Random | None = None,
) -> List[float]:
    """IND-CPA^D hardened CKKS decryption: add flooding noise + round output decimals."""
    # TODO:
    # 1. Compute raw phase = centered_mod(c0 + c1*s, ct.q).
    # 2. Add fresh Gaussian flooding noise round(rng.gauss(0, flood_sigma)) to each coeff.
    # 3. Decode with ckks.decode(..., ct.scale), take real part, and round to `round_decimals`!
    raise NotImplementedError
