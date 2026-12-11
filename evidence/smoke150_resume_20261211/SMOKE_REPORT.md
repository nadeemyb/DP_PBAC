# Integrated150-patient smoke — actual execution

PASS on `besu/v25.10.0/linux-x86_64/openjdk-java-21`, isolated RPC18545, chain1337, contract `0xAe1342377A5b2917BcaE78d0Bf0033768D0aF6DA`.

| Epoch | Groups | Group sizes | Participating | Excluded |
|---|---|---|---|---|
| E1 | 4 | 37, 41, 34, 38 | 150 | 0 |
| E2 | 5 | 25, 25, 35, 25, 40 | 150 | 0 |
| E3 | 4 | 41, 38, 25, 46 | 150 | 0 |

Transactions: 1129; unexpected reverts:0. Counters: `{'acceptedCount': 13, 'committedCount': 13, 'abortedCount': 0, 'expiredCount': 0, 'deliveryAttestedCount': 13}`.

Each group used one Gaussian sample, real encrypted IPFS publication/retrieval, on-chain commitment, signed single-use challenge over certificate-verified local HTTPS, authenticated decryption and one delivery attestation. Every participating member was checked against exact minimum epsilon, lifetime epsilon/delta, and epoch uniqueness. Treatment used a separately authorized clinician; other eligible purposes used the researcher. All150 policy epsilons per epoch matched the offline integer model before grouping. Patient IDs are synthetic records from the original dataset, not150 recruited human participants.

The first attempt failed an input-adapter sensitivity-enum cross-check before reservation or sampling. It remains saved separately. The corrected adapter uses High=2, Medium=1, Low=0, matching the existing Solidity score mapping. Contract source did not change. The retry used a fresh contract without resetting either network.

That retry then stopped after its first completed delivery because a test assertion reversed the memberUsed(epoch,patient) arguments. The final continuation reconciled all three original receipts, the exact ciphertext/journal and the one completed transport/attestation. It did not resample, reserve, charge or deliver that group again. All remaining groups ran normally on the same contract. The unused original ephemeral clinician key was unavailable after process exit; a new authorized clinician handled only future Treatment requests. Historical failed result files remain unchanged. In the continuation chain/deployment.json, transaction denotes the receipt present at attachment; the actual original constructor receipt is in ../smoke150_retry_20261211/chain/deployment.json.

## Evidence

- `results.json`: groups, purpose/recipient, epsilon/delta/sensitivity, encrypted CID/hash, three receipt hashes per group, per-patient accounting and errors.
- `chain/receipts.json`: all setup, authorization, reservation, computation-marker, commit and attestation receipts.
- `chain/deployment.json`: Besu version, chain genesis and runtime identity.
- `delivery_audit.jsonl`: completed transport writes; no proof of viewing.

## Limits

This verifies controlled integration, not comparative TPS/latency/gas efficiency, scalability, clinical generalizability or an untrusted-engine guarantee. No full consensus benchmark repeated. Gaussian only in this smoke; the acceptance tests separately exercised mixed-mechanism accounting. Noise, input selection, durable private journals and keys remain trusted. Consent dates were rebased as documented in results.json. No manuscript or reviewer-response incorporation is implied.
