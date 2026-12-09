# Day 30: Final Capstone — Privacy-Preserving Multi-Party Scoring & Threshold Alerting

Congratulations on reaching Day 30! Today you integrate **construction mastery** and **PET system design** into a complete, end-to-end encrypted analytics pipeline.

## Architecture: Federated Risk Scoring with Threshold Decryption

```text
  Authority 1 (s1) ──┐                            ┌── Partial Decrypt + Smudge (d1)
                     ├──► Joint PK (pk)           │
  Authority 2 (s2) ──┘         │                  ├──► Combiner ──► Aggregate Risk Score p_bar
                               ▼                  │                 (rounded to 3 decimals)
  Clients (x_1..x_M) ──► Encrypt(x_i) ──► Scoring Server:
                                           1. z_i = <w, x_i> + b     (Rotations + CKKS)
                                           2. p_i = sigma_deg3(z_i)  (Rescaling + Level Align)
                                           3. p_bar = (1/M) sum p_i  (Homomorphic Aggregation)
```

### Security & Privacy Properties Achieved
1. **Input Confidentiality (IND-CPA)**: Clients' sensitive features $\mathbf{x}_i$ remain encrypted throughout.
2. **Individual Output Privacy**: The server aggregates $\frac{1}{M} \sum \hat{p}_i$ *under encryption*, so even the authorities only learn the population average—never individual risk scores!
3. **No Single Point of Trust (Threshold HE)**: Neither authority can decrypt alone ($s = s_1 + s_2$).
4. **IND-CPA$^D$ Resistance**: Partial decryptions add smudging noise $e_{\text{smudge}}$ and final outputs are rounded, blocking Li–Micciancio key recovery!

---

## Coding Exercise (`exercise.py`)
Complete the 4 pipeline stages in `days/day30_capstone_pet_pipeline/exercise.py`:
1. `multiparty_ckks_setup(num_parties, ckks, rng)` — generate additive shares `[s_1, ..., s_P]`, joint `pk`, plus `rlk_dict` and power-of-2 `rot_keys` for $s = \sum s_k$.
2. `server_score_and_aggregate(client_cts, weights, bias, ckks, rlk_dict, rot_keys_pow2)` — compute $\frac{1}{M} \sum_{i=1}^M \sigma_{\text{deg3}}(\langle \mathbf{w}, \mathbf{x}_i \rangle + b)$ in CKKS.
3. `threshold_ckks_partial_decrypt(ct, s_i, smudge_sigma, rng)` — return $c_1 s_i + e_{\text{smudge}, i} \pmod{ct.q}$.
4. `threshold_ckks_combine(ct, partials, ckks, round_decimals)` — combine $c_0 + \sum d_i$, decode, and return the rounded real aggregate risk score!
