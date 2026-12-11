# G12 diagnosis and G01–G46 acceptance report

Base commit d85b680; test fix dc0ac35. Solidity source unchanged. Compiled/source/deployed getter all contain the same six permissible metadata fields: requester, patient, version, epoch, query, access. Deployed runtime matches artifact after immutable controller substitution. No raw source CID, medical value or key exposed through this getter. Patient IDs/policy/query metadata are visible; no anonymity or metadata-confidentiality guarantee is claimed.

G12 now checks explicit ABI names/types and source fields, actual deployed values, prohibited raw-record APIs/events, and rejects injected fullCid fields in both ABI and source. No privacy guard was removed.

## Actual attempts

- Prior acceptance_increment2: G12 failed stale tuple-length7 assertion; unchanged and hashed.
- g12_retry_20261211: G12 passed; G01 finalized with insufficient hardcoded1M gas and reverted. Same call succeeds at8M and estimates1,223,729. Failure evidence preserved.
- g12_retry2_20261211: fresh deployment and journal,44 cases PASS; G32 failed because blockchain Python environment lacks SciPy; G33 not reached.
- completion/results.json: dependency-free CSV/integer-model G32 and read-only preservation/runtime G33 passed. Completed chain cases were not rerun just to repair two terminal checks. All46 implemented assertion sets now have successful evidence, across these explicitly linked executions.

Final strict acceptance coverage: **31 PASS; 0 FAIL; 15 PARTIAL; 0 NOT RUN.** A successful assertion set does not automatically close the whole acceptance requirement. **150-patient smoke NOT RUN; gate remains closed.**

Fresh full-run chain evidence: 1011 actual transaction receipts, 60 expected reverted negative transactions. No unexpected chain revert in this final fresh run. Contract 0xcB794A3530f277BEAd237eF940db2C9cefBa3aE2, isolated18545/Besu25.10.0/chain1337. No TPS/latency/scalability improvement claims.

| Case | Assertion evidence | Acceptance | Evidence | Remaining scope |
|---|---|---|---|---|
| G01 | PASS | PASS | acceptance_results.json#cases/G01 | None identified within this case’s declared test scope. |
| G02 | PASS | PASS | acceptance_results.json#cases/G02 | None identified within this case’s declared test scope. |
| G03 | PASS | PASS | acceptance_results.json#cases/G03 | None identified within this case’s declared test scope. |
| G04 | PASS | PASS | acceptance_results.json#cases/G04 | None identified within this case’s declared test scope. |
| G05 | PASS | PARTIAL | acceptance_results.json#cases/G05 | Purpose/unknown-query/immutability rejection tested; attribute/dataset mismatch integration matrix incomplete. |
| G06 | PASS | PASS | acceptance_results.json#cases/G06 | None identified within this case’s declared test scope. |
| G07 | PASS | PASS | acceptance_results.json#cases/G07 | None identified within this case’s declared test scope. |
| G08 | PASS | PARTIAL | acceptance_results.json#cases/G08 | Revocation before finalization tested; postcommit consent revocation before key delivery not directly exercised. |
| G09 | PASS | PASS | acceptance_results.json#cases/G09 | None identified within this case’s declared test scope. |
| G10 | PASS | PASS | acceptance_results.json#cases/G10 | None identified within this case’s declared test scope. |
| G11 | PASS | PASS | acceptance_results.json#cases/G11 | None identified within this case’s declared test scope. |
| G12 | PASS | PASS | acceptance_results.json#cases/G12 | None identified within this case’s declared test scope. |
| G13 | PASS | PASS | acceptance_results.json#cases/G13 | None identified within this case’s declared test scope. |
| G14 | PASS | PASS | acceptance_results.json#cases/G14 | None identified within this case’s declared test scope. |
| G15 | PASS | PASS | acceptance_results.json#cases/G15 | None identified within this case’s declared test scope. |
| G16 | PASS | PASS | acceptance_results.json#cases/G16 | None identified within this case’s declared test scope. |
| G17 | PASS | PASS | acceptance_results.json#cases/G17 | None identified within this case’s declared test scope. |
| G18 | PASS | PASS | acceptance_results.json#cases/G18 | None identified within this case’s declared test scope. |
| G19 | PASS | PASS | acceptance_results.json#cases/G19 | None identified within this case’s declared test scope. |
| G20 | PASS | PASS | acceptance_results.json#cases/G20 | None identified within this case’s declared test scope. |
| G21 | PASS | PASS | acceptance_results.json#cases/G21 | None identified within this case’s declared test scope. |
| G22 | PASS | PARTIAL | acceptance_results.json#cases/G22 | Three Gaussian reservations/cap helper tested; direct fourth reservation failure at delta guard not exercised independently of epoch/member barriers. |
| G23 | PASS | PASS | acceptance_results.json#cases/G23 | None identified within this case’s declared test scope. |
| G24 | PASS | PASS | acceptance_results.json#cases/G24 | None identified within this case’s declared test scope. |
| G25 | PASS | PARTIAL | acceptance_results.json#cases/G25 | Duplicate commit/reserve and new request ID tested; new requester/query/mechanism bypass variants not all executed. |
| G26 | PASS | PASS | acceptance_results.json#cases/G26 | None identified within this case’s declared test scope. |
| G27 | PASS | PASS | acceptance_results.json#cases/G27 | None identified within this case’s declared test scope. |
| G28 | PASS | PASS | acceptance_results.json#cases/G28 | None identified within this case’s declared test scope. |
| G29 | PASS | PARTIAL | acceptance_results.json#cases/G29 | Unknown receipt and failed-finalize reconciliation tested; signed replacement/drop/timeout recovery matrix incomplete. |
| G30 | PASS | PARTIAL | acceptance_results.json#cases/G30 | Canonical context/publication hash/read-back checked; negative CID/hash substitution matrix incomplete. |
| G31 | PASS | PARTIAL | acceptance_results.json#cases/G31 | Ciphertext and no key in calldata checked; before-commit and failed-first-finalize disclosure probes incomplete. |
| G32 | PASS | PASS | completion/results.json#G32 | None identified within this case’s declared test scope. |
| G33 | PASS | PASS | completion/results.json#G33 | None identified within this case’s declared test scope. |
| G34 | PASS | PASS | acceptance_results.json#cases/G34 | None identified within this case’s declared test scope. |
| G35 | PASS | PASS | acceptance_results.json#cases/G35 | None identified within this case’s declared test scope. |
| G36 | PASS | PARTIAL | acceptance_results.json#cases/G36 | Combined pending caps and pause tested; global versus requester caps not independently isolated. |
| G37 | PASS | PARTIAL | acceptance_results.json#cases/G37 | Deadline bounds checked; abandonment actor/reason audit and capacity lifecycle coverage incomplete. |
| G38 | PASS | PARTIAL | acceptance_results.json#cases/G38 | Computation-start crash/no-redraw tested; full before/after receipt and persistence crash matrix incomplete. |
| G39 | PASS | PARTIAL | acceptance_results.json#cases/G39 | Corrupt journal/owner lock/exact ciphertext recovery tested; lost keys/partial multi-file persistence matrix incomplete. |
| G40 | PASS | PARTIAL | acceptance_results.json#cases/G40 | Policy version/access mutation and live role checks tested; complete mixed-scope member matrix incomplete. |
| G41 | PASS | PARTIAL | acceptance_results.json#cases/G41 | AAD/ciphertext/key-nonce defenses tested; every nested query field not mutated separately. |
| G42 | PASS | PARTIAL | acceptance_results.json#cases/G42 | TLS signature/wrong recipient/replay/live role tests executed; explicit precommit-key-denial matrix incomplete. |
| G43 | PASS | PARTIAL | acceptance_results.json#cases/G43 | Cross-epoch Gaussian/epsilon exhaustion tested; mixed-mechanism spending paths not all executed. |
| G44 | PASS | PASS | acceptance_results.json#cases/G44 | None identified within this case’s declared test scope. |
| G45 | PASS | PASS | acceptance_results.json#cases/G45 | None identified within this case’s declared test scope. |
| G46 | PASS | PASS | acceptance_results.json#cases/G46 | None identified within this case’s declared test scope. |

Original10-file preservation and previously failed evidence hashes passed; ten workshop/CABDP containers retain IDs/start times/restart counts/images/mounts. No resets/restarts. Only fresh authorized contracts/transactions appended to isolated chain.

Next: close the15 partial case requirements, run their explicit missing scenarios, then reconsider smoke gate. Reviewer concerns remain unclosed pending full evidence/manuscript integration.
