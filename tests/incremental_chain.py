"""Incremental actual-transaction checks. Not the complete 46-case suite."""
import json, time, hashlib, re, sys
from pathlib import Path
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
E=ROOT/'evidence'
w=Web3(Web3.HTTPProvider('http://127.0.0.1:18545',request_kwargs={'timeout':30}))
w.middleware_onion.inject(ExtraDataToPOAMiddleware,layer=0)
assert w.eth.chain_id==1337 and '25.10.0' in w.client_version
vals=w.provider.make_request('qbft_getValidatorsByBlockNumber',['latest'])['result'];assert len(vals)==4
source=(PROJECT/'scripts/deploy_contract.py').read_text()
key=re.search(r"DEFAULT_KEY=.*?'(0x[0-9a-f]{64})'",source).group(1)
a=w.eth.account.from_key(key)
artifact=json.loads((E/'compiled.json').read_text(encoding='utf-8-sig'))
v=next(v for k,v in artifact['contracts'].items() if k.endswith(':CABDPGroup'))
assert len(v['bin-runtime'])//2<=24576
nonce=w.eth.get_transaction_count(a.address,'pending')
receipts=[];checks=[]
def submit(fn):
 global nonce
 tx=fn.build_transaction({'from':a.address,'nonce':nonce,'chainId':1337,'gas':12000000,'gasPrice':0})
 h=w.eth.send_raw_transaction(a.sign_transaction(tx).raw_transaction);nonce+=1
 return h
def wait(h,expected=1):
 r=w.eth.wait_for_transaction_receipt(h,timeout=120)
 receipts.append({'hash':h.hex(),'status':r.status,'gas':r.gasUsed,'block':r.blockNumber})
 (E/'incremental_receipts.json').write_text(json.dumps(receipts,indent=2))
 assert r.status==expected,(h.hex(),r.status,expected)
 return r
def tx(fn):return wait(submit(fn))
def reject(name,fn):
 wait(submit(fn),0);checks.append({'check':name,'result':'PASS','kind':'actual_reverted_transaction'})
def check(name,ok):
 assert ok,name
 checks.append({'check':name,'result':'PASS'})
def batch(fns):
 hs=[submit(f) for f in fns]
 for h in hs:wait(h)
def save():
 (E/'incremental_results.json').write_text(json.dumps({'contract':c.address,'source_sha256':hashlib.sha256((ROOT/'contracts/CABDPGroup.sol').read_bytes()).hexdigest(),'rpc':'127.0.0.1:18545','client':w.client_version,'runtime_bytes':len(v['bin-runtime'])//2,'checks':checks,'scope':'Incremental; not all G01-G46; no smoke'},indent=2))
factory=w.eth.contract(abi=v['abi'],bytecode='0x'+v['bin'])
rc=tx(factory.constructor());c=w.eth.contract(address=rc.contractAddress,abi=v['abi'])
(E/'deployment.json').write_text(json.dumps({'address':c.address,'tx':receipts[-1],'rpc':'127.0.0.1:18545','client':w.client_version,'chain':1337,'validators':vals},indent=2))
try:
 tx(c.functions.setRole(a.address,2))
 q=Web3.keccak(text='glucose-aggregate-v1');df=Web3.keccak(text='bounded-glucose-0-200');ds=Web3.keccak(text='test-fixture')
 tx(c.functions.registerQuery(q,df,ds,200000000,0,1))
 ids=list(range(1,51));end=w.eth.get_block('latest').timestamp+400*86400
 batch([c.functions.registerPatient(i,a.address) for i in ids])
 batch([c.functions.setPolicy(i,0,2,1,end,True,False) for i in ids])
 batch([c.functions.authorizeRequest(i,i,q,2) for i in ids])
 eps=min(c.functions.epsilon(i).call() for i in ids[:25])
 def prop(members=ids[:25],req=None,e=None,mechanism=1,delta=10**13):
  return (q,a.address,members,req or members,mechanism,eps if e is None else e,delta,end-86400)
 p=prop();rid=c.functions.proposalId(p).call()
 reject('ticket required',c.functions.reserve(p))
 tx(c.functions.approveTicket(p))
 reject('exact minimum: too high',c.functions.reserve(prop(e=eps+1)))
 # wrong-epsilon proposal requires its own ticket to exercise epsilon check
 for value in [eps+1,eps-1]:
  bad=prop(e=value);tx(c.functions.approveTicket(bad));reject('incorrect epsilon '+str(value),c.functions.reserve(bad))
 tx(c.functions.reserve(p));check('all 25 member epsilon/delta charges',all(c.functions.epsilonSpent(i).call()==eps and c.functions.deltaSpent(i).call()==10**13 for i in ids[:25]))
 check('exact Gaussian cap',c.functions.DELTA_CAP().call()==3*10**13)
 reject('duplicate reserve',c.functions.reserve(p))
 check('atomic failed retry preserves balances',c.functions.epsilonSpent(1).call()==eps)
 reject('wrong empty ciphertext',c.functions.finalize(rid,b'\0'*32,''))
 tx(c.functions.finalize(rid,Web3.keccak(text='ciphertext-fixture'),'bafy-test-fixture'))
 check('committed state and authorized recipient',c.functions.canDisclose(rid,a.address).call())
 reject('duplicate finalize',c.functions.finalize(rid,Web3.keccak(text='different'),'other'))
 check('finalize did not charge twice',c.functions.epsilonSpent(1).call()==eps)
 tx(c.functions.setPolicy(1,0,2,1,end,False,True))
 try:c.functions.canDisclose(rid,a.address).call();raise AssertionError('revocation bypass')
 except Exception as e:
  assert 'revocation bypass' not in str(e)
  checks.append({'check':'postcommit revocation denies disclosure','result':'PASS','kind':'eth_call'})
 tx(c.functions.abort(rid,Web3.keccak(text='revoked')))
 check('abort nonrefundable and member stays locked',c.functions.epsilonSpent(1).call()==eps and c.functions.memberUsed(1,1).call()==rid)
 reject('aborted finalize',c.functions.finalize(rid,Web3.keccak(text='x'),'x'))
 reject('aborted reactivation',c.functions.reserve(p))
 # Independent second cohort checks rollback, malformed groups and scope.
 p2=prop(ids[25:]);id2=c.functions.proposalId(p2).call();tx(c.functions.approveTicket(p2))
 tx(c.functions.reduceAllowance(50,0));reject('insolvent last member atomic rejection',c.functions.reserve(p2))
 check('no partial charges on 24 solvent members',all(c.functions.epsilonSpent(i).call()==0 for i in ids[25:]))
 for label,members,req in [('small',ids[25:49],ids[25:49]),('duplicates',[26]*25,[26]*25),('unsorted',list(reversed(ids[25:])),list(reversed(ids[25:]))),('request mismatch',ids[25:],ids[:25])]:
  bad=prop(members,req);tx(c.functions.approveTicket(bad));reject(label,c.functions.reserve(bad))
 bad=prop(ids[25:],mechanism=0,delta=10**13);tx(c.functions.approveTicket(bad));reject('pure mechanism must have zero delta',c.functions.reserve(bad))
 tx(c.functions.controls(True,8,2));reject('pause blocks new reservation',c.functions.reserve(p2));tx(c.functions.controls(False,8,2))
 reject('cannot top up spent allowance',c.functions.reduceAllowance(1,5000001))
 # Complete three controlled epochs; Gaussian charges compose even after abort.
 for stage in [2,3]:
  tx(c.functions.advanceEpoch());tx(c.functions.setPolicy(1,0,2,1,end,True,False))
  req=[stage*1000+i for i in ids[:25]]
  batch([c.functions.authorizeRequest(n,i,q,2) for n,i in zip(req,ids[:25])])
  p3=prop(ids[:25],req);id3=c.functions.proposalId(p3).call();tx(c.functions.approveTicket(p3));tx(c.functions.reserve(p3));tx(c.functions.abort(id3,Web3.keccak(text='test-abandon')))
 check('epsilon sums across E1-E3',c.functions.epsilonSpent(1).call()==3*eps)
 check('delta reaches cap including aborted reservations',c.functions.deltaSpent(1).call()==3*10**13)
 reject('cannot create fourth accounting epoch',c.functions.advanceEpoch())
 # Clinical eligibility is purpose AND role, never just the consent label.
 qt=Web3.keccak(text='treatment');tx(c.functions.registerQuery(qt,df,ds,200000000,2,1));tx(c.functions.setPolicy(26,2,2,1,end,True,False))
 reject('researcher cannot request Treatment aggregate',c.functions.authorizeRequest(9001,26,qt,2))
 tx(c.functions.setRole(a.address,1));tx(c.functions.authorizeRequest(9001,26,qt,2));check('clinician Treatment request accepted',c.functions.requests(9001).call()[0]==a.address)
 check('no legacy/raw release ABI',not any(x.get('name') in ['releasePrivateAggregate','statusByRequester','AccessGranted','PartialAccessGranted'] for x in v['abi']))
 save();print(json.dumps({'checks_passed':len(checks),'transactions':len(receipts),'contract':c.address,'runtime_bytes':len(v['bin-runtime'])//2,'scope':'incremental only'},indent=2),flush=True)
except Exception as ex:
 save();(E/'incremental_failure.txt').write_text(repr(ex));raise
