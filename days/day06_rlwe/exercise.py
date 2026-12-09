"""Day 06 Exercise: Ring-LWE Encryption & Coefficient-Packed Encrypted Inner Product."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Tuple

from he_core.math_utils import centered_mod, rounded_div, sample_cbd, sample_ternary, sample_uniform
from he_core.ntt import NTTContext
from he_core.poly import poly_add, poly_mul_schoolbook, poly_neg


@dataclass
class RLWECt:
    c0: List[int]
    c1: List[int]
    q: int
    t: int


def rlwe_keygen(
    n: int, q: int, eta: int = 2, rng: random.Random | None = None, ntt: NTTContext | None = None
) -> Tuple[List[int], Tuple[List[int], List[int]]]:
    """Generate ternary secret key sk and public key pk = (-a*sk + e, a) mod q."""
    # TODO
    raise NotImplementedError


def rlwe_encrypt_pk(
    msg_coeffs: List[int],
    pk: Tuple[List[int], List[int]],
    q: int,
    t: int,
    eta: int = 2,
    rng: random.Random | None = None,
    ntt: NTTContext | None = None,
) -> RLWECt:
    """Public-key RLWE encryption of msg_coeffs mod t scaled by delta = q // t."""
    # TODO
    raise NotImplementedError


def rlwe_decrypt(ct: RLWECt, sk: List[int], ntt: NTTContext | None = None) -> List[int]:
    """Decrypt RLWE ciphertext back to coefficients in [0, t - 1]."""
    # TODO
    raise NotImplementedError


def rlwe_add(ct1: RLWECt, ct2: RLWECt) -> RLWECt:
    """Homomorphically add two RLWE ciphertexts."""
    # TODO
    raise NotImplementedError


def rlwe_mul_plain(ct: RLWECt, plain_poly: List[int], ntt: NTTContext | None = None) -> RLWECt:
    """Multiply RLWE ciphertext by plaintext polynomial mod t (no relinearization needed)."""
    # TODO
    raise NotImplementedError


def encrypted_inner_product(ct_x: RLWECt, weights: List[int], ntt: NTTContext | None = None) -> RLWECt:
    """Compute RLWE ciphertext whose constant term (index 0) decrypts to <x, weights> mod t."""
    # TODO: Pack `weights` using Day 2's inner-product encoding, then call rlwe_mul_plain.
    raise NotImplementedError
