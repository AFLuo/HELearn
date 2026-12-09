# Day 03: Fast Polynomial Arithmetic via Number Theoretic Transform (NTT)

## 1. Why NTT Is the Heartbeat of Modern HE
Schoolbook multiplication in $R_q = \mathbb{Z}_q[X]/(X^N + 1)$ takes $O(N^2)$ operations. For realistic HE degrees ($N = 2^{13} = 8192$ to $2^{15} = 32768$), $N^2 \approx 10^8\text{--}10^9$ ops per multiply—far too slow!
The **Number Theoretic Transform (NTT)** is an exact finite-field analog of the FFT over $\mathbb{Z}_q$, reducing multiplication to **$O(N \log N)$** with **zero floating-point rounding error**.

---

## 2. Negacyclic NTT Construction
To evaluate $a(X) \in \mathbb{Z}_q[X]/(X^N + 1)$ at the $N$ roots of $X^N + 1 \equiv 0 \pmod q$, we require prime $q$ satisfying:
$$q \equiv 1 \pmod{2N}$$
Why? By Fermat's Little Theorem, $\mathbb{Z}_q^*$ is cyclic of order $q - 1$, so $2N \mid (q - 1)$ guarantees there exists a **primitive $2N$-th root of unity** $\psi \in \mathbb{Z}_q^*$ such that:
$$\psi^{N} \equiv -1 \pmod q, \qquad \psi^{2N} \equiv 1 \pmod q$$
Let $\omega = \psi^2 \bmod q$ (a primitive $N$-th root of unity). Then the $N$ roots of $X^N + 1$ are:
$$\psi, \; \psi \omega, \; \psi \omega^2, \; \dots, \; \psi \omega^{N-1}$$

### The Negacyclic Twist Trick
Evaluate $a(\psi \omega^k) = \sum_{i=0}^{N-1} a_i (\psi \omega^k)^i = \sum_{i=0}^{N-1} (a_i \psi^i) \omega^{ik} \pmod q$.
1. **Pre-twist**: Multiply each coefficient $a_i$ by $\psi^i \bmod q$ to form $\tilde{a}_i = a_i \psi^i \bmod q$.
2. **Standard Cyclic NTT** (using $\omega$): Compute $\hat{a}_k = \sum_{i=0}^{N-1} \tilde{a}_i \omega^{ik} \pmod q$ via Cooley-Tukey butterflies:
   $$(u, v) \leftarrow (u + w v, \; u - w v) \pmod q$$
3. **Pointwise Multiply**: $\hat{c}_k = \hat{a}_k \cdot \hat{b}_k \bmod q$ (in **evaluation domain**, both addition and multiplication are $O(N)$!).
4. **Inverse NTT + Un-twist**: Apply cyclic INTT with $\omega^{-1}$, divide by $N \bmod q$, and multiply by $\psi^{-i} \bmod q$.

> [!TIP]
> **Production Insight**: Real HE libraries (SEAL, OpenFHE, Lattigo) keep ciphertexts and keys *permanently in NTT domain* ("evaluation representation") as much as possible, leaving NTT domain only for non-linear scaling/rescaling or digit decomposition!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `find_primitive_2n_root(n, q)` to find $\psi$ such that $\psi^n \equiv -1 \pmod q$.
2. Implement iterative `ntt_forward(poly, n, q, psi)` and `ntt_inverse(evals, n, q, psi)`.
3. Implement `ntt_mul(a, b, n, q, psi)` and verify it matches `negacyclic_mul` from Day 2.
