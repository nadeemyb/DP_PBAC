import unittest,tempfile,json,base64
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
from disclosure_journal import Journal,Aborted,authorized_key

class Recovery(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.j=Journal(self.temp.name);self.r='a'*64;self.ctx=b'x'*32
        self.calls=0
    def tearDown(self):self.temp.cleanup()
    def sample(self):self.calls+=1;return 123.4
    def test_cached_exact_ciphertext(self):
        a=self.j.prepare(self.r,self.ctx,self.sample);b=self.j.prepare(self.r,self.ctx,self.sample)
        self.assertEqual(a,b);self.assertEqual(self.calls,1)
    def test_crashed_sample_does_not_redraw(self):
        def crash():self.calls+=1;raise RuntimeError('crash')
        with self.assertRaises(RuntimeError):self.j.prepare(self.r,self.ctx,crash)
        with self.assertRaises(Aborted):self.j.prepare(self.r,self.ctx,self.sample)
        self.assertEqual(self.calls,1)
    def test_context_cannot_change(self):
        self.j.prepare(self.r,self.ctx,self.sample)
        with self.assertRaises(Aborted):self.j.prepare(self.r,b'y'*32,self.sample)
    def test_corrupt_journal_no_redraw(self):
        (Path(self.temp.name)/(self.r+'.json')).write_text('{')
        with self.assertRaises(Aborted):self.j.prepare(self.r,self.ctx,self.sample)
        self.assertEqual(self.calls,0)
    def test_concurrent_owner_fails_closed(self):
        (Path(self.temp.name)/(self.r+'.lock')).touch()
        with self.assertRaises(FileExistsError):self.j.prepare(self.r,self.ctx,self.sample)
        self.assertEqual(self.calls,0)
    def test_no_key_for_failed_commit(self):
        s=self.j.prepare(self.r,self.ctx,self.sample)
        with self.assertRaises(PermissionError):authorized_key(s,lambda:False)
    def test_authenticated_context_and_tamper(self):
        s=self.j.prepare(self.r,self.ctx,self.sample);key=authorized_key(s,lambda:True);ct=base64.b64decode(s['ciphertext'])
        self.assertEqual(json.loads(AESGCM(key).decrypt(ct[:12],ct[12:],self.ctx))['reservation'],self.r)
        with self.assertRaises(InvalidTag):AESGCM(key).decrypt(ct[:12],ct[12:],b'y'*32)
        with self.assertRaises(InvalidTag):AESGCM(key).decrypt(ct[:12],ct[12:-1]+bytes([ct[-1]^1]),self.ctx)

if __name__=='__main__':unittest.main(verbosity=2)
