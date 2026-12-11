"""Update coordination/tracker only from verified saved execution evidence."""
import json,shutil
from chain_tools import ROOT,PROJECT
base=ROOT/'evidence/remaining15_20261211';smoke=ROOT/'evidence/smoke150_resume_20261211'
r=json.loads((smoke/'summary.json').read_text());assert r['status']=='PASS'
marker=json.loads((base/'marker_regression/results.json').read_text());assert marker['status']=='PASS'
assert json.loads((smoke/'preservation_verified.json').read_text())['PASS']
baseline=PROJECT/'revision/baseline_20261211'
target=['R3-05','R3-06','R3-09','R4-02','R4-07','R4-08','R4-10','R4-12','R4-14','R4-19','R4-20','R4-21','R4-22']
evidence='revision/implementation_20261211/evidence/remaining15_20261211/VERIFIED_G01_G46.md; revision/implementation_20261211/evidence/smoke150_resume_20261211/SMOKE_REPORT.md'
remaining='Integrate verified enforcement/integration evidence into manuscript and response; retain fixed/public-cohort, trusted-engine and generalizability limits'
j=json.loads((baseline/'reviewer_tracker.json').read_text())
for row in j['rows']:
 if row['id'] in target:
  row['evidence']+='; '+evidence;row['remaining']=remaining
assert len(j['rows'])==55 and sum(x['status']=='Fully addressed' for x in j['rows'])==0
j['latest_execution_update']='2026-12-11:46 accepted cases,7 journal tests,4 additional marker assertions;150-record integrated smoke13 releases1129 successful transactions; manuscript incorporation not verified'
(baseline/'reviewer_tracker.json').write_text(json.dumps(j,indent=2));shutil.copy2(baseline/'reviewer_tracker.json',ROOT/'reviewer_tracker.json')
text=(baseline/'REVIEWER_TRACKER.md').read_text();lines=[]
for line in text.splitlines():
 parts=line.split('|')
 if len(parts)>=8 and parts[1].strip() in target:
  parts[4]=parts[4].rstrip()+'; '+evidence+' ';parts[6]=' '+remaining+' ';line='|'.join(parts)
 lines.append(line)
note='''

## Completed integrated smoke —11 December2026

Actual revised-method smoke PASS on isolated Besu25.10.0 QBFT18545, chain1337, contract0xAe1342377A5b2917BcaE78d0Bf0033768D0aF6DA. E1/E2/E3 groups4/5/4; all150 synthetic source records participated in each epoch; no exclusions.13 reserved/committed/delivery-attested releases;0 aborts/expiries;1129 successful transactions,0 transaction reverts on this smoke contract. Per-patient final epsilon0.373431–1.359173 and delta0.00003. Real encrypted IPFS, authenticated HTTPS disclosure and exact per-member accounting verified. Original constructor receipt and the final continuation's provenance are explicitly linked in SMOKE_REPORT.md.

Two test-adapter assertion failures are retained: sensitivity enum mismatch before reservation/sample, then reversed uniqueness-getter argument order after the first delivery. The continuation reconciled and reused that first completed release without another sample/charge/delivery. No claim of an uninterrupted smoke process. Additional G38 actual-transaction regressions passed: finalize requires a computation marker; unauthorized/repeated/aborted computation starts reject; failed finalize rolls back commitment and abort does not refund charges. Evidence: remaining15_20261211/marker_regression/results.json.

No full historical consensus campaign repeated; no new performance-improvement, clinical-validation or multi-institutional claim. All55 reviewer statuses remain0 fully,39 partial,16 not addressed pending manuscript/response and remaining methodological work. Original10 file hashes and ten validator/RPC container identities/start times/restart counts/images/mounts verified unchanged; neither network reset.
'''
(baseline/'REVIEWER_TRACKER.md').write_text('\n'.join(lines)+note);shutil.copy2(baseline/'REVIEWER_TRACKER.md',ROOT/'REVIEWER_TRACKER.md')
for name in ['PLANNED_TESTS.md','CONTRACT_METHOD_TEST_MAP.md']:
 with (baseline/name).open('a') as f:f.write(note)
for name in ['CENTRAL_ISSUE.md','DECISIONS.md','EVIDENCE_LOG.md']:
 with (PROJECT/name).open('a') as f:f.write('\n## Current implementation handoff —11 December2026 (Codex)\n'+note+'\nAcceptance/security commit3c380d2; final source/evidence commit follows. Historical entries above remain history. Owner-approved cap0.00003 and clinician-only compatible Treatment retained; earlier open-choice entries are superseded. No communication with Claude is claimed.\n')
status=(ROOT/'IMPLEMENTATION_STATUS.md').read_text()
status=status.replace('The150-patient smoke is gated by the verified report and source hash; not yet run at this checkpoint.','The150-patient smoke subsequently passed:13 releases, groups4/5/4,1129 successful transactions, no transaction reverts. All150 members participated each epoch; delta0.00003, epsilon0.373431–1.359173. See evidence/smoke150_resume_20261211/SMOKE_REPORT.md for preserved failures/continuation. Four additional actual-transaction computation-marker regressions passed; see evidence/remaining15_20261211/marker_regression/results.json.')
(ROOT/'IMPLEMENTATION_STATUS.md').write_text(status)
with (base/'VERIFIED_G01_G46.md').open('a') as f:f.write('\nAdditional G38 regression:4 marker enforcement assertions executed and PASS in marker_regression/results.json. These supplement, not replace, the46-case assessment.\n')
report=json.loads((base/'VERIFIED_G01_G46.json').read_text());report['cases']['G38']['additional_marker_assertions']=marker['assertions'];report['cases']['G38']['additional_marker_evidence']='marker_regression/results.json';(base/'VERIFIED_G01_G46.json').write_text(json.dumps(report,indent=2))
(ROOT/'FINAL_HANDOFF.md').write_text('''# CABDP implementation handoff —11 December2026

Resume baseline ba18bdf; acceptance/security commit3c380d2. Source contracts/CABDPGroup.sol compiles with Solidity0.8.19 viaIR optimizer200, runtime13735 bytes. Production source uses irreversible beginComputation plus nonrefundable per-member reservations. Original code/data/results untouched.

- Fifteen inherited gaps individually documented: PARTIAL_CASE_CLOSURE.md.
- G01–G46:46 PASS,0 PARTIAL,0 FAIL,0 NOT RUN, plus7 journal unit tests and4 additional G38 marker assertions. Exact assertions, receipts and preserved SciPy/G32/G33 interruption/continuation history: evidence/remaining15_20261211/VERIFIED_G01_G46.md and JSON.
- Integrated smoke PASS: evidence/smoke150_resume_20261211/SMOKE_REPORT.md and results.json. E1/E2/E3 groups4/5/4, all150 records each epoch;13 releases1129 successful transactions0 transaction reverts. Final per-patient epsilon0.373431–1.359173, delta0.00003. Full receipt/hash/CID/accounting evidence saved. This used Gaussian only; acceptance tests cover mixed mechanisms.
- Earlier run failures preserved, with exact recovery/reconciliation and no first-group redraw/recharge/redelivery. This is not an uninterrupted full-suite or smoke-process claim.
- REVIEWER_TRACKER.md and reviewer_tracker.json retain all55 concerns and manuscript incorporation status; no concern promoted to fully addressed by code/tests alone.
- Reproduction: REPRODUCIBILITY.md. Private sample journals/decryption and TLS keys are excluded from Git and public evidence.

Remaining: integrate methodology/algorithms/proofs and measured results into the manuscript and point-by-point responses; address novelty/baseline fairness and dedicated E2 mechanism-RMSE inference; delimit fixed-dataset/clinical generalizability. Noise correctness, input selection, engine trust, key confidentiality, durable storage and the unavoidable disclosure/revocation race remain explicit assumptions/limits. No comparative performance/scalability claim or repeated historical benchmark. No unresolved test failure in the final verified assessment; historical failures remain visible.
''')
print('Updated shared tracking and final handoff from executed evidence')
