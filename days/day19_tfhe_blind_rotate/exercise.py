"""Day 19 Exercise: TFHE Blind Rotation (Homomorphic Accumulator)."""

from __future__ import annotations

from typing import List, Tuple

from he_core.tfhe import LWECiphertext, RLWECt, TFHEScheme


def multiply_by_x_power(poly: List[int], exp: int, q: int) -> List[int]:
    """Multiply poly by X^exp modulo (X^N + 1) and q."""
    # TODO: Compute e = exp % (2 * N). Shift each coeff i to (i + e) % (2 * N),
    # negating mod q when index >= N.
    raise NotImplementedError


def blind_rotate(
    lwe_ct: LWECiphertext,
    test_poly: List[int],
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    tfhe: TFHEScheme,
) -> RLWECt:
    """Compute RLWE(X^{-(b_tilde - <a_tilde, s>)} * test_poly) via chained CMux gates."""
    # TODO:
    # 1. Mod-switch lwe_ct.b and lwe_ct.a from lwe_ct.q to 2 * tfhe.rlwe_n using rounded_div.
    # 2. Initialize acc = RLWECt(a=[0]*N, b=multiply_by_x_power(test_poly, (-b_tilde) % (2*N), Q), q=Q).
    # 3. For ai, bk_i in zip(a_tilde, bk):
    #      acc_rot = RLWECt(a=multiply_by_x_power(acc.a, ai, Q), b=multiply_by_x_power(acc.b, ai, Q), q=Q)
    #      acc = tfhe.cmux(bk_i, acc, acc_rot)
    raise NotImplementedError
