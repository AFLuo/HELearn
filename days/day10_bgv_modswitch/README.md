# Day 10: BGV Construction & Modulus Switching

## 1. BFV vs BGV: MSB vs LSB Encoding
Yesterday in **BFV**, $m$ sat in the **MSBs** ($\Delta m + e$) and multiplication divided by $\Delta$ immediately.
In **BGV** (Brakerski–Gentry–Vaikuntanathan), $m$ sits in the **LSBs**:
$$c_0 + c_1 s = m + t \cdot e \pmod{q_\ell}$$
- **Decryption**: Compute $\phi = \text{centered\_mod}(c_0 + c_1 s, \; q_\ell)$, then $m = \phi \bmod t$.
- **Multiplication**: Just multiply modulo $q_\ell$ directly! No $\mathbb{Z}$-lift or $t/q$ division needed during tensoring:
  $$(m_1 + t e_1)(m_2 + t e_2) = m_1 m_2 + t(m_1 e_2 + m_2 e_1 + t e_1 e_2) \pmod{q_\ell}$$
  Wait: Notice that the noise got multiplied by $\approx t e_1 \sim \|e_{\text{new}}\| \approx \|e\|^2$! Without control, after depth $L$, noise grows to $\|e\|^{2^L}$!

---

## 2. Modulus Switching: Turning Exponential Noise into Linear Depth Noise
How does BGV tame $\|e\|^2$? **Modulus Switching** from $q_\ell$ down to a smaller $q_{\ell-1} = q_\ell / p_\ell$ (where primes $p_i \equiv 1 \pmod t$ so $q_\ell \equiv q_{\ell-1} \equiv 1 \pmod t$):

Suppose $c_0 + c_1 s = m + t e + k \cdot q_\ell$.
We scale $(c_0, c_1)$ by $q_{\ell-1} / q_\ell$, **adjusting each coefficient by at most $\lfloor t/2 \rfloor$ so that $c'_i \equiv c_i \pmod t$**:
$$c'_i = \left\lfloor \frac{q_{\ell-1}}{q_\ell} c_i \right\rceil + \tau_i \pmod{q_{\ell-1}}, \qquad \tau_i \equiv c_i - \left\lfloor \frac{q_{\ell-1}}{q_\ell} c_i \right\rceil \pmod t$$
Let's see what happens to the decryption phase!
1. Because $c'_i \equiv c_i \pmod t$ and $q_{\ell-1} \equiv q_\ell \pmod t$, reducing $c'_0 + c'_1 s$ modulo $q_{\ell-1}$ preserves **$m \bmod t$** identically!
2. Meanwhile, the noise magnitude drops by the factor $\frac{q_{\ell-1}}{q_\ell} = \frac{1}{p_\ell}$:
   $$\|e_{\text{new}}\| \approx \frac{1}{p_\ell} \|e_{\text{old}}\| + \underbrace{\|\tau_0 + \tau_1 s\|}_{\text{small additive rounding noise } B_{\text{scale}}}$$
If we choose $p_\ell \approx \|e_{\text{old}}\|$ (the noise growth factor of one multiplication), then after `Mul -> Relin -> ModSwitch`, **the noise magnitude returns to $O(B_{\text{scale}})$**!
Thus, a depth-$L$ circuit only needs $\log Q \approx L \cdot \log p$ bits instead of $2^L$!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `bgv_mod_switch(ct, q_new, t)` preserving $c'_i \equiv c_i \pmod t$.
2. Implement `bgv_mul(ct1, ct2, rlk_dict, q_chain, t, do_mod_switch=True)`.
3. Observe how `noise_norm` drops sharply after `bgv_mod_switch`!
