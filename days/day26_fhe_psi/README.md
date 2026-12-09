# Day 26: Private Set Intersection (FHE-PSI) & Private SQL Equality Queries

## 1. Unbalanced PSI via Homomorphic Encryption (Chen–Laine–Rindal)
Suppose a **Server** holds a large database set $Y = \{y_1, y_2, \dots, y_M\} \subset \mathbb{Z}_t$ (e.g., compromised password hashes or a watchlist), and a **Client** holds a much smaller query set $X = \{x_0, x_1, \dots, x_{N-1}\}$.
Unlike symmetric OPRF/GC-PSI where communication scales with $M$, **FHE-PSI** achieves communication proportional ONLY to the **client's small set $|X|$**!

### The Batched Set-Membership Polynomial
1. Client packs $X$ into a **single SIMD-batched BFV ciphertext** $\text{ct}_X$ and sends it to the Server.
2. Server defines the **vanishing polynomial** for its set $Y$:
   $$P_Y(x) = \prod_{j=1}^{M} (x - y_j) \pmod t$$
3. Server evaluates $P_Y(\text{ct}_X)$ homomorphically across all $N$ slots simultaneously (using a binary tree or Paterson–Stockmeyer powers in depth $\lceil \log_2 M \rceil$!).
4. **Zero-Preserving Random Masking (Crucial for Privacy!)**:
   If Server returned $P_Y(\text{ct}_X)$ directly, a non-matching element $x_i \notin Y$ would leak $P_Y(x_i) \neq 0$, revealing information about $Y$!
   Instead, Server samples a fresh random **nonzero** vector $\mathbf{r} \leftarrow (\mathbb{Z}_t^*)^N$ and computes:
   $$\text{ct}_{\text{resp}} = \text{encode}(\mathbf{r}) \odot P_Y(\text{ct}_X)$$
   - If $x_i \in Y$: $P_Y(x_i) = 0 \implies r_i \cdot 0 = 0$!
   - If $x_i \notin Y$: $r_i \cdot P_Y(x_i)$ is **uniformly random in $\mathbb{Z}_t^*$** (zero leakage about $Y$)!

5. Client decrypts $\text{ct}_{\text{resp}}$ and learns the intersection $\{x_i \mid \text{slot}_i == 0\}$!

---

## 2. Generalizing to Encrypted SQL `WHERE id = q`
The exact same trick powers private database queries! By Fermat's Little Theorem over prime $\mathbb{Z}_t$:
$$\text{eq}(a, b) = 1 - (a - b)^{t - 1} \pmod t$$
equals $1$ iff $a = b$, and $0$ otherwise!

---

## 3. Coding Exercise (`exercise.py`)
1. Implement `poly_from_roots(roots, t)` to expand $\prod_{j} (X - y_j) \bmod t$ into coefficient form $[c_0, c_1, \dots, c_M]$.
2. Implement `eval_poly_bfv_tree(ct_x, coeffs, bfv, rlk)` to evaluate a degree-$M$ polynomial in depth $\lceil \log_2 M \rceil$.
3. Implement `fhe_psi_server(ct_query, server_set, bfv, rlk, rng)` returning $\mathbf{r} \odot P_Y(\text{ct}_X)$, and `fhe_psi_client_extract(ct_resp, client_items, sk, bfv)`!
