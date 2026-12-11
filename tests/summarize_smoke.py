"""Summarize completed smoke evidence without rerunning any experiment."""
import hashlib,json,shutil
from chain_tools import ROOT
out=ROOT/'evidence/smoke150_resume_20261211';r=json.loads((out/'results.json').read_text())
assert r['status']=='PASS' and len(r['stages'])==3 and not r['errors']
deployment=json.loads((out/'chain/deployment.json').read_text());receipts=json.loads((out/'chain/receipts.json').read_text())
original=json.loads((ROOT/'evidence/smoke150_retry_20261211/chain/deployment.json').read_text())
assert deployment['contract']==original['contract'] and deployment['runtime_sha256']==original['runtime_sha256'] and deployment['genesis']==original['genesis']
assert len(receipts)==r['transaction_count'] and all(x['status']==1 for x in receipts)
audit=ROOT/'private/smoke150_resume_20261211/delivery_audit.jsonl'
events=[json.loads(x) for x in audit.read_text().splitlines()]
assert all(x.get('recipient_viewed')=='NOT_ASSERTED' for x in events if x['transport_write_completed'])
assert sum(x['transport_write_completed'] for x in events)==r['counts']['deliveryAttestedCount']
shutil.copy2(audit,out/'delivery_audit.jsonl')
summary={'status':'PASS','contract':deployment['contract'],'client':deployment['client'],'genesis':deployment['genesis'],'runtime_bytes':deployment['runtime_bytes'],'transactions':len(receipts),'unexpected_reverts':0,'counts':r['counts'],'stages':[],'previous_attempt':'../smoke150_20261211/results.json','input_enum_correction':'Adapter High=2 Medium=1 Low=0; prior inverted mapping caught by epsilon cross-check before any reservation/sample','gate_commit':'3c380d2'}
summary['continuation']=r.get('continuation');summary['original_deployment']='../smoke150_retry_20261211/chain/deployment.json'
summary['gas_used_total']=sum(x['gas'] for x in receipts)
lines=['# Integrated150-patient smoke — actual execution','',
f"PASS on `{deployment['client']}`, isolated RPC18545, chain1337, contract `{deployment['contract']}`.",
'','| Epoch | Groups | Group sizes | Participating | Excluded |','|---|---|---|---|---|']
for stage in r['stages']:
 members=[i for g in stage['groups'] for i in g['members']]
 assert len(members)==len(set(members)) and set(members).isdisjoint(stage['excluded'])
 assert len(stage['groups'])==stage['group_count'] and len(stage['per_patient_accounting'])==150
 sizes=[g['size'] for g in stage['groups']]
 eps=[x['epsilon_scaled']/1e6 for x in stage['per_patient_accounting']];d=[x['delta_scaled']/1e18 for x in stage['per_patient_accounting']]
 assert max(eps)<=5 and max(d)<=.00003
 entry={'epoch':stage['epoch'],'groups':stage['group_count'],'sizes':sizes,'participating':len(members),'excluded':stage['excluded'],'cumulative_epsilon_range':[min(eps),max(eps)],'cumulative_delta_range':[min(d),max(d)]}
 summary['stages'].append(entry);lines.append(f"| E{stage['epoch']} | {stage['group_count']} | {', '.join(map(str,sizes))} | {len(members)} | {len(stage['excluded'])} |")
lines+=['',f"Transactions: {len(receipts)}; unexpected reverts:0. Counters: `{r['counts']}`.",'',
'Each group used one Gaussian sample, real encrypted IPFS publication/retrieval, on-chain commitment, signed single-use challenge over certificate-verified local HTTPS, authenticated decryption and one delivery attestation. Every participating member was checked against exact minimum epsilon, lifetime epsilon/delta, and epoch uniqueness. Treatment used a separately authorized clinician; other eligible purposes used the researcher. All150 policy epsilons per epoch matched the offline integer model before grouping. Patient IDs are synthetic records from the original dataset, not150 recruited human participants.','',
'The first attempt failed an input-adapter sensitivity-enum cross-check before reservation or sampling. It remains saved separately. The corrected adapter uses High=2, Medium=1, Low=0, matching the existing Solidity score mapping. Contract source did not change. The retry used a fresh contract without resetting either network.','',
'That retry then stopped after its first completed delivery because a test assertion reversed the memberUsed(epoch,patient) arguments. The final continuation reconciled all three original receipts, the exact ciphertext/journal and the one completed transport/attestation. It did not resample, reserve, charge or deliver that group again. All remaining groups ran normally on the same contract. The unused original ephemeral clinician key was unavailable after process exit; a new authorized clinician handled only future Treatment requests. Historical failed result files remain unchanged. In the continuation chain/deployment.json, transaction denotes the receipt present at attachment; the actual original constructor receipt is in ../smoke150_retry_20261211/chain/deployment.json.','',
'## Evidence','',
'- `results.json`: groups, purpose/recipient, epsilon/delta/sensitivity, encrypted CID/hash, three receipt hashes per group, per-patient accounting and errors.','- `chain/receipts.json`: all setup, authorization, reservation, computation-marker, commit and attestation receipts.','- `chain/deployment.json`: Besu version, chain genesis and runtime identity.','- `delivery_audit.jsonl`: completed transport writes; no proof of viewing.','',
'## Limits','',
'This verifies controlled integration, not comparative TPS/latency/gas efficiency, scalability, clinical generalizability or an untrusted-engine guarantee. No full consensus benchmark repeated. Gaussian only in this smoke; the acceptance tests separately exercised mixed-mechanism accounting. Noise, input selection, durable private journals and keys remain trusted. Consent dates were rebased as documented in results.json. No manuscript or reviewer-response incorporation is implied.']
(out/'SMOKE_REPORT.md').write_text('\n'.join(lines)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2))
snap=out/'execution_snapshot';snap.mkdir(exist_ok=False)
manifest={}
for name in ['tests/smoke150.py','tests/integration.py','tests/disclosure_journal.py','tests/grouping.py','tests/chain_tools.py','contracts/CABDPGroup.sol']:
 p=ROOT/name;shutil.copy2(p,snap/p.name);manifest[name]=hashlib.sha256(p.read_bytes()).hexdigest()
(snap/'sha256.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(summary,indent=2))
