# Current verified checkpoint —11 December2026

Supersedes the historical checkpoint below. Production source now includes an irreversible beginComputation marker, closing a total-journal-loss redraw hazard. Compilation PASS with solc0.8.19 viaIR optimizer200. Executed requirement assessment:46 PASS,0 PARTIAL,0 FAIL,0 NOT RUN, plus7 journal unit tests. Exact assertions/history are in evidence/remaining15_20261211/VERIFIED_G01_G46.md and .json. All15 inherited gaps and additions are itemized in PARTIAL_CASE_CLOSURE.md. Earlier failures remain preserved; this is combined evidence, not one uninterrupted fresh full-suite run.

Both networks'10 original validator/RPC container identities/start times/restart counts/images/mounts unchanged;10 original source/artifact/data hashes verified. No reset or benchmark rerun. Reviewer/manuscript points remain open pending integration. The150-patient smoke subsequently passed:13 releases, groups4/5/4,1129 successful transactions, no transaction reverts. All150 members participated each epoch; delta0.00003, epsilon0.373431–1.359173. See evidence/smoke150_resume_20261211/SMOKE_REPORT.md for preserved failures/continuation. Four additional actual-transaction computation-marker regressions passed; see evidence/remaining15_20261211/marker_regression/results.json.

# Historical first increment (retained)

Source contracts/CABDPGroup.sol SHA256 3da1ef50cad7008980a10635103795a15ae8ae533ea3f0bf9c4e6ffa4bc3a766.
Compile PASS: solc0.8.19 optimizer200 viaIR; runtime12010 bytes (limit24576).
Fresh isolated RPC18545 test deployment 0x1932c48b2bF8102Ba33B4A6B545C32236e342f34. Address alone is not network identity: deployment.json binds Besu25.10.0/chain1337/genesis/runtime hash. Same funded account can produce identical addresses on separate chains; original runtime files untouched.

Actual incremental runner exit0:31 checks passed,252 transactions with 19 expected reverts. Receipts preserved.7 local journal/encryption tests passed, exit0. Tests use fixture CID, not live IPFS. No private keys were saved to evidence.

Full46-case suite INCOMPLETE:4 PASS,31 PARTIAL,11 NOT RUN. Partial includes code/local/call/partial transaction evidence; no unconditional completion. No150-patient smoke or benchmark executed.

Remaining: unauthorized-caller matrix; exact expiry/tier boundaries; fourth Gaussian rejection independent of epoch barrier; actual47-member sensitivity; concurrent overlaps; pending caps/cleanup; canonical AAD ABI cross-check; full IPFS encryption/recipient transport; uncertain-transaction/crash end-to-end. acknowledgeDelivery currently frees capacity but needs one-time delivery-attestation event semantics review; it is not proof of recipient viewing. Query stores range and definition/dataset hashes; engine must verify exact bounds and definition. These gaps block smoke.

10/10 original source/artifact/data hashes unchanged; historical results untouched; no networks reset. Workshop never used. No full consensus campaign or performance improvement claim.

Reporting correction: the first post-run summary helper omitted POA middleware when reading genesis, causing ExtraDataLengthError; its dependent git staging failed because this report did not yet exist. Fixed read-only metadata collection with raw JSON-RPC, no experiment rerun and no changed test result.
