"""Gated integrated smoke: real original 150 rows, controlled sequential epochs.
Not a consensus benchmark. Gaussian bounded replace-one mean, public cohort.
"""
import base64,csv,datetime,hashlib,json,math,secrets,time,traceback
from pathlib import Path
import requests
from web3 import Web3
from eth_account.messages import encode_defunct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from chain_tools import Chain,ROOT,PROJECT
from integration import Pipeline
from grouping import groups

gate=json.loads((ROOT/'evidence/remaining15_20261211/VERIFIED_G01_G46.json').read_text())
assert len(gate['cases'])==46 and all(v['status']=='PASS' for v in gate['cases'].values())
assert gate['source_sha256']==hashlib.sha256((ROOT/'contracts/CABDPGroup.sol').read_bytes()).hexdigest()
OUT=ROOT/'evidence/smoke150_20261211';OUT.mkdir(exist_ok=False)
PRIVATE=ROOT/'private/smoke150_20261211';PRIVATE.mkdir(exist_ok=False)
report={'status':'RUNNING','patients':150,'stages':[],'errors':[],
 'adjacency':'bounded replace-one Glucose mean in [0,200], fixed public-policy cohort',
 'noise':'SystemRandom.gauss; sigma=ceil(200e6/n)/1e6 * sqrt(2 ln(1.25/delta))/epsilon',
 'delta_per_reservation':0.00001,'cumulative_delta_cap':0.00003,
 'limitations':['Trusted off-chain input selection/noise/key storage','Transport attestation is not proof of viewing','No comparative performance claim','Original policy durations rebased onto live chain time; policy score verified against fixed reference']}
def save():(OUT/'results.json').write_text(json.dumps(report,indent=2))
server=None
try:
 h=Chain(OUT/'chain',ROOT/'evidence/remaining15_20261211/compiled.json');c=h.c;w=h.w;a=h.a;b=w.eth.account.create()
 n=h.nonce(a);tx={'to':b.address,'value':10**18,'nonce':n,'gas':21000,'gasPrice':0,'chainId':1337}
 hh=w.eth.send_raw_transaction(a.sign_transaction(tx).raw_transaction);h.nonces[a.address]=n+1;h.wait(hh)
 h.tx(c.functions.setRole(a.address,2));h.tx(c.functions.setRole(b.address,1))
 ids=list(range(1,151));h.batch([c.functions.registerPatient(i,a.address) for i in ids])
 glucose=list(csv.DictReader((PROJECT/'data/diabetes.csv').open()))[:150]
 assert [x['patient_id'] for x in glucose]==[f'P{i:03}' for i in ids]
 values={i:min(200,max(0,float(row['Glucose']))) for i,row in zip(ids,glucose)}
 dataset=Web3.keccak((PROJECT/'data/diabetes.csv').read_bytes())
 purpose={'Research':0,'Analysis':1,'Treatment':2,'Both':3,'Commercial':4};access={'Minor':1,'Partial':2,'Full':3};sens={'High':0,'Medium':1,'Low':2}
 queries={}
 for name,p in purpose.items():
  q=Web3.keccak(text='smoke150 bounded Glucose mean '+name);queries[name]=q
  h.tx(c.functions.registerQuery(q,Web3.keccak(text='Glucose bounded mean [0,200];fixed public cohort;replace-one'),dataset,200000000,p,1))
 p=Pipeline(c,PRIVATE,begin=lambda rid:h.tx(c.functions.beginComputation(rid)))
 for q in queries.values():p.bind_query(q,c.functions.queries(q).call())
 server,thread,cert=p.https_server();url=f'https://127.0.0.1:{server.server_port}'
 eps={i:0 for i in ids};delta={i:0 for i in ids};rng=secrets.SystemRandom()
 import sys
 sys.path.insert(0,str(PROJECT/'benchmark'));import test_epsilon_model as model
 files=['consent1000.csv','e2consent1000.csv','e3consent1000.csv']
 for epoch,filename in enumerate(files,1):
  h.phase=f'E{epoch}'
  if epoch>1:h.tx(c.functions.advanceEpoch())
  rows=list(csv.DictReader((PROJECT/'data'/filename).open()))[:150];base=h.now();records=[];policies=[]
  for i,row in zip(ids,rows):
   duration=int((datetime.datetime.strptime(row['valid_until'],'%d/%m/%Y')-datetime.datetime(2026,9,14)).total_seconds())-3600
   assert duration>0
   name=row['purpose'].strip().title();scope=row['access_level'].strip().title();s=row['sensitivity'].strip().title()
   consent=row['consent_granted'].upper()=='TRUE';revoked=row['revoked'].upper()=='TRUE'
   policies.append(c.functions.setPolicy(i,purpose[name],access[scope],sens[s],base+duration,consent,revoked))
   if consent and not revoked:
    actor=b if name=='Treatment' else a
    t=100000 if duration<180*86400 else 500000 if duration<365*86400 else 1000000
    e=model.derive_epsilon_scaled(model.PURPOSE[name],model.ACCESS[scope],t,model.SENSITIVITY[s])[2]
    records.append({'id':i,'purpose':name,'requester':actor.address,'epsilon':e,'scope':access[scope]})
  h.batch(policies)
  for r in records:assert c.functions.epsilon(r['id']).call()==r['epsilon']
  cohorts,excluded=groups(records);lookup={r['id']:r for r in records}
  stage={'epoch':epoch,'source':filename,'source_sha256':hashlib.sha256((PROJECT/'data'/filename).read_bytes()).hexdigest(),'group_count':len(cohorts),'excluded':excluded,'groups':[]}
  report['stages'].append(stage);save()
  for j,members in enumerate(cohorts,1):
   first=lookup[members[0]];name=first['purpose'];actor=b if name=='Treatment' else a;q=queries[name]
   assert all(lookup[i]['purpose']==name and lookup[i]['requester']==actor.address for i in members)
   req=[epoch*10000+i for i in members]
   h.batch([c.functions.authorizeRequest(n,i,q,lookup[i]['scope']) for n,i in zip(req,members)],actor)
   e=min(c.functions.epsilon(i).call() for i in members);proposal=(q,actor.address,members,req,1,e,10**13,h.now()+3600)
   rid,reserve=h.reserve(proposal);draws=[0];sensitivity=math.ceil(200000000/len(members))/1e6
   assert c.functions.details(rid).call()[4]==int(math.ceil(200000000/len(members)))
   sigma=sensitivity*math.sqrt(2*math.log(1.25/1e-5))/(e/1e6)
   def sample():
    draws[0]+=1
    return {'noisy_mean':sum(values[i] for i in members)/len(members)+rng.gauss(0,sigma),'mechanism':'Gaussian','epsilon':e/1e6,'delta':1e-5}
   cid,digest=p.prepare_confirmed(reserve.transactionHash,rid,sample);commit=h.finalize(rid,digest,cid)
   nonce,msg=p.challenge(rid);sig=actor.sign_message(encode_defunct(text=msg)).signature.hex()
   response=requests.post(url,json={'rid':rid.hex(),'nonce':nonce,'signature':sig,'recipient':actor.address},verify=cert,timeout=30)
   assert response.status_code==200
   state=p.recover(rid);ct=base64.b64decode(state['ciphertext']);payload=json.loads(AESGCM(base64.b64decode(response.json()['key'])).decrypt(ct[:12],ct[12:],bytes(c.functions.record(rid).call()[3])))
   assert payload['reservation']==rid.hex() and math.isfinite(payload['value']['noisy_mean']) and draws[0]==1
   # Wait only for local handler's completed-write audit; no claim recipient viewed.
   limit=time.monotonic()+5
   while not any(x.get('reservation')==rid.hex() and x['transport_write_completed'] for x in p.attempts) and time.monotonic()<limit:time.sleep(.01)
   assert any(x.get('reservation')==rid.hex() and x['transport_write_completed'] for x in p.attempts)
   delivery=h.tx(c.functions.acknowledgeDelivery(rid))
   for i in members:
    eps[i]+=e;delta[i]+=10**13
    assert c.functions.epsilonSpent(i).call()==eps[i] and c.functions.deltaSpent(i).call()==delta[i]<=3*10**13
    assert eps[i]<=c.functions.allowance(i).call() and c.functions.memberUsed(i,epoch).call()==rid
   stage['groups'].append({'reservation':rid.hex(),'purpose':name,'requester':actor.address,'members':members,'size':len(members),'epsilon_scaled':e,'delta_scaled':10**13,'sensitivity':sensitivity,'sigma':sigma,'cid':cid,'ciphertext_sha256':digest.hex(),'reserve_receipt':reserve.transactionHash.hex(),'commit_receipt':commit.transactionHash.hex(),'delivery_receipt':delivery.transactionHash.hex(),'sample_count':draws[0],'recipient_viewed':'NOT_ASSERTED'})
   save();print(f'E{epoch} group {j}/{len(cohorts)} delivered',flush=True)
  assert c.functions.pending().call()==0
  stage['per_patient_accounting']=[{'patient':i,'epsilon_scaled':eps[i],'delta_scaled':delta[i]} for i in ids];save()
 report['counts']={name:getattr(c.functions,name)().call() for name in ['acceptedCount','committedCount','abortedCount','expiredCount','deliveryAttestedCount']}
 assert report['counts']['acceptedCount']==sum(s['group_count'] for s in report['stages'])==report['counts']['committedCount']==report['counts']['deliveryAttestedCount']
 report['transaction_count']=len(h.receipts);report['unexpected_reverts']=sum(r['status']==0 for r in h.receipts);assert report['unexpected_reverts']==0
 report['status']='PASS'
except Exception:
 report['status']='FAIL';report['errors'].append(traceback.format_exc());print(traceback.format_exc(),flush=True)
finally:
 if server:server.shutdown();server.server_close()
 save()
raise SystemExit(0 if report['status']=='PASS' else 1)
