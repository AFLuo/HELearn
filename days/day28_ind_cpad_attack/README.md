# Day 28: IND-CPA$^D$ & The Li–Micciancio Key-Recovery Attack on CKKS

## 1. Beyond IND-CPA: What Happens When Decrypted Outputs Are Shared?
Standard **IND-CPA** assumes an adversary *never* sees decrypted results of homomorphic computations.
In real PET applications (e.g., an ML API returning predictions, or a server decrypting threshold statistics), users **do** see decrypted outputs!
This security notion is called **IND-CPA$^D$** (IND-CPA with a Decryption Oracle on honestly evaluated ciphertexts).

---

## 2. Why Raw CKKS Breaks Under IND-CPA$^D$ (Li–Micciancio, Eurocrypt 2021)
Suppose a CKKS decryption oracle computes:
$$\mathbf{z} = \text{Decode}\!\left(\text{centered\_mod}(c_0 + c_1 s, \; q), \; \Delta\right)$$
Because CKKS has **no plaintext modulus rounding** (unlike BFV/BGV), $\mathbf{z}$ is a direct linear projection of the **exact noisy phase**:
$$\phi = c_0 + c_1 s = \Delta m + e_{\text{eval}} \pmod q$$
Wait: $V$ (the Canonical Embedding Vandermonde matrix) is invertible!
If an adversary observes $\mathbf{z}$ with enough floating-point precision (e.g., $\Delta$ small enough or `float64` relative to $q$):
1. Re-apply the inverse canonical embedding to $\mathbf{z}$:
   $$\hat{\phi} = \lfloor \Delta \cdot V^{-1}[\mathbf{z}, \overline{\mathbf{z}}] \rceil$$
   When $\mathbf{z}$ is returned unrounded, $\hat{\phi} = \phi = c_0 + c_1 s \pmod q$ **exactly** (or within $\pm 1$)!
2. Solve the linear congruence in $R_q$:
   $$c_1 \cdot s \equiv \hat{\phi} - c_0 \pmod q \quad \implies \quad s = c_1^{-1} (\hat{\phi} - c_0) \pmod q$$
In **ONE decryption query**, the adversary recovers the entire secret key $s$!
(Even if $q > 2^{53}$, $e_{\text{eval}}$ depends linearly on $s$—e.g. $e_1 \cdot e_2 s$—allowing linear regression / lattice recovery across multiple queries!)

---

## 3. Defenses: Noise Flooding & Output Rounding (CKKS-R / IND-CPA$^D$ Security)
To make CKKS IND-CPA$^D$-secure (Li–Micciancio–Raykova–Rindal / OpenFHE `NOISE_FLOODING_MULTIPARTY`):
1. **Noise Flooding**: Add fresh Gaussian noise $e_{\text{flood}}$ with $\sigma_{\text{flood}} \ge 2^{40} \cdot \|e_{\text{eval}}\|_\infty$ (or $2^{\lambda/2} B_{\text{err}}$) before decoding. This statistically drowns out $e_{\text{eval}}$ (requiring ~40 extra bits of $q_0$!).
2. **Precision Truncation / Rounding**: Round decrypted outputs to only the needed application precision (e.g., 3–4 decimal places), destroying LSB noise recovery!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `poly_inv_mod_q(poly, ntt)` (ring inverse $c_1^{-1} \bmod (X^N+1, q)$ in NTT domain!).
2. Implement `li_micciancio_recover_key(ct, oracle_z, ckks, ntt)` and watch it recover `sk` from **1 unprotected CKKS decryption**!
3. Implement `protected_ckks_decrypt(ct, sk, ckks, flood_sigma, round_decimals, rng)` and verify it defeats key recovery while preserving application accuracy!
