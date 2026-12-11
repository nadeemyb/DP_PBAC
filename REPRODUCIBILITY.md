# Execution and reproduction

Work only in this isolated source repository. Python is the project's `.venv/Scripts/python.exe` (web3, cryptography, requests); current grouping tests do not import SciPy. Network is hard-pinned to localhost18545, Besu25.10.0, chain1337, four QBFT validators. IPFS API15001. Do not reset any network or run against8545. Test artifacts are append-only folders; choose unused run names. Never run two transaction-producing scripts concurrently with the shared controller account.

## Compilation

Use the already installed `ethereum/solc:0.8.19` image with this repository mounted read-only at `/src`, arguments `--via-ir --optimize --optimize-runs 200 --combined-json abi,bin,bin-runtime /src/contracts/CABDPGroup.sol`. Save stdout as UTF-8 compiled.json and stderr separately in a new evidence directory. The cap-guard fixture is compiled separately from tests/CABDPBudgetHarness.sol with identical settings; it must never replace the production artifact.

## Acceptance checks

1. Set `CABDP_ACCEPTANCE_RUN` to an unused name; create evidence/<name> and place the newly compiled production compiled.json there. Execute `python -B tests/acceptance46.py`. Each run deploys a fresh experimental contract, never resets chain data. Real-time boundary tests wait for actual blocks. An exit0 means implemented assertions executed; requirement completeness additionally needs the supplementary checks.
2. Set `CABDP_FOCUSED_RUN` to an unused name and execute `python -B tests/close_partial15.py`. This uses the verified production and fixture artifacts under evidence/remaining15_20261211 and deploys separate test contracts. It runs the15 missing requirement sets, recording receipts and exact assertions. Preserve failed attempts. It logs only bounded retries for read-only Besu -32603 responses; signed transactions are not automatically retransmitted.
3. Execute `python -B -m unittest discover -s tests -p test_disclosure_journal.py -v` and preserve output. Seven journal tests must pass.

`build_verified_report.py` is an evidence aggregator for the exact saved runs, not a generic rerun command; it refuses incomplete cases and source-hash mismatch. Its verified report distinguishes full-case assertions from coverage and preserves the SciPy interruption and subsequent G32/G33 evidence. The saved checkpoint driver is incident-specific and must not be reused against another contract.

## Integrated smoke

`tests/smoke150.py` checks all46 gate statuses and the verified contract-source hash before deployment. Set an unused `CABDP_SMOKE_RUN` and execute it only after reviewing the gate. It uses the first150 aligned original records and E1–E3 policy files, consent-compatible purpose-first grouping, exact group minimum epsilon, bounded Gaussian mean noise, real IPFS and authenticated HTTPS disclosure, and per-member lifetime checks. No benchmark is run. Never publish private/<run> or TLS/signing/decryption keys.

`CABDP_SMOKE_RESUME` is an explicit incident-recovery path for the saved first-group interruption: it requires exactly one accepted and attested E1 group and zero pending reservations, verifies receipts/storage/journal, and reuses the completed release without reservation, redraw, delivery or accounting repetition. It is not a general automatic crash-recovery service. Earlier failed runs stay immutable. `summarize_smoke.py` summarizes the fixed saved continuation only after PASS; it does not execute experiments.
