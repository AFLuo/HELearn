# Day 02: Polynomial Quotient Rings $R_q = \mathbb{Z}_q[X]/(X^N + 1)$

## 1. Why Polynomial Rings?
Standard LWE operates on vectors $\mathbb{Z}_q^n$, requiring $O(n^2)$ public key size and $O(n^2)$ work per multiplication. **Ring-LWE** replaces vectors with elements of a polynomial ring:
$$R = \mathbb{Z}[X] / (X^N + 1), \qquad R_q = \mathbb{Z}_q[X] / (X^N + 1)$$
where $N = 2^k$ is a power of 2.

### Why $\Phi_{2N}(X) = X^N + 1$?
1. **Irreducible over $\mathbb{Q}$**: When $N = 2^k$, $X^N + 1$ is the $2N$-th cyclotomic polynomial $\Phi_{2N}(X)$. This prevents algebraic subfield attacks and ensures ideal-lattice structure.
2. **Negacyclic Wrap-Around**: Whenever multiplication produces $X^N$, we reduce $X^N \equiv -1$, so for $i + j \ge N$:
   $$X^i \cdot X^j = X^{i+j} = -X^{i+j-N} \pmod{X^N + 1}$$
   This corresponds to **negacyclic convolution** (a skew-circulant matrix-vector product!).
3. **Splitting in $\mathbb{Z}_q$**: If $q \equiv 1 \pmod{2N}$, $X^N + 1$ splits completely into $N$ linear factors mod $q$, enabling both the **NTT** (Day 3) and **SIMD batching** (Day 12)!

---

## 2. Centered Modular Arithmetic (Crucial for Noise!)
In standard CS, `x % q` returns values in $\{0, 1, \dots, q-1\}$.
In lattice cryptography, **noise $e$ is small around $0$** (e.g., $e \in \{-3, \dots, 3\}$). Modulo $q = 12289$, `-2 mod q` is `12287`, which looks huge unless we lift it back to the **centered representative** in $[-\lfloor q/2 \rfloor, \lfloor q/2 \rfloor]$ (or $[-q/2, q/2)$ for even $q$):
$$\text{centered\_mod}(x, q) = \begin{cases} r & \text{if } r < \lceil q/2 \rceil \\ r - q & \text{otherwise} \end{cases}, \quad r = x \bmod q$$
In FHE, **noise norm** $\|e\|_\infty = \max_i |\text{centered\_mod}(e_i, q)|$ determines whether decryption succeeds!

---

## 3. Application: Coefficient Packing for Inner Products
Suppose you pack vector $\mathbf{a} = (a_0, a_1, \dots, a_{N-1})$ into $A(X) = \sum_{i=0}^{N-1} a_i X^i$ and reverse-negated vector $\mathbf{b}$ into:
$$B(X) = b_0 - \sum_{i=1}^{N-1} b_i X^{N-i}$$
What is the constant term (coefficient of $X^0$) of $A(X) \cdot B(X) \pmod{X^N + 1}$?
- $a_0 b_0$ contributes to $X^0$.
- For $i \ge 1$: $a_i X^i \cdot (-b_i X^{N-i}) = -a_i b_i X^N \equiv +a_i b_i \pmod{X^N + 1}$!
So the constant term is literally the **dot product** $\langle \mathbf{a}, \mathbf{b} \rangle$! This trick is used in LWE-to-RLWE packing, SealPIR, and TFHE Sample Extraction!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `centered_mod(x, q)` and `poly_inf_norm(p, q)`.
2. Implement `negacyclic_mul(a, b, q)` in $R_q = \mathbb{Z}_q[X]/(X^N + 1)$.
3. Implement `encode_for_inner_product(b, q)` and verify that `(A * encode_for_inner_product(b))[0] == <a, b> mod q`!
