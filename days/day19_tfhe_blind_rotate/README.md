# Day 19: TFHE/CGGI Blind Rotation (The Homomorphic Accumulator)

## 1. How Do You Compute a Non-Linear LUT on an Encrypted Value?
Given a noisy LWE ciphertext $(\mathbf{a}, b) \in \mathbb{Z}_q^n \times \mathbb{Z}_q$ with binary secret key $\mathbf{s} \in \{0, 1\}^n$ and phase:
$$\phi = b - \langle \mathbf{a}, \mathbf{s} \rangle \approx \Delta m \pmod q$$
we want to evaluate an arbitrary lookup table $f$ on $\phi$ **homomorphically** AND strip off the noise!

---

## 2. The Exponent-Encoding Trick
First, **modulus-switch** $(\mathbf{a}, b)$ from $q$ down to $2N$ (where $N$ is the RLWE polynomial degree):
$$\tilde{b} = \left\lfloor \frac{2N}{q} b \right\rceil \bmod 2N, \qquad \tilde{a}_i = \left\lfloor \frac{2N}{q} a_i \right\rceil \bmod 2N$$
Now the noisy phase is an integer $\tilde{\mu} = (\tilde{b} - \langle \tilde{\mathbf{a}}, \mathbf{s} \rangle) \bmod 2N$.

Next, encode the lookup table values into the coefficients of a **Test Polynomial**:
$$T(X) = \sum_{k=0}^{N-1} t_k X^k \in R_Q$$
Wait: what is the **constant term** (coefficient of $X^0$) of $X^{-\tilde{\mu}} \cdot T(X) \bmod (X^N + 1)$?
- If $0 \le \tilde{\mu} < N$: $t_{\tilde{\mu}} X^{\tilde{\mu}} \cdot X^{-\tilde{\mu}} = t_{\tilde{\mu}} X^0 \implies$ **constant term is $+t_{\tilde{\mu}}$**!
- If $N \le \tilde{\mu} < 2N$: $X^{-(\tilde{\mu})} = -X^{N - (\tilde{\mu} - N)} \implies$ **constant term is $-t_{\tilde{\mu}-N}$** (the *negacyclic* symmetry of TFHE!).

### Blind Rotation via Chained CMux Gates
How do we compute $\text{RLWE}\big(X^{-\tilde{\mu}} \cdot T(X)\big)$ **without knowing $\mathbf{s}$**?
Publish the **Bootstrapping Key**: $\text{BK}_i = \text{RGSW}(s_i)$ for $i = 0, \dots, n-1$ ($s_i \in \{0, 1\}$!).
1. Initialize trivial noiseless accumulator:
   $$\text{ACC} \leftarrow \big(0, \; X^{-\tilde{b}} \cdot T(X) \bmod (X^N + 1)\big)$$
2. For $i = 0, \dots, n-1$:
   $$\text{ACC} \leftarrow \text{CMux}\big(\text{BK}_i, \; \text{ACC}, \; X^{\tilde{a}_i} \cdot \text{ACC}\big)$$
   - If $s_i = 0$: $\text{ACC}$ stays unchanged.
   - If $s_i = 1$: $\text{ACC}$ gets multiplied by $X^{+\tilde{a}_i}$.

After $n$ steps, the total exponent applied to $T(X)$ is:
$$-\tilde{b} + \sum_{i=0}^{n-1} \tilde{a}_i s_i = -(\tilde{b} - \langle \tilde{\mathbf{a}}, \mathbf{s} \rangle) = -\tilde{\mu} \pmod{2N}$$
And because CMux uses external products, the noise grew only **additively**!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `multiply_by_x_power(poly, exp, Q)` modulo $X^N + 1$ and $Q$.
2. Implement `blind_rotate(lwe_ct, test_poly, bk, tfhe)`.
3. Verify that decrypting the resulting accumulator puts `test_poly[mu_tilde]` in coefficient 0!
