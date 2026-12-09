# Day 16: CKKS Rescaling, Level Alignment & Approximate Polynomials

## 1. The Scale Explosion Problem in CKKS
Yesterday we encoded real vectors with scale $\Delta$.
When you multiply two CKKS ciphertexts $\text{ct}_1$ (scale $\Delta$) and $\text{ct}_2$ (scale $\Delta$):
$$(\Delta m_1 + e_1)(\Delta m_2 + e_2) = \Delta^2 (m_1 m_2) + \Delta (m_1 e_2 + m_2 e_1) + e_1 e_2 \pmod{q_\ell}$$
The scale squared to $\Delta^2$! After 3 multiplications without rescaling, the scale would be $\Delta^8$ (e.g., $2^{320}$), overflowing $q$!

---

## 2. Rescaling: Dividing Out $p_\ell \approx \Delta$
Just like BGV modulus switching, CKKS uses a chain of primes $p_0, p_1, \dots, p_L$ where **$p_1, \dots, p_L \approx \Delta$** and $q_\ell = \prod_{i=0}^\ell p_i$:
$$\text{Rescale}(\text{ct}_\ell): \qquad c'_i = \left\lfloor \frac{c_i}{p_\ell} \right\rceil \bmod q_{\ell-1}, \qquad \Delta' = \frac{\Delta_{\text{in}}}{p_\ell} \approx \Delta$$
Look at what happens to the phase:
$$c'_0 + c'_1 s \equiv \frac{\Delta^2}{p_\ell} m_1 m_2 + \frac{\Delta(m_1 e_2 + m_2 e_1)}{p_\ell} + \text{rounding\_err} \pmod{q_{\ell-1}}$$
Both the message scale **and** the noise shrink by $p_\ell \approx \Delta$!

### Level & Scale Alignment Rules (Crucial!)
Before calling `add(ct1, ct2)`:
1. **Level Match**: If `ct1.level > ct2.level`, drop primes from `ct1` via `mod_drop(ct1)` (`c_i % q_{level-1}` — NO division!) until `ct1.level == ct2.level`.
2. **Scale Match**: Notice that if `ct1` was freshly encrypted ($\Delta$) and `ct2` was multiplied & rescaled ($\Delta^2 / p_\ell$), their scales differ slightly unless $p_\ell = \Delta$ or `mod_drop` preserves scale. In production CKKS (like SEAL/OpenFHE `FLEXIBLEAUTO`), rescaling slightly drifts scales or normalizes them with a constant factor!

---

## 3. Application: Encrypted Sigmoid $\sigma(x)$ via Taylor Polynomial
In privacy-preserving ML inference (Days 24–25), activation functions like $\sigma(x) = \frac{1}{1 + e^{-x}}$ are non-polynomial. Over $x \in [-2, 2]$, the degree-3 Maclaurin approximation is:
$$\sigma(x) \approx 0.5 + 0.25 x - \frac{1}{48} x^3$$
Evaluating this takes **2 multiplicative levels** ($x^2 = x \cdot x$, $x^3 = x^2 \cdot x$, plus level alignment to add $0.25 x$ and $0.5$)!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `ckks_rescale(ct, primes, q_chain)` and `ckks_mod_drop(ct, q_chain)`.
2. Implement `ckks_level_aligned_add(ct1, ct2, q_chain)`.
3. Implement `encrypted_sigmoid_deg3(ct_x, ckks, rlk_dict)` using CKKS Rescaling and Level Alignment!
