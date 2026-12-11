"""Evidence aggregation; refuses to open smoke gate without complete checks."""
import hashlib,json,re,shutil
from pathlib import Path
from chain_tools import ROOT,PROJECT
base=ROOT/'evidence/remaining15_20261211';main=ROOT/'evidence/remaining15_resume_20261211'
raw=json.loads((main/'acceptance_results.json').read_text());extra=json.loads((base/'focused_retry/results.json').read_text())
assert raw['complete'] and len(raw['cases'])==46 and len(extra)==15
sha=hashlib.sha256((ROOT/'contracts/CABDPGroup.sol').read_bytes()).hexdigest();assert sha==raw['source_sha256']
assert 'Ran 7 tests' in (base/'journal_units.log').read_text() and 'OK' in (base/'journal_units.log').read_text()
titles=dict(re.findall(r'\| (G\d\d) \| ([^|]+) \|',(PROJECT/'revision/baseline_20261211/PLANNED_TESTS.md').read_text()))
report={'source_sha256':sha,'cases':{},'history':[
 {'path':'evidence/g12_retry2_20261211','outcome':'44 assertion sets passed before SciPy import interruption; G32/G33 subsequently completed separately; strict prior coverage31 PASS15 PARTIAL'},
 {'path':'evidence/remaining15_20261211','outcome':'New marker contract compiled; first beginComputation reverted at1M gas before sample; reservation retained'},
 {'path':'evidence/remaining15_resume_20261211','outcome':'Receipt/storage verified no computation/sample; only reverted begin marker retried at8M; all46 sets completed; earlier setup results inherited with provenance'},
 {'path':'evidence/remaining15_20261211/focused','outcome':'G05/G36/G30/G31/G42 passed, then G41 interrupted by Besu read-only eth_call -32603; retained'},
 {'path':'evidence/remaining15_20261211/focused_retry','outcome':'Fresh isolated contract; bounded logged read-only -32603 retries; never implicit transaction retransmission'}]}
lines=['# Verified G01–G46 acceptance assessment','',
'Individual requirement coverage, not a claim of one uninterrupted fresh process. Earlier failures and continuations remain intact. G32/G33 now execute in the current base continuation without SciPy, using the same integer/reference-time CSV model. Historical SciPy failure is not relabeled as success.','',
'Supplementary tests close each of the15 inherited gaps. G22 uses a test-only inherited prior-spend fixture to reach the actual reserve budget guard independently of epoch/member barriers; production has no seeding API. No comparative performance claim.','',
'| Case | Requirement | Status | Execution evidence |','|---|---|---|---|']
for key in sorted(raw['cases']):
 v=raw['cases'][key];supp=extra.get(key);status='PASS' if v['status']=='PASS' and (supp is None or supp['status']=='PASS') else 'PARTIAL'
 report['cases'][key]={'status':status,'requirement':titles.get(key,''),'base_assertions':v['assertions'],'base_evidence':'../remaining15_resume_20261211/acceptance_results.json','supplementary_assertions':supp['assertions'] if supp else [],'supplementary_evidence':'focused_retry/results.json' if supp else None}
 lines.append(f"| {key} | {titles.get(key,'')} | {status} | base continuation"+('; focused_retry' if supp else '')+' |')
report['counts']={s:sum(x['status']==s for x in report['cases'].values()) for s in ['PASS','PARTIAL','FAIL','NOT RUN']}
assert report['counts']=={'PASS':46,'PARTIAL':0,'FAIL':0,'NOT RUN':0},report['counts']
lines+=['','Counts:46 PASS,0 PARTIAL,0 FAIL,0 NOT RUN. Seven local journal unit tests also passed.','', '## Preserved execution history','']
for entry in report['history']:lines.append(f"- `{entry['path']}`: {entry['outcome']}.")
lines+=['','## Remaining trust and deployment limits','',
'This is controlled experimental validation on isolated Besu25.10.0 QBFT, not a formal proof or independent security audit. The engine, input selection, noise, private keys, local disk durability and operator remain trusted. Nonrefundable reservations create availability/budget-exhaustion risk. Revocation cannot retract delivered keys or make an external transport atomic with later chain changes. Delivery logs attest transport, not viewing. No manuscript/reviewer point is closed by these tests alone.']
(base/'VERIFIED_G01_G46.json').write_text(json.dumps(report,indent=2));(base/'VERIFIED_G01_G46.md').write_text('\n'.join(lines)+'\n')
snap=base/'verified_source_snapshot';snap.mkdir(exist_ok=False)
files=['contracts/CABDPGroup.sol','tests/acceptance46.py','tests/close_partial15.py','tests/chain_tools.py','tests/integration.py','tests/disclosure_journal.py','tests/smoke150.py','tests/CABDPBudgetHarness.sol']
manifest={}
for name in files:
 p=ROOT/name;manifest[name]=hashlib.sha256(p.read_bytes()).hexdigest();shutil.copy2(p,snap/p.name)
(snap/'sha256.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(report['counts']))
