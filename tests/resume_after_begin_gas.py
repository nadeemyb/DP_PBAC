"""Explicit checkpoint continuation after failed beginComputation gas limit.

Reuses the accepted reservation; does not repeat setup, charge, or sample.
No assertions in G01 or later cases are skipped. Keeps old run untouched.
"""
import ast,os,shutil,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
old=root/'evidence/remaining15_20261211'
out=root/'evidence/remaining15_resume_20261211';out.mkdir(exist_ok=False)
shutil.copy2(old/'compiled.json',out/'compiled.json')
os.environ['CABDP_ACCEPTANCE_RUN']='remaining15_resume_20261211'
path=root/'tests/acceptance46.py';tree=ast.parse(path.read_text())
main=next(n for n in tree.body if isinstance(n,ast.Try))
def starts(n):
    return isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='start' and n.value.args and isinstance(n.value.args[0],ast.Constant) and n.value.args[0].value=='G01'
idx=next(i for i,n in enumerate(main.body) if starts(n))
restore='''
old=ROOT/'evidence/remaining15_20261211'
prior=json.loads((old/'acceptance_results.json').read_text())
assert prior['cases']['G01']['status']=='FAILED'
assert all(v['status'] in ['PASS','NOT RUN','FAILED'] for v in prior['cases'].values())
c=w.eth.contract(address=prior['contract'],abi=abi)
receipts=json.loads((old/'receipts.json').read_text())
assert receipts[-1]['status']==0 and receipts[-1]['gas']==1000000
reserve_hash=next(r['hash'] for r in reversed(receipts) if r['case']=='G01' and r['status']==1)
RESULT=prior['cases'];RESULT['G01']={'status':'NOT RUN','assertions':[],'receipts':[]}
q=Web3.keccak(text='glucose-purpose-research');qt=Web3.keccak(text='glucose-purpose-treatment')
definition=Web3.keccak(text='Glucose bounded mean [0,200], replacement adjacency, aggregate-only')
dataset=Web3.keccak(text='acceptance synthetic fixture; no patient data')
ids=list(range(1,248));end=c.functions.policies(1).call()[2]
A=ids[:25];B=ids[25:72];C=ids[72:97];D=ids[97:122];F=ids[147:172];G=ids[172:197];H=ids[197:222];J=ids[222:247]
def prop(members=A,req=None,query=q,requester=a.address,mech=1,eps=None,delta=None,deadline=None):
    return (query,requester,members,req or members,mech,min(c.functions.epsilon(i).call() for i in members) if eps is None and members else eps or 0,10**13 if delta is None and mech==1 else delta or 0,deadline or end-100)
pA=prop();eps=pA[5];rid=bytes(c.functions.proposalId(pA).call())
assert c.functions.record(rid).call()[0]==1 and not c.functions.computationState(rid).call()
source=ROOT/'private/remaining15_20261211/release'
assert not (source/(rid.hex()+'.json')).exists() and not (source/(rid.hex()+'.sample_once')).exists()
import shutil
shutil.copytree(source,PRIVATE/'release')
intent=PRIVATE/'release'/(rid.hex()+'.begin_intent')
assert intent.exists()
intent.rename(PRIVATE/'release'/(rid.hex()+'.reconciled_failed_begin_intent'))
(E/'continuation.json').write_text(json.dumps({'parent':'remaining15_20261211','failed_begin_tx':receipts[-1]['hash'],'accepted_reserve_tx':reserve_hash,'computation_started_on_chain':False,'sample_journal_existed':False,'action':'Retry only known reverted computation marker, never reservation/sample; preserve original intent and evidence'},indent=2))
'''
tail=main.body[idx:]
for i,n in enumerate(tail):
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='rcReserve' for t in n.targets):
        tail[i]=ast.parse('rcReserve=w.eth.get_transaction_receipt(reserve_hash)').body[0]
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='reserveTx' for t in n.targets):
        tail[i]=ast.parse('reserveTx=reserve_hash').body[0]
main.body=ast.parse(restore).body+tail
ast.fix_missing_locations(tree)
(out/'resume_driver_snapshot.py').write_bytes(Path(__file__).read_bytes())
exec(compile(tree,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
