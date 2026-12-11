# Verified G01–G46 acceptance assessment

Individual requirement coverage, not a claim of one uninterrupted fresh process. Earlier failures and continuations remain intact. G32/G33 now execute in the current base continuation without SciPy, using the same integer/reference-time CSV model. Historical SciPy failure is not relabeled as success.

Supplementary tests close each of the15 inherited gaps. G22 uses a test-only inherited prior-spend fixture to reach the actual reserve budget guard independently of epoch/member barriers; production has no seeding API. No comparative performance claim.

| Case | Requirement | Status | Execution evidence |
|---|---|---|---|
| G01 | Valid25-member release: member balances/events/committed record | PASS | base continuation |
| G02 | Unregistered requester rejected at reservation | PASS | base continuation |
| G03 | Role-purpose mismatch and role change after reservation | PASS | base continuation |
| G04 | Missing/unregistered patient or policy rejected | PASS | base continuation |
| G05 | Query purpose/attribute/dataset mismatch rejected | PASS | base continuation; focused_retry |
| G06 | Access insufficiency and query minAccess enforced | PASS | base continuation |
| G07 | Revoked or withdrawn consent before reservation rejected | PASS | base continuation |
| G08 | Revocation between reservation and finalize prevents plaintext disclosure | PASS | base continuation; focused_retry |
| G09 | Expiry including exact equality boundary | PASS | base continuation |
| G10 | In-place mutation off/on increments version; old request rejected | PASS | base continuation |
| G11 | Live requester registration revoked between steps | PASS | base continuation |
| G12 | Aggregate authorization never exposes raw source CIDs including Minor | PASS | base continuation |
| G13 | Duplicate/unsorted IDs and misaligned request arrays rejected | PASS | base continuation |
| G14 | Group below25 and zero-members rejected | PASS | base continuation |
| G15 | Forged membership/canonical identifier tamper rejected | PASS | base continuation |
| G16 | Claimed epsilon above min rejected | PASS | base continuation |
| G17 | Claimed epsilon below min rejected | PASS | base continuation |
| G18 | Time-tier epsilon change prevents finalization | PASS | base continuation |
| G19 | Actual47-member sensitivity rounded consistently in engine/chain | PASS | base continuation |
| G20 | Unauthorized epoch/query mutation and stale epoch requests rejected | PASS | base continuation |
| G21 | One insolvent member reverts entire reservation with no partial charge | PASS | base continuation |
| G22 | Gaussian delta1e-5 and total3e-5: three accepted; fourth rejected | PASS | base continuation; focused_retry |
| G23 | Laplace/Exponential delta0; wrong mechanism/delta and invalid enum rejected | PASS | base continuation |
| G24 | E1-E3 epsilon/delta accumulate; policy/stage never resets; no topup bypass | PASS | base continuation |
| G25 | Replay/new requester/query/mechanism/request ID cannot reuse member epoch | PASS | base continuation; focused_retry |
| G26 | Concurrent overlapping reservations: at most one succeeds; failed finalize preserves prior charge | PASS | base continuation |
| G27 | Legacy per-request release path disabled | PASS | base continuation |
| G28 | Cached committed read uses same output; no charge/no fresh noise | PASS | base continuation |
| G29 | Crash/ambiguous receipt recovery never blind retries/resamples | PASS | base continuation; focused_retry |
| G30 | Canonical metadata/ciphertext/CID integrity and read-back checks | PASS | base continuation; focused_retry |
| G31 | No public plaintext or key before final acceptance; abandoned reservation burns opportunity | PASS | base continuation; focused_retry |
| G32 | Grouping independent of protected values; benchmark coverage/strata/exclusion correct | PASS | base continuation |
| G33 | Original source/data/artifacts hashes preserved; runtime size/gas recorded | PASS | base continuation |
| G34 | Controller-only E1->E2->E3; no requester epoch choice; pending prior-epoch reserve/finalize/disclosure invalid after advance | PASS | base continuation |
| G35 | Controller-issued cohort ticket required, exact context binding, one-use; unauthorized requester cannot consume member budgets | PASS | base continuation |
| G36 | Global/per-requester pending caps and pause; no refund/unlock after abort; cleanup frees capacity only | PASS | base continuation; focused_retry |
| G37 | Finite deadline bounded by earliest member consent; abandonment actor/reason/events recorded; nonrefund DoS risk documented | PASS | base continuation; focused_retry |
| G38 | Crash injection before/after reserve receipt and COMPUTATION_STARTED/sample journal; uncertain sample existence always aborts | PASS | base continuation; focused_retry |
| G39 | Partial/corrupt journals, concurrent engine owners and lost keys cannot trigger redraw or replacement ciphertext generation | PASS | base continuation; focused_retry |
| G40 | Every member revalidated at reserve/finalize/disclosure: purpose, current requester role/registration, query access, consent/version; mixed compatible/incompatible scopes | PASS | base continuation; focused_retry |
| G41 | AES-GCM AAD binds every specified reservation field; tampering each field/ciphertext/tag fails; key and nonce reuse prevented | PASS | base continuation; focused_retry |
| G42 | No plaintext/key in calldata/events/IPFS/logs exposed to recipients; successful commitment and authenticated recipient required for key release | PASS | base continuation; focused_retry |
| G43 | Atomic epsilon across mixed mechanisms/epochs; three Gaussian reserves at1e-5 reach3e-5 including aborted spend; fourth rejected; no topup/reset | PASS | base continuation; focused_retry |
| G44 | Aborted/expired statuses terminal before/after explicit cleanup; cannot reactivate/finalize/disclose; receipt/storage reconciliation handles replacement transactions | PASS | base continuation |
| G45 | Accepted-reserve/commit/abort/expiry counters match events; local delivery attempts/success/logical releases distinct; no recipient-view assertion | PASS | base continuation |
| G46 | Treatment only for clinician with current role and all-member compatible purpose/access/consent; researcher/commercial/role-changed/mixed cohort rejected | PASS | base continuation |

Counts:46 PASS,0 PARTIAL,0 FAIL,0 NOT RUN. Seven local journal unit tests also passed.

## Preserved execution history

- `evidence/g12_retry2_20261211`: 44 assertion sets passed before SciPy import interruption; G32/G33 subsequently completed separately; strict prior coverage31 PASS15 PARTIAL.
- `evidence/remaining15_20261211`: New marker contract compiled; first beginComputation reverted at1M gas before sample; reservation retained.
- `evidence/remaining15_resume_20261211`: Receipt/storage verified no computation/sample; only reverted begin marker retried at8M; all46 sets completed; earlier setup results inherited with provenance.
- `evidence/remaining15_20261211/focused`: G05/G36/G30/G31/G42 passed, then G41 interrupted by Besu read-only eth_call -32603; retained.
- `evidence/remaining15_20261211/focused_retry`: Fresh isolated contract; bounded logged read-only -32603 retries; never implicit transaction retransmission.

## Remaining trust and deployment limits

This is controlled experimental validation on isolated Besu25.10.0 QBFT, not a formal proof or independent security audit. The engine, input selection, noise, private keys, local disk durability and operator remain trusted. Nonrefundable reservations create availability/budget-exhaustion risk. Revocation cannot retract delivered keys or make an external transport atomic with later chain changes. Delivery logs attest transport, not viewing. No manuscript/reviewer point is closed by these tests alone.

Additional G38 regression:4 marker enforcement assertions executed and PASS in marker_regression/results.json. These supplement, not replace, the46-case assessment.
