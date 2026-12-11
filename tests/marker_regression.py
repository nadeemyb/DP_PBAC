"""Additional G38 regression for the new irreversible computation gate.
Reuses only the test-only cap fixture after its completed tests, not smoke state.
"""
import json
from web3 import Web3
from chain_tools import ROOT,Chain
base=ROOT/'evidence/remaining15_20261211';prior=base/'focused_retry/cap_fixture';out=base/'marker_regression'
d=json.loads((prior/'deployment.json').read_text());receipts=json.loads((prior/'receipts.json').read_text())
h=Chain(out,base/'harness_compiled.json','CABDPBudgetHarness',existing=d['contract'],prior_receipts=receipts);c=h.c;h.phase='G38-marker-regression'
checks=[]
try:
 ids=list(range(1,26));h.batch([c.functions.seedPriorSpend(i,0,0) for i in ids])
 q=Web3.keccak(text='focused Glucose query');end=c.functions.policies(1).call()[2];e=c.functions.epsilon(1).call();p=(q,h.a.address,ids,ids,1,e,10**13,end-1)
 rid=bytes(c.functions.proposalId(p).call());assert c.functions.tickets(rid).call()
 h.tx(c.functions.reserve(p));digest=Web3.keccak(text='ciphertext fixture');cid='test-encrypted-publication-fixture';claim=c.functions.commitmentFor(rid,digest,cid).call()
 h.reject(c.functions.finalize(rid,digest,cid,claim),'NO_COMPUTATION')
 assert c.functions.publication(rid).call()[0]==b'\0'*32 and not c.functions.computationState(rid).call()
 checks.append('finalize without computation marker reverts and rolls publication commitment back')
 outsider=h.w.eth.account.create();h.reject(c.functions.beginComputation(rid),'CONTROLLER',outsider)
 assert not c.functions.computationState(rid).call();checks.append('unauthorized actor cannot start computation')
 h.tx(c.functions.beginComputation(rid));h.reject(c.functions.beginComputation(rid),'COMPUTATION_STATE')
 assert c.functions.computationState(rid).call();checks.append('exactly one computation start succeeds')
 h.tx(c.functions.abort(rid,Web3.keccak(text='marker-regression-complete')));h.reject(c.functions.beginComputation(rid),'COMPUTATION_STATE')
 assert c.functions.computationState(rid).call() and all(c.functions.epsilonSpent(i).call()==e and c.functions.deltaSpent(i).call()==10**13 for i in ids)
 checks.append('abort does not clear marker, refund budget or reactivate computation')
 result={'status':'PASS','case':'G38','assertions':checks,'fixture':'Test-only inherited cap harness; production source has no spend-seeding API'}
except Exception:
 import traceback
 result={'status':'FAIL','case':'G38','assertions':checks,'error':traceback.format_exc()}
(out/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['status']=='PASS'
