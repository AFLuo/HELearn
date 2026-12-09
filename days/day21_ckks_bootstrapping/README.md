# Day 21: CKKS & BGV/BFV Bootstrapping Overview (`SlotToCoeff` & `EvalMod`)

## 1. Why Is CKKS/BGV Bootstrapping Different from TFHE?
In TFHE (Day 20), bootstrapping refreshes **1 scalar LWE ciphertext** via a lookup table in a polynomial exponent.
In CKKS (and BGV/BFV), a single ciphertext packs **$N/2$ (or $N$) SIMD slots**! We want to refresh **all $N/2$ slots at once** without unpacking into $N/2$ LWE ciphertexts.

---

## 2. The 4 Stages of CKKS Bootstrapping (Cheon–Han–Kim–Stehlé)
Suppose a CKKS ciphertext $(c_0, c_1)$ is at the bottom level $q_0$ with phase:
$$c_0 + c_1 s = \Delta m + e + K \cdot q_0 \quad (\text{over } \mathbb{Z}[X]/(X^N+1))$$
We want to remove the modular wrap-around $K \cdot q_0$ **homomorphically** so we can raise the modulus back up to $Q_L$!

1. **ModRaise ($q_0 \to Q_L$)**: Simply treat $(c_0, c_1)$ as polynomials modulo a huge modulus $Q_L \gg q_0$.
   Now the phase modulo $Q_L$ is **$m_{\text{coeff}}(X) + K(X) \cdot q_0$**! Notice the wrap-around $K(X) \cdot q_0$ sits in the **coefficients**, NOT the slots!
2. **`CoeffToSlot`**: Homomorphically apply the Canonical Embedding matrix $V$ (using Halevi–Shoup diagonal matmul + rotations!) to move the polynomial coefficients $m_i + K_i q_0$ into the **$N/2$ complex slots**!
3. **`EvalMod` (Homomorphic Modular Reduction)**: Now each slot holds $t = \frac{m_i}{q_0} + K_i$ (a small number plus an integer $K_i \in [-K, K]$!). We must strip off $K_i$ homomorphically using a polynomial approximation of:
   $$f(t) = t - \lfloor t \rceil \;\approx\; \frac{1}{2\pi} \sin(2\pi t)$$
   (In production CKKS, $\sin(2\pi t)$ is approximated via **Chebyshev polynomials** + double-angle formula $\cos(2\theta) = 2\cos^2\theta - 1$ for high precision across $K \approx 10$–$20$!)
4. **`SlotToCoeff`**: Apply the inverse linear transform $V^{-1}$ to pack the cleaned coefficients back into $m(X)$ at a usable remaining level (e.g. $L_{\text{avail}} \approx 10$ levels out of $L = 25$)!

> [!IMPORTANT]
> **Key Takeaway for PET Applications**: CKKS bootstrapping is *amortized fast* (refreshing 32,768 slots at once), **consumes ~10–15 levels** of the modulus chain itself, and leaves ~10–15 usable levels before the next bootstrap!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `chebyshev_eval_mod(x_vals, k_max, degree)` — fit a Chebyshev polynomial approximation of the centered modular reduction function $t \mapsto t - \text{round}(t)$ (or $\frac{1}{2\pi}\sin(2\pi t)$) on $[-k_{\max} - \epsilon, \; k_{\max} + \epsilon]$? Actually even cleaner: fit a Chebyshev polynomial to $\frac{1}{2\pi} \sin(2\pi t)$ on $[-K - 0.1, K + 0.1]$ (or use the exact Chebyshev nodes of `sin(2*pi*t)/(2*pi)` + double-angle cosine step!), and verify it strips integer offsets $K \in \{-2, -1, 0, 1, 2\}$ from small fractional messages $|\epsilon| \le 0.05$!
2. Implement `plaintext_coeff_to_slot_and_back` + encrypted `ckks_coeff_to_slot_step` on a small $N=8$ CKKS instance using diagonal matrix-vector multiply!
