# Day 12: SIMD Batching (Chinese Remainder Theorem over $R_t$)

## 1. Why SIMD Packing Changes Everything
Without batching, encrypting a single integer into a polynomial of degree $N = 8192$ wastes $8191/8192$ of the ciphertext capacity!
**Smart–Vercauteren SIMD Batching** packs a vector of **$N$ independent integers** $(v_0, v_1, \dots, v_{N-1}) \in \mathbb{Z}_t^N$ into **one plaintext polynomial** $m(X) \in R_t = \mathbb{Z}_t[X]/(X^N + 1)$ such that:
- Polynomial addition in $R_t$ $\Longleftrightarrow$ **elementwise vector addition**!
- Polynomial multiplication in $R_t$ $\Longleftrightarrow$ **elementwise vector multiplication**!

---

## 2. How Does It Work? (CRT on Polynomial Rings!)
Choose the plaintext modulus $t$ to be a prime satisfying:
$$t \equiv 1 \pmod{2N}$$
Just like NTT over $\mathbb{Z}_q$, $X^N + 1$ splits completely modulo $t$ into $N$ distinct linear factors:
$$X^N + 1 \equiv \prod_{k=0}^{N-1} (X - \alpha_k) \pmod t$$
By the **Chinese Remainder Theorem for Polynomial Rings**:
$$R_t = \frac{\mathbb{Z}_t[X]}{(X^N + 1)} \;\cong\; \prod_{k=0}^{N-1} \frac{\mathbb{Z}_t[X]}{(X - \alpha_k)} \;\cong\; \mathbb{Z}_t^N$$
The isomorphism maps $m(X) \mapsto \big(m(\alpha_0), m(\alpha_1), \dots, m(\alpha_{N-1})\big) \pmod t$!
- **Encode (Slots $\to$ Poly)**: Inverse NTT modulo $t$!
- **Decode (Poly $\to$ Slots)**: Forward NTT modulo $t$!

### Ordering Roots for Rotations (Preview of Day 13)
If we order the roots $\alpha_k$ in powers of $5 \bmod 2N$:
$$\alpha_{0, j} = \psi^{5^j \bmod 2N}, \qquad \alpha_{1, j} = \psi^{-5^j \bmod 2N}, \qquad j \in \{0, \dots, N/2 - 1\}$$
then the $N$ slots naturally form a **$2 \times (N/2)$ matrix**! Tomorrow you'll see that $X \mapsto X^5$ cyclically shifts **both rows** simultaneously!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `batch_encode(slots, n, t)` and `batch_decode(poly, n, t)` using the $2 \times (N/2)$ Galois-ordered root mapping.
2. Verify that `BFV.mul(Enc(encode(u)), Enc(encode(v)))` computes the elementwise product `[u[i]*v[i] % t]` across all $N$ slots in a single homomorphic multiplication!
3. **Application**: Implement `batched_relu_approx_or_poly(ct_vec, bfv, rlk)` to evaluate $f(x) = x^2 + 3x + 1 \pmod t$ across $N$ users' encrypted records in parallel!
