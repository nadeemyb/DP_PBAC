"""Focused missing requirements; immutable earlier runs remain linked evidence."""
import base64,copy,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
from unittest import mock
import requests
from web3 import Web3
from eth_account.messages import encode_defunct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from chain_tools import Chain,ROOT,PROJECT
from integration import Pipeline

BASE=ROOT/'evidence/remaining15_20261211';RUN=os.environ.get('CABDP_FOCUSED_RUN','focused');OUT=BASE/RUN;OUT.mkdir(exist_ok=False)
PRIVATE=ROOT/'private'/('partial15_'+RUN);PRIVATE.mkdir(exist_ok=False)
ids=[5,8,22,25,29,30,31,36,37,38,39,40,41,42,43]
results={f'G{i:02}':{'status':'NOT RUN','assertions':[]} for i in ids};active=None
def persist():
    temp=OUT/'results.tmp';temp.write_text(json.dumps(results,indent=2));temp.replace(OUT/'results.json')
def start(i):
    global active
    active=f'G{i:02}';h.phase=active;print('START',active,flush=True)
def ok(label,condition=True):
    assert condition,(active,label);results[active]['assertions'].append(label)
def done():results[active]['status']='PASS';persist();print('PASS',active,flush=True)
def denied(label,fn):
    try:fn()
    except Exception:ok(label);return
    raise AssertionError((active,label,'unexpected success'))
server=None;h=None
try:
    h=Chain(OUT/'production',BASE/'compiled.json');c=h.c;w=h.w;a=h.a;b=w.eth.account.create()
    # Separate researcher actor, test-only funded on isolated chain.
    n=h.nonce(a);tx={'to':b.address,'value':10**18,'nonce':n,'gas':21000,'gasPrice':0,'chainId':1337}
    hh=w.eth.send_raw_transaction(a.sign_transaction(tx).raw_transaction);h.nonces[a.address]=n+1;h.wait(hh)
    h.tx(c.functions.setRole(a.address,2));h.tx(c.functions.setRole(b.address,2))
    q=Web3.keccak(text='focused Glucose query');definition=Web3.keccak(text='Glucose attribute,bounded mean,0..200');dataset=Web3.keccak(text='focused synthetic dataset')
    h.tx(c.functions.registerQuery(q,definition,dataset,200000000,0,1))
    end=h.now()+400*86400;allids=list(range(1,176))
    h.batch([c.functions.registerPatient(i,a.address) for i in allids]);h.batch([c.functions.setPolicy(i,0,2,1,end,True,False) for i in allids]);h.batch([c.functions.authorizeRequest(i,i,q,2) for i in allids])
    A=list(range(1,26));B=list(range(26,51));C=list(range(51,76));D=list(range(76,101));E=list(range(101,126));F=list(range(126,151));G=list(range(151,176))
    def prop(members,req=None,requester=a.address,query=q,mech=1,deadline=None):
        return (query,requester,members,req or members,mech,min(c.functions.epsilon(i).call() for i in members),10**13 if mech==1 else 0,deadline or end-1)
    def pipe(folder):
        p=Pipeline(c,folder,begin=lambda rid:h.tx(c.functions.beginComputation(rid)));p.bind_query(q,c.functions.queries(q).call());return p
    def request(fn,actor=a):
        nonce,msg=pA.challenge(ridA);sig=actor.sign_message(encode_defunct(text=msg)).signature.hex()
        return requests.post(url,json={'rid':ridA.hex(),'nonce':nonce,'signature':sig,'recipient':actor.address},verify=cert,timeout=10)
    start(5);pA=pipe(PRIVATE/'A');expected=list(c.functions.queries(q).call())
    for i in range(5):
        wrong=copy.deepcopy(expected);wrong[i]=Web3.keccak(text='wrong'+str(i)) if i<2 else wrong[i]+1
        denied('reject query descriptor field '+str(i),lambda wrong=wrong:pA.bind_query(q,wrong))
    ok('correct definition/dataset/scope remains bound',pA.expected_queries[bytes(q).hex()]==expected);done()
    p=prop(A);ridA,rc=h.reserve(p);draws=[0]
    def sample():draws[0]+=1;return {'released_value':42.25,'mechanism':'Gaussian'}
    cid,digest=pA.prepare_confirmed(rc.transactionHash,ridA,sample)
    server,thread,cert=pA.https_server();url=f'https://127.0.0.1:{server.server_port}'
    start(36);h.tx(c.functions.controls(False,2,1));pb=prop(B);h.tx(c.functions.approveTicket(pb));h.reject(c.functions.reserve(pb),'PENDING_CAP')
    ok('requester cap isolated:global capacity still free',c.functions.pending().call()==1 and c.functions.maxPending().call()==2)
    reqC=[10000+i for i in C];h.batch([c.functions.authorizeRequest(n,i,q,2) for n,i in zip(reqC,C)],b);pc=prop(C,reqC,b.address)
    h.tx(c.functions.controls(False,1,1));h.tx(c.functions.approveTicket(pc));h.reject(c.functions.reserve(pc),'PENDING_CAP');ok('global cap isolated:other requester pending zero',c.functions.pendingByRequester(b.address).call()==0)
    h.tx(c.functions.controls(False,8,2));done()
    start(30);claim=c.functions.commitmentFor(ridA,digest,cid).call()
    for label,di,ci in [('hash',bytes([digest[0]^1])+digest[1:],cid),('CID',digest,cid+'x')]:
        h.reject(c.functions.finalize(ridA,di,ci,claim),'PUBLICATION_BINDING');ok('contract rejects substituted '+label)
    h.reject(c.functions.finalize(ridA,digest,cid,b'\0'*32),'PUBLICATION_BINDING');ok('context commitment substitution rejected')
    # Keep Reserved here for precommit-denial checks; return to G30 after commit.
    start(31);resp=request(None);ok('prepared ciphertext does not authorize key',resp.status_code==403)
    ok('failed first finalize leaves reservation charged but uncommitted',c.functions.record(ridA).call()[0]==1 and c.functions.epsilonSpent(1).call()==p[5])
    ok('no new sample after failed commits',draws[0]==1);done()
    start(42);resp=request(None,b);ok('wrong signed recipient denied before commit',resp.status_code==403);resp=request(None);ok('right signed recipient denied before commit',resp.status_code==403);ok('zero completed key transports before commitment',not any(x['transport_write_completed'] for x in pA.attempts));done()
    h.finalize(ridA,digest,cid);state=pA.recover(ridA);ct=base64.b64decode(state['ciphertext'])
    start(30)
    malicious=requests.post(pA.ipfs+'/api/v0/add',files={'file':('substitution.enc',b'unrelated ciphertext')},timeout=20);malicious.raise_for_status();badcid=malicious.json()['Hash'];realpost=requests.post
    def redirect(url,**kwargs):
        if url.endswith('/api/v0/cat'):kwargs['params']={'arg':badcid}
        return realpost(url,**kwargs)
    with mock.patch('integration.requests.post',side_effect=redirect):denied('engine rejects CID-content substitution',lambda:pA.recover(ridA))
    ok('exact original CID still recoverable',pA.recover(ridA)['ciphertext']==state['ciphertext']);done()
    start(41)
    versions=[c.functions.requests(i).call()[2] for i in A]
    types=['uint256','address','bytes32','uint256','address','(bytes32,bytes32,uint256,uint8,uint8)','uint8','uint256','uint256','uint256','bytes32','bytes32']
    values=[1337,c.address,ridA,1,a.address,expected,1,p[5],10**13,8000000,Web3.keccak(w.codec.encode(['uint256[]'],[A])),Web3.keccak(w.codec.encode(['uint256[]'],[versions]))]
    aes=AESGCM(base64.b64decode(state['key']))
    for i,label in enumerate(['attribute/definition','dataset','range','purpose','access scope']):
        variant=copy.deepcopy(values);variant[5][i]=Web3.keccak(text='bad'+label) if i<2 else variant[5][i]+1
        aad=bytes(Web3.keccak(w.codec.encode(types,variant)))
        denied('separate nested AAD tamper '+label,lambda aad=aad:aes.decrypt(ct[:12],ct[12:],aad))
    ok('original authenticated context decrypts',json.loads(aes.decrypt(ct[:12],ct[12:],bytes(c.functions.record(ridA).call()[3])))['value']['released_value']==42.25);done()
    start(8);ok('permissions valid before revocation',c.functions.canDisclose(ridA,a.address).call());h.tx(c.functions.setPolicy(1,0,2,1,end,False,True));resp=request(None);ok('postcommit consent revocation prevents HTTPS key disclosure',resp.status_code==403)
    h.tx(c.functions.setPolicy(1,0,2,1,end,True,False));resp=request(None);ok('off-on version cannot revive old disclosure',resp.status_code==403);done()
    server.shutdown();server.server_close();server=None
    start(37);before=c.functions.epsilonSpent(1).call();reason=Web3.keccak(text='revoked-before-disclosure');rc=h.tx(c.functions.abort(ridA,reason))
    from web3.logs import DISCARD
    ev=c.events.Transition().process_receipt(rc,errors=DISCARD)[0]['args'];ok('abandonment actor/reason/status recorded',ev['actor']==a.address and bytes(ev['reason'])==bytes(reason) and ev['current']==3)
    ok('capacity freed but epoch lock and spend retained',c.functions.pending().call()==0 and c.functions.epsilonSpent(1).call()==before and c.functions.memberUsed(1,1).call()==ridA)
    ridC=bytes(c.functions.proposalId(pc).call());h.tx(c.functions.reserve(pc));rc=h.tx(c.functions.abort(ridC,Web3.keccak(text='requester-abandon')),b)
    ev=c.events.Transition().process_receipt(rc,errors=DISCARD)[0]['args'];ok('bound requester can abandon with auditable actor',ev['actor']==b.address and c.functions.pendingByRequester(b.address).call()==0);done()
    start(25)
    qa=Web3.keccak(text='alternate query');h.tx(c.functions.registerQuery(qa,Web3.keccak(text='alternate definition'),dataset,200000000,0,1))
    for i,(who,query,mech) in enumerate([(a,q,0),(b,q,1),(a,qa,2)]):
        req=[20000+i*100+x for x in A];h.batch([c.functions.authorizeRequest(n,x,query,2) for n,x in zip(req,A)],who)
        proposal=prop(A,req,who.address,query,mech);h.tx(c.functions.approveTicket(proposal));h.reject(c.functions.reserve(proposal),'MEMBER_USED');ok('replay blocked via requester/query/mechanism variant '+str(i))
    done()
    start(29);pd=prop(D);h.tx(c.functions.approveTicket(pd));ridD=bytes(c.functions.proposalId(pd).call());oldblock=w.eth.block_number;limit=time.monotonic()+10
    while w.eth.block_number==oldblock and time.monotonic()<limit:time.sleep(.05)
    nonce=h.nonce(a);first=h.submit(c.functions.reserve(pd),price=1,nonce=nonce);replacement=h.submit(c.functions.reserve(pd),price=2,nonce=nonce);rc=h.wait(replacement)
    pD=pipe(PRIVATE/'D');calls=[0]
    def sampleD():calls[0]+=1;return {'released_value':25}
    with mock.patch.object(w.eth,'get_transaction_receipt',side_effect=requests.Timeout('injected client receipt timeout')):
        denied('known on-chain reservation held under uncertain receipt',lambda:pD.prepare_confirmed(replacement,ridD,sampleD))
    ok('no computation/no sample while receipt uncertain',calls[0]==0 and not c.functions.computationState(ridD).call())
    ok('replacement reconciles to same reservation',pD.receipt_state(replacement,ridD)=='CONFIRMED_1')
    ok('replaced hash cannot prove another reservation',pD.receipt_state(first,ridD)=='UNKNOWN_HOLD')
    (OUT/'replacement.json').write_text(json.dumps({'nonce':nonce,'original':first.hex(),'replacement':replacement.hex(),'reservation':ridD.hex(),'replacement_receipt':h.receipts[-1]},indent=2));done()
    start(38)
    with mock.patch('integration.requests.post',side_effect=requests.Timeout('injected upload failure after durable sample')):
        denied('upload crash after sample persistence',lambda:pD.prepare_confirmed(replacement,ridD,sampleD))
    ok('one sample durably written before failed upload',calls[0]==1)
    pD2=pipe(PRIVATE/'D');cidD,digestD=pD2.prepare_confirmed(replacement,ridD,sampleD)
    ok('new engine reuses exact sample/ciphertext without redraw',calls[0]==1 and digestD.hex()==json.loads((PRIVATE/'D'/(ridD.hex()+'.json')).read_text())['ciphertext_sha256'])
    # Actual subprocess crash after sample generation, before final journal persistence.
    pe=prop(E);ridE,_=h.reserve(pe);h.tx(c.functions.beginComputation(ridE));folder=PRIVATE/'crashedE';context=bytes(c.functions.record(ridE).call()[3])
    child="import sys,os,json;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from disclosure_journal import Journal;j=Journal(sys.argv[2]);deftext='';\n"+"def crash():\n p=j.folder/'generated';f=p.open('w');f.write('sample generated');f.flush();os.fsync(f.fileno());os._exit(74)\nj.prepare(sys.argv[3],bytes.fromhex(sys.argv[4]),crash)"
    proc=subprocess.run([sys.executable,'-B','-c',child,str(ROOT/'tests'),str(folder),ridE.hex(),context.hex()],capture_output=True)
    ok('actual process exits at generated-before-persist checkpoint',proc.returncode==74 and (folder/'generated').exists())
    zero=[0]
    def never():zero[0]+=1;return 9
    restarted=pipe(folder);denied('stale process journal cannot regenerate',lambda:restarted.prepare(ridE,never))
    entirelyLost=pipe(PRIVATE/'entirely_lost_E');denied('chain computation marker blocks redraw after entire journal loss',lambda:entirelyLost.prepare(ridE,never));ok('no redraw after process/storage loss',zero[0]==0);h.tx(c.functions.abort(ridE,Web3.keccak(text='crash')))
    for cohort,label,after in [(F,'before-marker-receipt',False),(G,'after-marker-receipt',True)]:
        proposal=prop(cohort);rid,_=h.reserve(proposal)
        def interrupted(rid,after=after):
            if after:h.tx(c.functions.beginComputation(rid))
            raise requests.Timeout('injected receipt loss')
        pFail=Pipeline(c,PRIVATE/label,begin=interrupted);pFail.bind_query(q,expected)
        denied(label,lambda:pFail.prepare(rid,never));pRestart=pipe(PRIVATE/label);denied('restart '+label,lambda:pRestart.prepare(rid,never));ok('no draw '+label,zero[0]==0);h.tx(c.functions.abort(rid,Web3.keccak(text=label)))
    done()
    start(39);prepared=json.loads((PRIVATE/'D'/(ridD.hex()+'.json')).read_text())
    for label,content in [('missing-key',{k:v for k,v in prepared.items() if k!='key'}),('partial-json','{'),('started-only',{'status':'COMPUTATION_STARTED','context':prepared['context']})]:
        folder=PRIVATE/label;folder.mkdir();path=folder/(ridD.hex()+'.json');path.write_text(content if isinstance(content,str) else json.dumps(content))
        denied(label,lambda folder=folder:pipe(folder).prepare(ridD,never))
    folder=PRIVATE/'partial-temp';folder.mkdir();(folder/(ridD.hex()+'.tmp')).write_text('{');denied('partial write without complete journal',lambda:pipe(folder).prepare(ridD,never));ok('missing keys/partial writes never regenerated sample',zero[0]==0);done()
    start(40);h.batch([c.functions.setPolicy(i,0,1+(i%3),1,end,True,False) for i in B]);req=[40000+i for i in B];h.batch([c.functions.authorizeRequest(n,i,q,1+(i%3)) for n,i in zip(req,B)])
    high=Web3.keccak(text='full-only query');h.tx(c.functions.registerQuery(high,definition,dataset,200000000,0,3))
    minor=next(i for i in B if 1+(i%3)==1);h.reject(c.functions.authorizeRequest(999000,minor,high,1),'ACCESS');ok('Minor member rejected for Full query before group computation')
    pbMix=prop(B,req,mech=0);ridB,_=h.reserve(pbMix);ok('compatible mixed scopes reserved with exact minimum',all(c.functions.epsilonSpent(i).call()==pbMix[5] for i in B));h.tx(c.functions.abort(ridB,Web3.keccak(text='mixed-scope-complete')));h.tx(c.functions.abort(ridD,Web3.keccak(text='prepared-not-published')));done()
    start(43);expectedEps=pbMix[5]
    for ep,mech in [(2,1),(3,2)]:
        h.tx(c.functions.advanceEpoch());req=[ep*100000+i for i in B];h.batch([c.functions.authorizeRequest(n,i,q,1+(i%3)) for n,i in zip(req,B)]);p=prop(B,req,mech=mech);rid,_=h.reserve(p);expectedEps+=p[5];h.tx(c.functions.abort(rid,Web3.keccak(text='mixed-mechanism')))
    ok('Laplace/Gaussian/Exponential epsilon sums for every member',all(c.functions.epsilonSpent(i).call()==expectedEps for i in B));ok('only Gaussian contributes delta across mechanisms/epochs',all(c.functions.deltaSpent(i).call()==10**13 for i in B));done()
    start(22)
    t=Chain(OUT/'cap_fixture',BASE/'harness_compiled.json','CABDPBudgetHarness');tc=t.c;ta=t.a;t.tx(tc.functions.setRole(ta.address,2));t.tx(tc.functions.registerQuery(q,definition,dataset,200000000,0,1));t.batch([tc.functions.registerPatient(i,ta.address) for i in A]);t.batch([tc.functions.setPolicy(i,0,2,1,end,True,False) for i in A]);t.batch([tc.functions.authorizeRequest(i,i,q,2) for i in A]);e=tc.functions.epsilon(1).call()
    t.batch([tc.functions.seedPriorSpend(i,3*e,3*10**13) for i in A]);p=(q,ta.address,A,A,1,e,10**13,end-1);t.tx(tc.functions.approveTicket(p));t.reject(tc.functions.reserve(p),'BUDGET')
    ok('fourth Gaussian reserve reaches budget guard with no epoch/member barrier',tc.functions.epoch().call()==1 and tc.functions.memberUsed(1,1).call()==b'\0'*32)
    ok('delta rejection atomic for every member',all(tc.functions.deltaSpent(i).call()==3*10**13 and tc.functions.epsilonSpent(i).call()==3*e for i in A))
    ok('test-only seeding API absent from production',not any(x.get('name')=='seedPriorSpend' for x in h.v['abi']));done()
except Exception:
    if active:results[active]['status']='FAIL';results[active]['error']=traceback.format_exc()
    (OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc(),flush=True)
finally:
    if server:server.shutdown();server.server_close()
    persist()
sys.exit(0 if all(x['status']=='PASS' for x in results.values()) else 1)
