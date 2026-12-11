# Fifteen partial cases inherited from ba18bdf

These are the missing requirements identified before the new tests. A PASS in the earlier runner did not by itself close these gaps. Execution status is recorded separately in the verified G01–G46 report; this table is not a declaration of success.

| Case | Missing requirement | Added executable coverage |
|---|---|---|
| G05 | Independently reject wrong query attribute/definition and dataset in the engine integration | Exact on-chain descriptor binding; all five descriptor fields independently mismatched |
| G08 | Deny disclosure after post-commit consent revocation, including off/on policy-version changes | Signed HTTPS requests after both changes; neither may obtain a key |
| G22 | Exercise actual reserve delta-budget rejection independently of epoch/member uniqueness barriers | Test-only inherited prior-spend fixture; fresh epoch/member; fourth Gaussian reserve reverts atomically; fixture API absent from production |
| G25 | Prevent replay under different requester, query and mechanism | Fresh authorization/tickets with each variation still reject previously consumed members |
| G29 | Reconcile signed transaction replacement and client receipt uncertainty | Same-nonce replacement, saved hashes/receipt, unknown original held, zero sampling while receipt unavailable |
| G30 | Reject CID/hash/context substitutions at commit and retrieval | Actual reverted finalizations plus wrong IPFS content retrieval; original ciphertext remains recoverable |
| G31 | Withhold keys before commitment and after failed first finalization | Authenticated HTTPS denial; prior charge retained and only one sample drawn |
| G36 | Isolate global and per-requester pending caps | Each limit tested while the other independently permits the request |
| G37 | Audit abandonment actor/reason and capacity lifecycle | Controller and requester abort events; capacity freed without refund/unlock |
| G38 | Fail safely at receipt, computation and sample-persistence crash points | Receipt loss, durable-upload failure, actual subprocess exit after generation, on-chain one-time computation marker, total journal-loss denial |
| G39 | Missing keys and partial journals must never generate replacements | Missing-key, corrupt/STARTED journals, partial temp file; callback draw count stays zero |
| G40 | Mixed scopes must remain consent compatible across the cohort | Valid mixed-access aggregate cohort and incompatible Full-only query rejection |
| G41 | Bind every nested query field cryptographically | Separate AES-GCM AAD mutations of definition, dataset, range, purpose and access, alongside base context/ciphertext/tag checks |
| G42 | Authenticated recipients still cannot obtain keys before commitment | Both correct and wrong signed requesters denied; zero completed key transports |
| G43 | Sum lifetime epsilon correctly across mechanisms and epochs | Laplace, Gaussian and Exponential across E1–E3; all member sums checked; only Gaussian adds delta |

## Security change

An irreversible controller-only `beginComputation` marker is now required before finalization. The engine persists a begin intent before submitting that transaction. It never samples on an uncertain reservation receipt, never retries an ambiguous begin intent automatically, and never redraws when the marker exists but the sample journal is absent. Local `.sample_once` markers additionally protect journal deletion within an existing folder. Reservations remain charged on abandonment. This conservatively increases budget-exhaustion/availability risk; controller-issued tickets, researcher/clinician role controls, pending caps and explicit abandonment events mitigate but do not eliminate that risk.

This does not prove that a malicious trusted engine selects correct records, draws correct noise or keeps keys secret. Revocation cannot retract a key already delivered, and permission checks cannot make network delivery atomic with subsequent on-chain revocation. Delivery attestations do not prove viewing.
