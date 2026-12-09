"""Day 10 Exercise: BGV Construction & Modulus Switching."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from he_core.math_utils import centered_mod, rounded_div
from he_core.poly import poly_add, poly_inf_norm, poly_mul_schoolbook
from he_core.rlwe import apply_key_switch


@dataclass
class BGVCt:
    c0: List[int]
    c1: List[int]
    level: int
    q: int


def bgv_decrypt(ct: BGVCt, sk: List[int], t: int) -> List[int]:
    """Decrypt BGV ciphertext at level ct.level: centered_mod(c0 + c1*s, q) % t."""
    # TODO
    raise NotImplementedError


def bgv_noise_norm(ct: BGVCt, sk: List[int]) -> int:
    """Measure ||centered_mod(c0 + c1*s, q)||_inf."""
    # TODO
    raise NotImplementedError


def bgv_mod_switch(ct: BGVCt, q_new: int, t: int) -> BGVCt:
    """Mod-switch BGV ciphertext from ct.q to q_new (assume q_new == ct.q == 1 mod t).

    For each centered coefficient x:
      y = rounded_div(x * q_new, ct.q)
      diff = centered_mod(x - y, t)
      new_coeff = (y + diff) % q_new
    """
    # TODO
    raise NotImplementedError


def bgv_mul_and_relin(
    ct1: BGVCt, ct2: BGVCt, rlk: tuple, q_chain: List[int], t: int, do_mod_switch: bool = True
) -> BGVCt:
    """Multiply two same-level BGV ciphertexts, relinearize, and optionally mod-switch down 1 level."""
    # TODO
    raise NotImplementedError
