"""Private local journal; never publish this directory or keys.

Conservative recovery: uncertain sample state burns the reservation. This helper
cannot enforce access against a malicious operator or retract a delivered key.
"""
import base64, hashlib, json, os
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class Aborted(RuntimeError): pass

class Journal:
    def __init__(self, folder):
        self.folder=Path(folder); self.folder.mkdir(parents=True,exist_ok=True)

    def _write(self,path,obj):
        temp=path.with_suffix('.tmp')
        with temp.open('x',encoding='utf-8') as f:
            json.dump(obj,f,sort_keys=True);f.flush();os.fsync(f.fileno())
        os.replace(temp,path)

    def prepare(self,rid,context,sample):
        if len(rid)!=64 or any(c not in '0123456789abcdef' for c in rid):raise ValueError('reservation id')
        if len(context)!=32:raise ValueError('context hash')
        lock=self.folder/(rid+'.lock');path=self.folder/(rid+'.json')
        # A stale lock is NOT silently removed. Manual reconciliation is required.
        fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        try:
            if path.exists():
                try:state=json.loads(path.read_text())
                except Exception as e:raise Aborted('corrupt journal; do not redraw') from e
                if state.get('status')!='PREPARED' or state.get('context')!=context.hex():
                    raise Aborted('uncertain/mismatched sample; do not redraw')
                ciphertext=base64.b64decode(state['ciphertext']);key=base64.b64decode(state['key'])
                AESGCM(key).decrypt(ciphertext[:12],ciphertext[12:],context)
                assert hashlib.sha256(ciphertext).hexdigest()==state['ciphertext_sha256']
                return state
            marker=self.folder/(rid+'.sample_once')
            try:
                mf=os.open(marker,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            except FileExistsError as e:raise Aborted('sample marker exists but journal lost; no redraw') from e
            try:os.write(mf,context);os.fsync(mf)
            finally:os.close(mf)
            self._write(path,{'status':'COMPUTATION_STARTED','context':context.hex()})
            value=sample()
            payload=json.dumps({'reservation':rid,'context':context.hex(),'value':value},sort_keys=True,separators=(',',':'),allow_nan=False).encode()
            key=AESGCM.generate_key(bit_length=256);nonce=os.urandom(12)
            fingerprint=hashlib.sha256(key+nonce).hexdigest()
            noncefd=os.open(self.folder/(fingerprint+'.nonce'),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            os.close(noncefd)
            ciphertext=nonce+AESGCM(key).encrypt(nonce,payload,context)
            state={'status':'PREPARED','context':context.hex(),'ciphertext':base64.b64encode(ciphertext).decode(),'key':base64.b64encode(key).decode(),'ciphertext_sha256':hashlib.sha256(ciphertext).hexdigest()}
            self._write(path,state);return state
        finally:
            os.close(fd);lock.unlink()

def authorized_key(state,check_commit_and_live_permissions):
    # The caller must check bound network, reservation, receipt, storage,
    # ciphertext identity and authenticated recipient; transport is external.
    if state.get('status')!='PREPARED' or not check_commit_and_live_permissions():
        raise PermissionError('withhold key')
    return base64.b64decode(state['key'])
