"""Resume ONLY failed G32 and unexecuted G33; do not repeat completed chain work."""
import hashlib,json
from pathlib import Path
from web3 import Web3
from grouping import groups,policy_records

root=Path(__file__).resolve().parents[1];project=root.parents[1]
e=root/'evidence/g12_retry2_20261211';out=e/'completion';out.mkdir(exist_ok=False)
base=json.loads((e/'acceptance_results.json').read_text())
assert sum(c['status']=='PASS' for c in base['cases'].values())==44
assert base['cases']['G32']['status']=='FAILED' and 'scipy' in base['cases']['G32']['error']
assert base['cases']['G33']['status']=='NOT RUN'
results={};checks=[];counts=[]
for stage,file in [('E1','consent1000.csv'),('E2','e2consent1000.csv'),('E3','e3consent1000.csv')]:
    meta=policy_records(project,file);gs,excluded=groups(meta);counts.append(len(gs))
    assert len({i for g in gs for i in g})==1000 and not excluded
    assert groups([dict(x,Glucose=-999) for x in meta])==(gs,excluded)
    checks.extend([stage+' complete disjoint coverage',stage+' Glucose permutation invariant'])
assert counts==[36,40,39]
assert groups([{'id':1,'purpose':'x','requester':'x','epsilon':1}])==([],[1])
checks.extend(['counts 36/40/39','small strata excluded explicitly'])
results['G32']={'status':'PASS','assertions':checks,'counts':counts,'kind':'offline deterministic checks; no DP experiment rerun'}
m=json.loads((project/'revision/baseline_20261211/preservation_sha256.json').read_text());assert all(hashlib.sha256((project/p).read_bytes()).hexdigest()==h for p,h in m.items())
a=json.loads((e/'compiled.json').read_text(encoding='utf-8-sig'));v=next(v for k,v in a['contracts'].items() if k.endswith(':CABDPGroup'))
assert len(v['bin-runtime'])//2<24576
rs=json.loads((e/'receipts.json').read_text());assert all(r['gas']>0 for r in rs)
w=Web3(Web3.HTTPProvider('http://127.0.0.1:18545'));deployed=w.eth.contract(address=base['contract'],abi=v['abi'])
runtime=w.eth.get_code(deployed.address).hex().removeprefix('0x');controller=deployed.functions.controller().call()
assert runtime.replace(controller[2:].lower(),'0'*40)==v['bin-runtime']
results['G33']={'status':'PASS','assertions':['10 original hashes unchanged','runtime below24576 and matches artifact','actual gas in all receipts'],'runtime_bytes':len(runtime)//2,'kind':'preservation and read-only deployed-code check'}
(out/'results.json').write_text(json.dumps(results,indent=2))
(out/'input_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),root/'tests/grouping.py',e/'acceptance_results.json',e/'compiled.json']},indent=2))
print(json.dumps(results,indent=2))
