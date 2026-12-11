"""Local HTTPS signed-challenge disclosure adapter for controlled experiments.

Keys stay in a private journal, never evidence or IPFS. Delivery is an observed
completed HTTP write, not proof of human viewing. Revocation/delivery races and
malicious trusted operator behavior remain out of scope of contract proof.
"""
import base64,datetime,hashlib,http.server,ipaddress,json,os,secrets,ssl,threading
from pathlib import Path
import requests
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.x509.oid import NameOID
from eth_account import Account
from eth_account.messages import encode_defunct
from disclosure_journal import Journal,Aborted

class Pipeline:
    def __init__(self,contract,folder,ipfs='http://127.0.0.1:15001',begin=None):
        self.c=contract;self.folder=Path(folder);self.journal=Journal(folder);self.ipfs=ipfs
        self.cache={};self.attempts=[];self.lock=threading.Lock();self.challenges={}
        self.begin=begin;self.expected_queries={}
    def bind_query(self,query,expected):
        if list(self.c.functions.queries(query).call())!=list(expected):raise PermissionError('query attribute/dataset/scope mismatch')
        self.expected_queries[bytes(query).hex()]=list(expected)
    def scope(self,rid):
        query=self.c.functions.details(rid).call()[2]
        expected=self.expected_queries.get(bytes(query).hex())
        if expected is None or list(self.c.functions.queries(query).call())!=expected:raise PermissionError('unbound query')
    def audit(self,event):
        self.attempts.append(event)
        with (self.folder/'delivery_audit.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps(event,sort_keys=True)+'\n');f.flush();os.fsync(f.fileno())
    def prepare(self,rid,sample):
        rec=self.c.functions.record(rid).call()
        if rec[0]!=1:raise PermissionError('not a live reservation')
        self.scope(rid)
        started=self.c.functions.computationState(rid).call()
        journal=self.folder/(rid.hex()+'.json')
        intent=self.folder/(rid.hex()+'.begin_intent')
        if not started:
            if self.begin is None or intent.exists():raise Aborted('begin receipt unknown; hold rather than retry')
            fd=os.open(intent,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            try:os.write(fd,bytes(rec[3]));os.fsync(fd)
            finally:os.close(fd)
            self.begin(rid)
            if not self.c.functions.computationState(rid).call():raise Aborted('computation receipt not confirmed')
        elif not journal.exists():raise Aborted('chain computation started but local journal lost')
        state=self.journal.prepare(rid.hex(),bytes(rec[3]),sample)
        ciphertext=base64.b64decode(state['ciphertext'])
        response=requests.post(self.ipfs+'/api/v0/add',files={'file':('release.enc',ciphertext)},timeout=30)
        response.raise_for_status();cid=response.json()['Hash']
        cat=requests.post(self.ipfs+'/api/v0/cat',params={'arg':cid},timeout=30);cat.raise_for_status()
        if cat.content!=ciphertext:raise ValueError('IPFS mismatch')
        digest=hashlib.sha256(ciphertext).digest()
        self.cache[rid.hex()]=(state,cid,digest)
        return cid,digest
    def prepare_confirmed(self,txhash,rid,sample):
        if self.receipt_state(txhash,rid)!='CONFIRMED_1':raise Aborted('reservation receipt uncertain; hold')
        receipt=self.c.w3.eth.get_transaction_receipt(txhash)
        from web3.logs import DISCARD
        events=self.c.events.Transition().process_receipt(receipt,errors=DISCARD)
        if not any(bytes(x['args']['id'])==rid and x['args']['previous']==0 and x['args']['current']==1 for x in events):
            raise Aborted('receipt does not prove this reservation')
        return self.prepare(rid,sample)
    def recover(self,rid):
        rec=self.c.functions.record(rid).call()
        if rec[0]!=2:raise PermissionError('not a committed live release')
        self.scope(rid)
        state=self.journal.prepare(rid.hex(),bytes(rec[3]),lambda:(_ for _ in ()).throw(Aborted('no regeneration')))
        ciphertext=base64.b64decode(state['ciphertext'])
        if hashlib.sha256(ciphertext).digest()!=bytes(rec[4]):raise ValueError('chain hash mismatch')
        expected=bytes(self.c.functions.commitmentFor(rid,rec[4],rec[5]).call())
        if expected!=bytes(self.c.functions.publication(rid).call()[0]):raise ValueError('publication commitment mismatch')
        cat=requests.post(self.ipfs+'/api/v0/cat',params={'arg':rec[5]},timeout=30);cat.raise_for_status()
        if cat.content!=ciphertext:raise ValueError('CID content mismatch')
        return state
    def challenge(self,rid):
        nonce=secrets.token_hex(32)
        message=f'CABDP disclosure|{self.c.w3.eth.chain_id}|{self.c.address}|{rid.hex()}|{nonce}'
        self.challenges[nonce]=(message,rid.hex())
        return nonce,message
    def disclose(self,rid,nonce,signature,recipient):
        with self.lock:
            entry=self.challenges.pop(nonce,None)
            if not entry or entry[1]!=rid.hex():raise PermissionError('challenge')
            signer=Account.recover_message(encode_defunct(text=entry[0]),signature=signature)
            if signer.lower()!=recipient.lower():raise PermissionError('signature')
            self.c.functions.canDisclose(rid,recipient).call()
            state=self.recover(rid)
            # Recheck after IPFS/journal I/O, immediately before returning key.
            self.c.functions.canDisclose(rid,recipient).call()
            return state['key']
    def receipt_state(self,txhash,rid):
        try:receipt=self.c.w3.eth.get_transaction_receipt(txhash)
        except Exception:return 'UNKNOWN_HOLD'
        rec=self.c.functions.record(rid).call()
        if receipt.status==0:return 'REVERTED_RESERVATION_PRESERVED' if rec[0] else 'REVERTED_NO_RESERVATION'
        return 'CONFIRMED_'+str(rec[0])
    def https_server(self):
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'CABDP local integration')])
        now=datetime.datetime.now(datetime.timezone.utc)
        cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(minutes=1)).not_valid_after(now+datetime.timedelta(days=1)).add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]),False).sign(key,hashes.SHA256())
        certpath=self.folder/'server.crt';keypath=self.folder/'server.key'
        certpath.write_bytes(cert.public_bytes(serialization.Encoding.PEM));keypath.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        owner=self
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                try:
                    data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                    rid=bytes.fromhex(data['rid']);k=owner.disclose(rid,data['nonce'],data['signature'],data['recipient'])
                    body=json.dumps({'key':k}).encode();self.send_response(200);self.end_headers();self.wfile.write(body)
                    owner.audit({'reservation':rid.hex(),'transport_write_completed':True,'recipient_viewed':'NOT_ASSERTED'})
                except Exception:
                    self.send_response(403);self.end_headers();owner.audit({'transport_write_completed':False})
        server=http.server.HTTPServer(('127.0.0.1',0),Handler)
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(certpath,keypath)
        server.socket=ctx.wrap_socket(server.socket,server_side=True)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        return server,thread,str(certpath)
