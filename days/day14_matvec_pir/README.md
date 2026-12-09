# Day 14: Phase 2 Capstone — Halevi-Shoup Encrypted Matrix-Vector Multiply & PIR

## 1. Why Naive Row-by-Row Matrix-Vector Multiply Is Slow
If you pack each row of a $d \times d$ matrix $M$ and compute $d$ separate dot products (Day 13), you spend:
- $d \log_2 d$ rotations, AND
- you end up with $d$ separate ciphertexts (one scalar per ciphertext!) instead of one packed output vector!

---

## 2. The Halevi–Shoup Diagonal Method (Core of Gazelle, Orion & PIR)
Instead of rows, slice $M$ along its **$d$ cyclic diagonals** ($k = 0, 1, \dots, d - 1$):
$$\mathbf{diag}_k(M)[j] = M\big[j, \; (j + k) \bmod d\big], \qquad j \in \{0, \dots, d-1\}$$
Then:
$$(M \cdot \mathbf{v})[j] = \sum_{k=0}^{d-1} M[j, (j+k)\bmod d] \cdot v[(j+k)\bmod d] = \sum_{k=0}^{d-1} \Big(\mathbf{diag}_k(M) \odot \text{RotateLeft}(\mathbf{v}, k)\Big)[j]$$

### Why PET Engineers Love This Method
1. **Depth = 1** (only ciphertext-plaintext multiplications—super fast and tiny noise!).
2. **Packed Output**: The entire output vector $M\mathbf{v}$ stays packed in **one ciphertext**, ready for the next layer!
3. **Only $d - 1$ rotations** (and with Baby-Step Giant-Step hoisting on Day 29, just $2\sqrt{d}$ rotations!).

---

## 3. Connection to Private Information Retrieval (PIR)
In single-server PIR, a database is arranged as a $d$-row table $D$ (each row having $w$ columns/slots, or $d$ items). The client sends a **one-hot encrypted query vector** $\mathbf{q} = \text{Enc}(\mathbf{e}_{i^*})$ where $q_{i^*} = 1$ and $q_j = 0$ for $j \neq i^*$.
Computing $D^T \cdot \mathbf{q}$ via the diagonal method (or a plaintext-diagonal dot product) privately retrieves item $D[i^*]$ without the server learning $i^*$!

---

## 4. Coding Exercise (`exercise.py`)
1. Implement `extract_diagonals(matrix)` for a $d \times d$ matrix ($d = N/2$).
2. Implement `halevi_shoup_matvec(matrix, ct_vec, bfv, rot_keys)` using BFV SIMD batching + rotations (rotations only inside row 0 of size $d = N/2$).
3. Implement `pir_query_matrix(db_matrix, ct_one_hot, bfv, rot_keys)` to retrieve a database column/record privately!
