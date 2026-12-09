# Day 07: Ciphertext Tensoring & Why Multiplication Explodes Ciphertext Size and Noise

## 1. Treating a Ciphertext as a Linear Polynomial in $s$
Recall from Day 6 that a valid RLWE ciphertext $(c_0, c_1)$ satisfies:
$$c_0 + c_1 s = \mu + e \pmod q$$
(Using LSB encoding $\mu = m + t e$ as in BGV, or raw $\mu$ scaled later as in BFV).
Think of $C(s) = c_0 + c_1 s$ as a **degree-1 polynomial in the secret key $s$**.

What happens if we multiply two ciphertexts $C_1(s)$ and $C_2(s)$?
$$C_1(s) \cdot C_2(s) = (c_{1,0} + c_{1,1} s)(c_{2,0} + c_{2,1} s) = d_0 + d_1 s + d_2 s^2$$
where:
- $d_0 = c_{1,0} c_{2,0}$
- $d_1 = c_{1,0} c_{2,1} + c_{1,1} c_{2,0}$
- $d_2 = c_{1,1} c_{2,1}$

### Two Immediate Problems!
1. **Ciphertext Expansion**: $(c_0, c_1)$ had 2 polynomials; $(d_0, d_1, d_2)$ now has **3 polynomials** (degree 2 in $s$). Multiplying $k$ ciphertexts without reduction grows ciphertext size to $k + 1$ polynomials!
2. **Noise Explosion**: If $C_1(s) = m_1 + t e_1$ and $C_2(s) = m_2 + t e_2$, then:
   $$C_1(s) C_2(s) = m_1 m_2 + t (m_1 e_2 + m_2 e_1 + t e_1 e_2)$$
   The noise multiplied! After $L$ multiplications without modulus switching, noise grows as **$\|e\|^{2^L}$** (doubly exponential in $L$)!

---

## 2. Degree-2 Decryption
Before we learn how to compress $(d_0, d_1, d_2)$ back to 2 polynomials tomorrow (Relinearization, Day 8), you can verify multiplicative homomorphism right now by decrypting with $(1, s, s^2)$:
$$\phi = \text{centered\_mod}(d_0 + d_1 s + d_2 s^2, \; q), \qquad m_1 m_2 = \phi \bmod t$$

---

## 3. Coding Exercise (`exercise.py`)
1. Implement BGV-style LSB encryption `lsb_encrypt(m, sk, q, t)` where $c_0 + c_1 s = m + t e \pmod q$.
2. Implement `tensor_mul(ct1, ct2)` producing degree-2 ciphertext `(d0, d1, d2)`.
3. Implement `decrypt_deg2(ct_deg2, sk)` and `measure_deg2_noise(ct_deg2, sk)` to observe how noise jumps on multiplication!
