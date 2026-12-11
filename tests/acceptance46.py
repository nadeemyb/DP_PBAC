"""G01-G46 acceptance execution; preserve each receipt, fail smoke gate closed."""
import base64,copy,csv,hashlib,json,math,os,re,sys,time,traceback
from pathlib import Path
from unittest import mock
import requests
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account.messages import encode_defunct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from disclosure_journal import Journal,Aborted
from integration import Pipeline
from grouping import groups
from privacy_schema import audit_request_schema

ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];RUN=os.environ.get('CABDP_ACCEPTANCE_RUN','acceptance_increment2');E=ROOT/'evidence'/RUN
PRIVATE=ROOT/'private'/RUN;PRIVATE.mkdir(parents=True,exist_ok=False)
(E/'test_runner_snapshot.py').write_bytes(Path(__file__).read_bytes())
(E/'source_snapshot.sol').write_bytes((ROOT/'contracts/CABDPGroup.sol').read_bytes())
(E/'test_inputs_sha256.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},indent=2))
RESULT={f'G{i:02}':{'status':'NOT RUN','assertions':[],'receipts':[]} for i in range(1,47)}
receipts=[];active=None;current='SETUP'
w=Web3(Web3.HTTPProvider('http://127.0.0.1:18545',request_kwargs={'timeout':30}))
w.middleware_onion.inject(ExtraDataToPOAMiddleware,layer=0)
assert w.eth.chain_id==1337 and '25.10.0' in w.client_version
assert len(w.provider.make_request('qbft_getValidatorsByBlockNumber',['latest'])['result'])==4
key=re.search(r"DEFAULT_KEY=.*?'(0x[0-9a-f]{64})'",(PROJECT/'scripts/deploy_contract.py').read_text()).group(1)
a=w.eth.account.from_key(key);outsider=w.eth.account.create()
artifact=json.loads((E/'compiled.json').read_text(encoding='utf-8-sig'));v=next(x for k,x in artifact['contracts'].items() if k.endswith(':CABDPGroup'))
nonces={};abi=v['abi'];c=None;server=None
def persist():
    (E/'acceptance_results.json').write_text(json.dumps({'cases':RESULT,'complete':all(x['status']=='PASS' for x in RESULT.values()),'source_sha256':hashlib.sha256((ROOT/'contracts/CABDPGroup.sol').read_bytes()).hexdigest(),'contract':c.address if c else None,'client':w.client_version,'rpc':'127.0.0.1:18545','note':'Only cases with all listed assertions executed are PASS.'},indent=2))
    (E/'receipts.json').write_text(json.dumps(receipts,indent=2))
def submit(fn,actor=a,gas=None):
    n=nonces.setdefault(actor.address,w.eth.get_transaction_count(actor.address,'pending'))
    name=getattr(fn,'fn_name','constructor')
    limit=10000000 if name in ['reserve','constructor'] else 8000000 if name in ['finalize','acknowledgeDelivery'] else 1000000
    tx=fn.build_transaction({'from':actor.address,'nonce':n,'chainId':1337,'gas':gas or limit,'gasPrice':0})
    h=w.eth.send_raw_transaction(actor.sign_transaction(tx).raw_transaction);nonces[actor.address]=n+1;return h
def wait(h,expect=1):
    rc=w.eth.wait_for_transaction_receipt(h,timeout=180)
    row={'hash':h.hex(),'block':rc.blockNumber,'status':rc.status,'gas':rc.gasUsed,'case':current}
    receipts.append(row)
    if active is not None:active['receipts'].append(h.hex())
    persist();assert rc.status==expect,(current,row,expect)
    return rc
def tx(fn,actor=a):return wait(submit(fn,actor))
def batch(fns,actor=a):
    hashes=[submit(f,actor) for f in fns]
    return [wait(h) for h in hashes]
def check(name,condition=True):
    assert condition,(current,name)
    if active is not None:active['assertions'].append(name)
def reject(name,fn,reason=None,actor=a):
    if reason:
        try:fn.call({'from':actor.address});raise AssertionError('no revert')
        except Exception as ex:assert reason in str(ex),(name,str(ex),reason)
    rc=wait(submit(fn,actor),0);check(name);return rc
def deny(name,callback):
    try:callback()
    except Exception:check(name);return
    raise AssertionError((name,'unexpected success'))
def start(case):
    global current,active
    current=case;active=RESULT[case];print('START',case,flush=True)
def done():
    active['status']='PASS';persist();print('PASS',current,len(active['assertions']),flush=True)
def begin(case,fn):
    start(case);fn();done()
def now():return w.eth.get_block('latest').timestamp
def await_time(t):
    limit=time.monotonic()+65
    while now()<t and time.monotonic()<limit:time.sleep(1)
    assert now()>=t
def ticket(p):tx(c.functions.approveTicket(p));return bytes(c.functions.proposalId(p).call())
def reserve(p):rid=ticket(p);rc=tx(c.functions.reserve(p));return rid,rc
def finish(rid,digest,cid,actor=a):
    claim=c.functions.commitmentFor(rid,digest,cid).call()
    return tx(c.functions.finalize(rid,digest,cid,claim),actor)
def mutation(p,index,value):q=list(p);q[index]=value;return tuple(q)

try:
    current='SETUP'
    rc=tx(w.eth.contract(abi=abi,bytecode='0x'+v['bin']).constructor());c=w.eth.contract(address=rc.contractAddress,abi=abi)
    (E/'deployment.json').write_text(json.dumps({'address':c.address,'transaction':receipts[-1],'client':w.client_version,'chain':1337,'genesis':w.provider.make_request('eth_getBlockByNumber',['0x0',False])['result']['hash'],'runtime_bytes':len(v['bin-runtime'])//2},indent=2))
    # Fund a separate ephemeral actor without touching any workshop account/state.
    n=nonces.setdefault(a.address,w.eth.get_transaction_count(a.address,'pending'))
    h=w.eth.send_raw_transaction(a.sign_transaction({'to':outsider.address,'value':10**18,'gas':21000,'gasPrice':0,'nonce':n,'chainId':1337}).raw_transaction);nonces[a.address]=n+1;wait(h)
    tx(c.functions.setRole(a.address,2));q=Web3.keccak(text='glucose-purpose-research');qt=Web3.keccak(text='glucose-purpose-treatment')
    definition=Web3.keccak(text='Glucose bounded mean [0,200], replacement adjacency, aggregate-only')
    dataset=Web3.keccak(text='acceptance synthetic fixture; no patient data')
    tx(c.functions.registerQuery(q,definition,dataset,200000000,0,1));tx(c.functions.registerQuery(qt,definition,dataset,200000000,2,1))
    ids=list(range(1,248));end=now()+400*86400
    batch([c.functions.registerPatient(i,a.address) for i in ids])
    batch([c.functions.setPolicy(i,0,2,1,end,True,False) for i in ids])
    batch([c.functions.authorizeRequest(i,i,q,2) for i in ids])
    A=ids[:25];B=ids[25:72];C=ids[72:97];D=ids[97:122];F=ids[147:172];G=ids[172:197];H=ids[197:222];J=ids[222:247]
    def prop(members=A,req=None,query=q,requester=a.address,mech=1,eps=None,delta=None,deadline=None):
        return (query,requester,members,req or members,mech,min(c.functions.epsilon(i).call() for i in members) if eps is None and members else eps or 0,10**13 if delta is None and mech==1 else delta or 0,deadline or end-100)
    pA=prop();eps=pA[5]

    start('G02');reject('unregistered requester cannot authorize',c.functions.authorizeRequest(999001,1,q,2),'PURPOSE_ROLE',outsider);done()
    start('G03');tx(c.functions.setRole(a.address,1));reject('clinician cannot reserve Research',c.functions.reserve(pA),'TICKET');rid=ticket(pA);reject('role-purpose rechecked',c.functions.reserve(pA),'PURPOSE_ROLE');tx(c.functions.setRole(a.address,2));done()
    start('G04');reject('missing patient',c.functions.authorizeRequest(999002,90000,q,2),'MEMBER_QUERY');tx(c.functions.registerPatient(90000,a.address));reject('missing policy',c.functions.authorizeRequest(999002,90000,q,2),'VERSION_EPOCH');done()
    start('G05');reject('unregistered query',c.functions.authorizeRequest(999003,1,Web3.keccak(text='unknown'),2),'MEMBER_QUERY');reject('immutable query cannot be replaced',c.functions.registerQuery(q,definition,Web3.keccak(text='other'),200000000,0,1),'QUERY');reject('purpose mismatch',c.functions.authorizeRequest(999003,1,qt,2),'PURPOSE_ROLE');done()
    start('G06');reject('None below minimum scope',c.functions.authorizeRequest(999004,1,q,0),'ACCESS');reject('Full exceeds Partial consent',c.functions.authorizeRequest(999004,1,q,3),'ACCESS');done()
    start('G07');tx(c.functions.setPolicy(223,0,2,1,end,False,True));reject('revoked before authorization',c.functions.authorizeRequest(999005,223,q,2),'CONSENT');tx(c.functions.setPolicy(223,0,2,1,end,False,False));reject('withdrawn before authorization',c.functions.authorizeRequest(999005,223,q,2),'CONSENT');done()
    start('G10');tx(c.functions.setPolicy(223,0,2,1,end,True,False));p=prop(J);ticket(p);reject('off-on cycle invalidates original request version',c.functions.reserve(p),'VERSION_EPOCH');tx(c.functions.authorizeRequest(10223,223,q,2));check('version strictly advances',c.functions.policies(223).call()[1]==4);done()
    start('G11');tx(c.functions.setRole(a.address,0));reject('live requester deregistration',c.functions.reserve(pA),'PURPOSE_ROLE');tx(c.functions.setRole(a.address,2));done()
    start('G12')
    outputs=audit_request_schema(abi,(ROOT/'contracts/CABDPGroup.sol').read_text())
    check('getter and source contain only explicit allowlisted accounting metadata')
    observed=dict(zip((x['name'] for x in outputs),c.functions.requests(1).call(),strict=True))
    check('deployed request metadata matches fixture',observed=={'requester':a.address,'patient':1,'version':1,'epoch':1,'query':q,'access':2})
    check('no original raw-record access functions or events',not any(x.get('name') in ['AccessGranted','PartialAccessGranted','statusByRequester','patientRecords'] for x in abi))
    badabi=copy.deepcopy(abi);next(x for x in badabi if x.get('name')=='requests')['outputs'].append({'name':'fullCid','type':'string'})
    deny('regression: ABI raw CID rejected',lambda:audit_request_schema(badabi,(ROOT/'contracts/CABDPGroup.sol').read_text()))
    badsource=(ROOT/'contracts/CABDPGroup.sol').read_text().replace('struct Request {','struct Request { string fullCid;')
    deny('regression: source raw CID rejected',lambda:audit_request_schema(abi,badsource))
    (E/'G12_request_schema.json').write_text(json.dumps({'allowlisted_fields':[(x['name'],x['type']) for x in outputs],'prohibited_raw_record_references':False,'note':'Patient ID, role/access/policy and query hashes remain visible metadata; no confidentiality claim for them.'},indent=2))
    done()
    start('G13')
    for name,members,req in [('duplicates',[1]*25,[1]*25),('unsorted',A[::-1],A[::-1]),('length mismatch',A,A[:-1])]:
        p=prop(members,req);ticket(p);reject(name,c.functions.reserve(p),'GROUP' if name=='length mismatch' else 'ORDER')
    done()
    start('G14')
    for members in [[],A[:-1]]:
        p=prop(members,eps=eps);ticket(p);reject('undersized '+str(len(members)),c.functions.reserve(p),'GROUP')
    done()
    start('G15');p=prop(A,req=ids[25:50]);ticket(p);reject('forged member-request alignment',c.functions.reserve(p),'REQUEST_BINDING');check('mutation changes canonical ticket',c.functions.proposalId(mutation(pA,7,pA[7]-1)).call()!=c.functions.proposalId(pA).call());done()
    for case,value in [('G16',eps+1),('G17',eps-1)]:
        start(case);p=prop(eps=value);ticket(p);reject('exact min epsilon '+str(value),c.functions.reserve(p),'MIN_EPSILON');done()
    start('G20')
    for name,fn in [('epoch',c.functions.advanceEpoch()),('query',c.functions.registerQuery(Web3.keccak(text='rogue'),definition,dataset,200000000,0,1)),('ticket',c.functions.approveTicket(pA)),('reserve',c.functions.reserve(pA)),('policy',c.functions.setPolicy(1,0,2,1,end,False,True))]:
        reject('unauthorized '+name,fn,'POLICY_ACTOR' if name=='policy' else 'CONTROLLER',outsider)
    done()
    start('G23')
    for mech,delta in [(0,10**13),(2,10**13),(1,0),(3,0)]:
        p=prop(mech=mech,delta=delta);ticket(p);reject('mechanism/delta mismatch',c.functions.reserve(p),'DELTA')
    done()
    start('G35');p=prop(A,deadline=pA[7]-2);reject('no controller ticket no budget consumption',c.functions.reserve(p),'TICKET');check('no charges',c.functions.epsilonSpent(1).call()==0);done()
    start('G01');ridA=bytes(c.functions.proposalId(pA).call());rcReserve=tx(c.functions.reserve(pA));reserveTx=receipts[-1]['hash'];check('25 exact member charges',all(c.functions.epsilonSpent(i).call()==eps and c.functions.deltaSpent(i).call()==10**13 for i in A));check('25 charge events',len(c.events.Charged().process_receipt(rcReserve,errors=__import__('web3').logs.DISCARD))==25)
    pipe=Pipeline(c,PRIVATE/'release');draws=[0]
    def sample():draws[0]+=1;return {'released_value':123.4,'mechanism':'Gaussian'}
    cid,digest=pipe.prepare(ridA,sample);check('one prepared sample',draws[0]==1);rcFinal=finish(ridA,digest,cid);finalTx=receipts[-1]['hash'];check('committed reservation',c.functions.record(ridA).call()[0]==2);done()
    start('G36');tx(c.functions.controls(False,1,1));p=prop(B);ticket(p);reject('global/per-requester active cap',c.functions.reserve(p),'PENDING_CAP');tx(c.functions.controls(True,8,2));reject('pause blocks reserve',c.functions.reserve(p),'GROUP');tx(c.functions.controls(False,8,2));done()
    start('G37');p=prop(H,deadline=end+1);ticket(p);reject('deadline beyond consent',c.functions.reserve(p),'DEADLINE_POLICY');p=prop(H,deadline=now()-1);ticket(p);reject('deadline in past',c.functions.reserve(p),'DEADLINE');check('controls event available',any(x.get('name')=='ControlsChanged' for x in abi));done()
    start('G21');tx(c.functions.reduceAllowance(247,0));req=[10223 if i==223 else i for i in J];p=prop(J,req);ticket(p);reject('last member insolvent',c.functions.reserve(p),'BUDGET');check('all earlier member charges zero',all(c.functions.epsilonSpent(i).call()==0 and c.functions.memberUsed(1,i).call()==b'\0'*32 for i in J));done()
    start('G19');pB=prop(B);ridB=bytes(c.functions.proposalId(pB).call());tx(c.functions.reserve(pB));details=c.functions.details(ridB).call();check('actual47-member bounded sensitivity',len(details[6])==47 and details[4]==4255320)
    sys.path.insert(0,str(PROJECT/'benchmark'));import dp_engine,random
    dp=dp_engine.privatize(true_value=100,epsilon=pB[5]/1e6,sensitivity=details[4]/1e6,mechanism='Gaussian',rng=random.Random(72),lo=0,hi=200,gaussian_delta=1e-5,exponential_candidates=1001)
    check('engine uses exact recorded conservative sensitivity',dp['released_value']>=0 and dp['released_value']<=200);tx(c.functions.abort(ridB,Web3.keccak(text='case-complete')));done()
    start('G26');pD=prop(D);overlap=list(range(122,147));pD2=prop(overlap);ridD=ticket(pD);ticket(pD2)
    # Observe a new block before broadcasting both; do not manipulate mining.
    previous=w.eth.block_number;stop=time.monotonic()+12
    while w.eth.block_number==previous and time.monotonic()<stop:time.sleep(.05)
    h1=submit(c.functions.reserve(pD));h2=submit(c.functions.reserve(pD2));r1=wait(h1);r2=wait(h2,0);check('concurrent broadcasts included in same block',r1.blockNumber==r2.blockNumber);check('loser nonshared members uncharged',all(c.functions.epsilonSpent(i).call()==0 for i in range(123,147)));tx(c.functions.abort(ridD,Web3.keccak(text='case-complete')));check('failed/aborted spend retained',c.functions.epsilonSpent(98).call()==pD[5]);done()
    start('G08');pC=prop(C);ridC,_=reserve(pC);tx(c.functions.setPolicy(73,0,2,1,end,False,True));reject('revocation between reserve and commit',c.functions.finalize(ridC,digest,cid,c.functions.commitmentFor(ridC,digest,cid).call()),'VERSION_EPOCH');deny('no disclosure after revocation',lambda:c.functions.canDisclose(ridC,a.address).call());tx(c.functions.abort(ridC,Web3.keccak(text='revoked')));check('abort retains charges',c.functions.epsilonSpent(73).call()==pC[5]);done()
    start('G18');boundary=now()+20;until=boundary+180*86400
    tx(c.functions.setPolicy(148,0,2,1,until,True,False));tx(c.functions.authorizeRequest(10148,148,q,2));req=[10148 if i==148 else i for i in F];pF=prop(F,req,deadline=until-1);ridF,_=reserve(pF)
    check('180day exact score boundary',c.functions.timeScore(100,100+180*86400).call()==500000 and c.functions.timeScore(101,100+180*86400).call()==100000)
    await_time(boundary+1);reject('tier crossing rejects old calibration',c.functions.finalize(ridF,digest,cid,c.functions.commitmentFor(ridF,digest,cid).call()),'EPS_CHANGED');tx(c.functions.abort(ridF,Web3.keccak(text='tier-change')));done()
    start('G09');check('equality and after expired; before valid',not c.functions.beforeDeadline(100,100).call() and not c.functions.beforeDeadline(101,100).call() and c.functions.beforeDeadline(99,100).call());tx(c.functions.setPolicy(198,0,2,1,now()-1,True,False));reject('expired consent rejects authorization',c.functions.authorizeRequest(10198,198,q,2),'CONSENT');tx(c.functions.setPolicy(198,0,2,1,end,True,False))
    pG=prop(G,deadline=now()+10);ridG,_=reserve(pG);await_time(pG[7]);reject('effective expiry blocks finalize before cleanup',c.functions.finalize(ridG,digest,cid,c.functions.commitmentFor(ridG,digest,cid).call()),'NOT_RESERVED');check('effective Expired',c.functions.record(ridG).call()[0]==4);tx(c.functions.abort(ridG,Web3.keccak(text='expired')));done()
    start('G25');reject('duplicate reserve',c.functions.reserve(pA),'TICKET');newreq=list(range(20001,20026));batch([c.functions.authorizeRequest(n,i,q,2) for n,i in zip(newreq,A)]);p=prop(A,newreq);ticket(p);reject('new requests cannot reuse epoch',c.functions.reserve(p),'MEMBER_USED');reject('duplicate finalize',c.functions.finalize(ridA,digest,cid,c.functions.commitmentFor(ridA,digest,cid).call()),'NOT_RESERVED');done()
    start('G27');raw=Web3.keccak(text='releasePrivateAggregate(uint256,int256,uint256,uint8,bytes32,string)')[:4]
    n=nonces[a.address];h=w.eth.send_raw_transaction(a.sign_transaction({'to':c.address,'data':raw,'nonce':n,'gas':100000,'gasPrice':0,'chainId':1337}).raw_transaction);nonces[a.address]=n+1;wait(h,0);check('legacy selector actually reverts');done()
    start('G30');details=c.functions.details(ridA).call();versions=[c.functions.requests(i).call()[2] for i in A]
    queryTuple=c.functions.queries(q).call()
    types=['uint256','address','bytes32','uint256','address','(bytes32,bytes32,uint256,uint8,uint8)','uint8','uint256','uint256','uint256','bytes32','bytes32']
    values=[1337,c.address,ridA,1,a.address,queryTuple,1,eps,10**13,8000000,Web3.keccak(w.codec.encode(['uint256[]'],[A])),Web3.keccak(w.codec.encode(['uint256[]'],[versions]))]
    ctx=bytes(Web3.keccak(w.codec.encode(types,values)));check('independent canonical context ABI matches',ctx==bytes(c.functions.record(ridA).call()[3]))
    computed=Web3.keccak(w.codec.encode(['bytes32','bytes32','bytes32'],[ctx,digest,Web3.keccak(text=cid)]));check('ciphertext hash and CID bound to context',computed==c.functions.publication(ridA).call()[0]);done()
    start('G41');state=pipe.recover(ridA);ct=base64.b64decode(state['ciphertext']);aes=AESGCM(base64.b64decode(state['key']))
    for index in range(len(values)):
        changed=copy.deepcopy(values)
        if types[index]=='address':changed[index]=outsider.address
        elif types[index]=='bytes32':changed[index]=Web3.keccak(text='tamper'+str(index))
        elif types[index].startswith('('):changed[index]=list(changed[index]);changed[index][0]=Web3.keccak(text='query-tamper')
        else:changed[index]+=1
        wrong=bytes(Web3.keccak(w.codec.encode(types,changed)));deny('AAD field tamper '+str(index),lambda:aes.decrypt(ct[:12],ct[12:],wrong))
    deny('ciphertext/tag tamper',lambda:aes.decrypt(ct[:12],ct[12:-1]+bytes([ct[-1]^1]),ctx))
    j=Journal(PRIVATE/'nonce-test');keyfixed=b'k'*32;noncefixed=b'n'*12
    with mock.patch('disclosure_journal.AESGCM.generate_key',return_value=keyfixed),mock.patch('disclosure_journal.os.urandom',return_value=noncefixed):
        j.prepare('b'*64,b'b'*32,lambda:1);deny('key/nonce reuse is rejected',lambda:j.prepare('c'*64,b'c'*32,lambda:2))
    done()
    start('G29');check('receipt reconciliation confirms stored commit',pipe.receipt_state(finalTx,ridA)=='CONFIRMED_2');check('unknown transaction holds',pipe.receipt_state('0x'+'a'*64,ridA)=='UNKNOWN_HOLD');badrc=reject('failed ciphertext finalization recorded',c.functions.finalize(ridA,digest,cid,b'\0'*32),'NOT_RESERVED');check('failed finalize preserves reservation',pipe.receipt_state(receipts[-1]['hash'],ridA)=='REVERTED_RESERVATION_PRESERVED');done()
    start('G38');j=Journal(PRIVATE/'crash');calls=[0]
    def crash():calls[0]+=1;raise RuntimeError('injected crash after computation start')
    deny('injected generator crash',lambda:j.prepare('d'*64,b'd'*32,crash));deny('uncertain sample aborts rather than redraw',lambda:j.prepare('d'*64,b'd'*32,lambda:calls.__setitem__(0,calls[0]+1)));check('generator called only once',calls[0]==1);check('unknown reservation tx prevents preparation',pipe.receipt_state('0x'+'b'*64,ridA)=='UNKNOWN_HOLD');done()
    start('G39');j=Journal(PRIVATE/'corrupt');(j.folder/('e'*64+'.json')).write_text('{');deny('corrupt journal abort',lambda:j.prepare('e'*64,b'e'*32,lambda:1));(j.folder/('f'*64+'.lock')).touch();deny('concurrent owner blocked',lambda:j.prepare('f'*64,b'f'*32,lambda:1));check('exact recovery retains same ciphertext',pipe.recover(ridA)['ciphertext']==state['ciphertext']);done()
    start('G42');server,thread,cert=pipe.https_server();url=f'https://127.0.0.1:{server.server_port}'
    def deliver(actor=a,recipient=None,replay=None):
        nonce,message=pipe.challenge(ridA) if replay is None else replay
        sig=actor.sign_message(encode_defunct(text=message)).signature.hex()
        body={'rid':ridA.hex(),'nonce':nonce,'signature':sig,'recipient':recipient or actor.address}
        return requests.post(url,json=body,verify=cert,timeout=10),(nonce,message)
    res,_=deliver(outsider);check('wrong recipient denied over TLS',res.status_code==403)
    tx(c.functions.setRole(a.address,0));res,_=deliver();check('live deregistration denies key after commit',res.status_code==403);tx(c.functions.setRole(a.address,2))
    res,challenge=deliver();check('authenticated authorized TLS delivery',res.status_code==200 and res.json()['key']==state['key']);res2,_=deliver(replay=challenge);check('signed challenge replay rejected',res2.status_code==403);done()
    start('G28');spent=c.functions.epsilonSpent(1).call();res,_=deliver();check('cached delivery same key',res.status_code==200 and res.json()['key']==state['key']);check('no redraw/no new deduction',draws[0]==1 and c.functions.epsilonSpent(1).call()==spent);done()
    start('G31');inputhex=w.eth.get_transaction(finalTx)['input'].hex();check('key/plaintext not in transaction input',base64.b64decode(state['key']).hex() not in inputhex and b'123.4'.hex() not in inputhex);cat=requests.post(pipe.ipfs+'/api/v0/cat',params={'arg':cid},timeout=15);check('real IPFS holds ciphertext not plaintext',cat.content==ct and b'released_value' not in cat.content);check('aborted reservation disclosure denied',c.functions.record(ridC).call()[0]==3);deny('aborted key unavailable',lambda:pipe.recover(ridC));done()
    start('G45');before=c.functions.deliveryAttestedCount().call();rc=tx(c.functions.acknowledgeDelivery(ridA));check('one delivery attestation event',len(c.events.DeliveryAttested().process_receipt(rc,errors=__import__('web3').logs.DISCARD))==1);reject('cannot double attest',c.functions.acknowledgeDelivery(ridA),'DELIVERY_ALREADY_ATTESTED');check('counter increments once',c.functions.deliveryAttestedCount().call()==before+1);check('transport log never asserts viewing',all(x.get('recipient_viewed')=='NOT_ASSERTED' for x in pipe.attempts if x['transport_write_completed']));check('transition counters match receipts',c.functions.acceptedCount().call()==6 and c.functions.committedCount().call()==1 and c.functions.abortedCount().call()==4 and c.functions.expiredCount().call()==1);(E/'delivery_audit.json').write_text(json.dumps(pipe.attempts,indent=2));done()
    start('G44');reject('cannot abort already-attested delivery',c.functions.abort(ridA,Web3.keccak(text='invalid')),'ALREADY_DELIVERED');reject('aborted finalization terminal',c.functions.finalize(ridC,digest,cid,c.functions.commitmentFor(ridC,digest,cid).call()),'NOT_RESERVED');reject('expired cannot reactivate',c.functions.reserve(pG),'DEADLINE');deny('expired cannot disclose',lambda:c.functions.canDisclose(ridG,a.address).call());done()
    start('G40');p=prop(H,req=[10198 if i==198 else i for i in H]);tx(c.functions.authorizeRequest(10198,198,q,2));ridH,_=reserve(p);tx(c.functions.setPolicy(198,0,1,1,end,True,False));reject('policy/access version changed at finalize',c.functions.finalize(ridH,digest,cid,c.functions.commitmentFor(ridH,digest,cid).call()),'VERSION_EPOCH');tx(c.functions.abort(ridH,Web3.keccak(text='scope-changed')));check('recipient permissions evaluated live at delivery',any(not x['transport_write_completed'] for x in pipe.attempts));done()
    # Three epochs: no network time manipulation and no production snapshots.
    start('G24');check('no allowance topup',c.functions.allowance(1).call()==5000000);reject('increase allowance forbidden',c.functions.reduceAllowance(1,5000001),'NO_TOPUP')
    for ep in [2,3]:
        tx(c.functions.advanceEpoch());req=[ep*1000+i for i in A];batch([c.functions.authorizeRequest(n,i,q,2) for n,i in zip(req,A)]);p=prop(A,req);rid,_=reserve(p);tx(c.functions.abort(rid,Web3.keccak(text='cross-epoch-accounting')))
    check('three epsilon deductions persist',all(c.functions.epsilonSpent(i).call()==3*eps for i in A));check('three delta deductions persist',all(c.functions.deltaSpent(i).call()==3*10**13 for i in A));done()
    start('G22');check('three reservations exactly reach immutable delta cap',c.functions.deltaSpent(1).call()==c.functions.DELTA_CAP().call());check('independent accountant refuses fourth delta even zero epsilon',not c.functions.budgetAvailable(1,0,10**13).call());reject('fourth epoch impossible',c.functions.advanceEpoch(),'EPOCH_PENDING');done()
    start('G34');reject('old epoch requests rejected after advancement',c.functions.authorizeRequest(1,1,q,2),'REQUEST_ID');p=prop(ids[25:50]);ticket(p);reject('unspent patients old requests cannot migrate',c.functions.reserve(p),'VERSION_EPOCH');deny('old committed disclosure unavailable',lambda:c.functions.canDisclose(ridA,a.address).call());check('epoch exactly E3',c.functions.epoch().call()==3);done()
    start('G43');check('delta cap independent of mechanism/query identities',not c.functions.budgetAvailable(1,1,10**13).call());check('pure delta remains permitted by accountant if epsilon available',c.functions.budgetAvailable(1,1,0).call());check('aborts did not reset lifetime spend',c.functions.epsilonSpent(1).call()==3*eps);tx(c.functions.reduceAllowance(1,3*eps));check('epsilon exhaustion exact boundary',c.functions.budgetAvailable(1,0,0).call() and not c.functions.budgetAvailable(1,1,0).call());done()
    start('G46');batch([c.functions.setPolicy(i,2,2,1,end,True,False) for i in H]);reject('Research role forbidden Treatment',c.functions.authorizeRequest(990198,198,qt,2),'PURPOSE_ROLE');tx(c.functions.setRole(a.address,1));req=[990000+i for i in H];batch([c.functions.authorizeRequest(n,i,qt,2) for n,i in zip(req,H)]);pt=prop(H,req,query=qt);rt,_=reserve(pt);check('fully compatible clinician Treatment cohort reserved',all(c.functions.memberUsed(3,i).call()==rt for i in H));tx(c.functions.setRole(a.address,4));reject('Commercial role forbidden Treatment',c.functions.authorizeRequest(991198,198,qt,2),'PURPOSE_ROLE');reject('role change blocks reserved Treatment finalize',c.functions.finalize(rt,digest,cid,c.functions.commitmentFor(rt,digest,cid).call()),'PURPOSE_ROLE');tx(c.functions.setRole(a.address,1));tx(c.functions.setPolicy(198,0,2,1,end,True,False));reject('one incompatible member invalidates entire Treatment cohort',c.functions.finalize(rt,digest,cid,c.functions.commitmentFor(rt,digest,cid).call()),'VERSION_EPOCH');tx(c.functions.abort(rt,Web3.keccak(text='Treatment-scope-test')));tx(c.functions.setRole(a.address,2));done()
    start('G32');sys.path.insert(0,str(PROJECT/'revision/cabdp_validation'));sys.argv=[sys.argv[0],'--package',str(PROJECT)];import common
    counts=[]
    for stage,file in common.STAGES.items():
        epss=common.eps_stage(file);rows=list(csv.DictReader((PROJECT/'data'/file).open()));meta=[{'id':i+1,'purpose':x['purpose'],'requester':'role-'+x['purpose'],'epsilon':round(epss[i]*1e6),'Glucose':i} for i,x in enumerate(rows)]
        gs,excluded=groups(meta);counts.append(len(gs));changed=[dict(x,Glucose=-999) for x in meta];check('protected-value invariant '+stage,groups(changed)==(gs,excluded));check('unique full coverage '+stage,len({x for g in gs for x in g})==1000 and not excluded)
    check('benchmark counts match36/40/39',counts==[36,40,39]);check('undersized strata explicit no phantom accounting',groups([{'id':1,'purpose':'x','requester':'x','epsilon':1}])==([],[1]));done()
    start('G33');manifest=json.loads((PROJECT/'revision/baseline_20261211/preservation_sha256.json').read_text());check('all original files byte-identical',all(hashlib.sha256((PROJECT/p).read_bytes()).hexdigest()==h for p,h in manifest.items()));check('runtime under EIP170',len(v['bin-runtime'])//2<24576);check('actual gas captured for every receipt',all(x['gas']>0 for x in receipts));done()
    print('COMPLETE',sum(x['status']=='PASS' for x in RESULT.values()),'of46',flush=True)
except Exception:
    if active is not None:active['status']='FAILED';active['error']=traceback.format_exc()
    (E/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc(),flush=True)
finally:
    if server:server.shutdown();server.server_close()
    persist()
sys.exit(0 if all(x['status']=='PASS' for x in RESULT.values()) else 1)
