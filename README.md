# Isolated corrected group-reservation implementation

Owner authorized implementation11 December2026. This separate Git repository preserves the original project sources and historical results. Active branch codex/group-reservation. Never deploy to workshop8545. Test deployment uses isolated QBFT127.0.0.1:18545, chain1337, Besu25.10.0 verified by runner before submission. No network reset/restart.

Source: contracts/CABDPGroup.sol. New standalone aggregate-only contract reuses original epsilon scoring/arithmetic, not source-record APIs. Solidity0.8.19, optimized200runs, viaIR. Compiler output and runtime size are in evidence/compiled.json. No performance comparisons are claimed.

Incremental test runner tests/incremental_chain.py submits real success/revert transactions, writes receipts and deployment metadata. It is NOT the full46-case acceptance suite and does not run a150-patient smoke. tests/test_disclosure_journal.py exercises7 local recovery/encryption assertions. Raw keys/journals must never be published; delivery helper takes an authorization callback and is not yet a complete production disclosure service. CID in chain tests is a fixture, not an IPFS integration result.

Remaining work: complete46-case traceability, adversarial unauthorized-caller and timing-boundary coverage, concurrent overlap tests, actual47-member sensitivity/engine checks, pending-cap and stale-epoch tests, full canonical AAD cross-check, IPFS encrypted-payload end-to-end delivery and authenticated recipient transport. Then one150-patient smoke if all gates pass. No full historical consensus campaign.
