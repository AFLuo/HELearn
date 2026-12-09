"""Day 20 Exercise: Sample Extraction, LWE Key Switching, PBS, Homomorphic NAND & ReLU."""

from __future__ import annotations

from typing import Callable, List, Tuple

from he_core.math_utils import rounded_div
from he_core.rlwe import balanced_digit_decompose
from he_core.tfhe import LWECiphertext, RLWECt, TFHEScheme


def sample_extract(acc: RLWECt) -> LWECiphertext:
    """Extract constant-term LWE ciphertext under flattened RLWE key from RLWE accumulator."""
    # TODO: a_lwe[0] = acc.a[0] % Q; for k in 1..N-1: a_lwe[k] = (-acc.a[N - k]) % Q; b_lwe = acc.b[0] % Q.
    raise NotImplementedError


def lwe_key_switch(
    ct_in: LWECiphertext,
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    """Switch LWE ciphertext from flattened rlwe_sk (mod Q) back to small lwe_sk (mod lwe_q)."""
    # TODO:
    # 1. Start with a_out = [0]*lwe_n, b_out = ct_in.b % Q.
    # 2. For each (a_k, ksk_row), decompose [a_k] in balanced base ksk_base mod Q.
    # 3. Subtract d * kct.a and d * kct.b mod Q.
    # 4. Mod-switch (a_out, b_out) from Q to tfhe.lwe_q using rounded_div.
    raise NotImplementedError


def programmable_bootstrap(
    lwe_ct: LWECiphertext,
    lut_fn: Callable[[int], int],
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    """Full PBS: build test_poly from lut_fn -> blind_rotate -> sample_extract -> lwe_key_switch."""
    # TODO
    raise NotImplementedError


def homomorphic_nand(
    ct1: LWECiphertext,
    ct2: LWECiphertext,
    bk: List[Tuple[List[RLWECt], List[RLWECt]]],
    ksk_bundle: Tuple[int, List[List[LWECiphertext]]],
    tfhe: TFHEScheme,
) -> LWECiphertext:
    """Evaluate NAND(b1, b2) where bits {0, 1} are encoded at centers (4 + 8*bit) * lwe_q / (2*N).

    Adding ct1 + ct2 puts b1 + b2 in {0, 1, 2} at slots around {8, 16, 24} (since 4+4=8, 4+12=16, 12+12=24 < N=32!).
    LUT outputs (4 + 8 * nand_bit) * rlwe_q // (2*N).
    """
    # TODO
    raise NotImplementedError
