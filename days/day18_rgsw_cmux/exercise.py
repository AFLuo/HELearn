"""Day 18 Exercise: RGSW Encryption, External Product & Homomorphic CMux Gate."""

from __future__ import annotations

import random
from typing import List, Tuple

from he_core.poly import poly_add, poly_mul_schoolbook, poly_scalar_mul, poly_sub
from he_core.rlwe import balanced_digit_decompose, gadget_ell
from he_core.tfhe import RLWECt, TFHEScheme


def rgsw_encrypt(
    m_poly: List[int], sk: List[int], tfhe: TFHEScheme
) -> Tuple[List[RLWECt], List[RLWECt]]:
    """Encrypt m_poly as RGSW = Z + m * G with balanced base-B gadget."""
    # TODO: For j in 0..ell-1:
    # top_rows[j] = RLWE(0) + (B^j * m_poly, 0) mod Q
    # bot_rows[j] = RLWE(0) + (0, B^j * m_poly) mod Q
    raise NotImplementedError


def external_product(
    ct: RLWECt, rgsw: Tuple[List[RLWECt], List[RLWECt]], base: int
) -> RLWECt:
    """Compute RLWE x RGSW -> RLWE via gadget decomposition of ct.a and ct.b."""
    # TODO
    raise NotImplementedError


def cmux(
    sel_rgsw: Tuple[List[RLWECt], List[RLWECt]], ct0: RLWECt, ct1: RLWECt, base: int
) -> RLWECt:
    """Homomorphic multiplexer: ct0 + external_product(ct1 - ct0, sel_rgsw)."""
    # TODO
    raise NotImplementedError
