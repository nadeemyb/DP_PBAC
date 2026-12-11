"""Controlled test-chain adapter: isolated18545 only; no reset/time manipulation."""
import hashlib,json,re,time
from pathlib import Path
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware

ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
class Chain:
    def __init__(self,evidence,compiled,kind='CABDPGroup',existing=None,prior_receipts=None):
        self.e=Path(evidence);self.e.mkdir(parents=True,exist_ok=False)
        self.w=Web3(Web3.HTTPProvider('http://127.0.0.1:18545',request_kwargs={'timeout':30}))
        self.w.middleware_onion.inject(ExtraDataToPOAMiddleware,layer=0)
        # Besu occasionally returns -32603 on read-only calls while importing a block.
        # Retry reads only; never retransmit a signed transaction implicitly.
        original=self.w.provider.make_request
        def read_retry(method,params):
            for attempt in range(4):
                response=original(method,params)
                if method!='eth_call' or response.get('error',{}).get('code')!=-32603:return response
                with (self.e/'rpc_read_retries.jsonl').open('a') as f:f.write(json.dumps({'method':method,'attempt':attempt+1,'response':response})+'\n')
                time.sleep(.25)
            return response
        self.w.provider.make_request=read_retry
        assert self.w.eth.chain_id==1337 and '25.10.0' in self.w.client_version
        assert len(self.w.provider.make_request('qbft_getValidatorsByBlockNumber',['latest'])['result'])==4
        key=re.search(r"DEFAULT_KEY=.*?'(0x[0-9a-f]{64})'",(PROJECT/'scripts/deploy_contract.py').read_text()).group(1)
        self.a=self.w.eth.account.from_key(key);self.nonces={};self.receipts=[];self.phase='setup'
        art=json.loads(Path(compiled).read_text(encoding='utf-8-sig'));self.v=next(v for k,v in art['contracts'].items() if k.endswith(':'+kind))
        assert len(self.v['bin-runtime'])//2<=24576
        if existing:
            self.c=self.w.eth.contract(address=existing,abi=self.v['abi'])
            self.receipts=list(prior_receipts or [])
            assert self.c.functions.controller().call()==self.a.address
        else:
            rc=self.tx(self.w.eth.contract(abi=self.v['abi'],bytecode='0x'+self.v['bin']).constructor())
            self.c=self.w.eth.contract(address=rc.contractAddress,abi=self.v['abi'])
        (self.e/'deployment.json').write_text(json.dumps({'contract':self.c.address,'transaction':self.receipts[-1],'client':self.w.client_version,'genesis':self.w.eth.get_block(0).hash.hex(),'runtime_sha256':hashlib.sha256(self.w.eth.get_code(self.c.address)).hexdigest(),'kind':kind,'runtime_bytes':len(self.v['bin-runtime'])//2},indent=2))
    def nonce(self,actor):
        if actor.address not in self.nonces:self.nonces[actor.address]=self.w.eth.get_transaction_count(actor.address,'pending')
        return self.nonces[actor.address]
    def submit(self,fn,actor=None,price=0,nonce=None):
        actor=actor or self.a;n=self.nonce(actor) if nonce is None else nonce
        gas=10000000 if getattr(fn,'fn_name','constructor') in ['reserve','constructor'] else 8000000
        tx=fn.build_transaction({'from':actor.address,'nonce':n,'chainId':1337,'gas':gas,'gasPrice':price})
        h=self.w.eth.send_raw_transaction(actor.sign_transaction(tx).raw_transaction)
        self.nonces[actor.address]=max(self.nonces.get(actor.address,0),n+1);return h
    def wait(self,h,status=1):
        rc=self.w.eth.wait_for_transaction_receipt(h,timeout=180)
        self.receipts.append({'hash':h.hex(),'block':rc.blockNumber,'status':rc.status,'gas':rc.gasUsed,'phase':self.phase})
        tmp=self.e/'receipts.tmp';tmp.write_text(json.dumps(self.receipts,indent=2));tmp.replace(self.e/'receipts.json')
        assert rc.status==status,(self.phase,self.receipts[-1],status)
        return rc
    def tx(self,fn,actor=None):return self.wait(self.submit(fn,actor))
    def batch(self,fns,actor=None):
        hs=[self.submit(f,actor) for f in fns];return [self.wait(h) for h in hs]
    def reject(self,fn,reason,actor=None):
        actor=actor or self.a
        try:fn.call({'from':actor.address});raise AssertionError('no rejection')
        except Exception as ex:assert reason in str(ex),(reason,str(ex))
        return self.wait(self.submit(fn,actor),0)
    def now(self):return self.w.eth.get_block('latest').timestamp
    def reserve(self,p):
        self.tx(self.c.functions.approveTicket(p));rid=bytes(self.c.functions.proposalId(p).call());rc=self.tx(self.c.functions.reserve(p));return rid,rc
    def finalize(self,rid,digest,cid):
        return self.tx(self.c.functions.finalize(rid,digest,cid,self.c.functions.commitmentFor(rid,digest,cid).call()))
