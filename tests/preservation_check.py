"""Read-only original-file and both-network identity verification."""
import hashlib,json,subprocess,sys
from chain_tools import ROOT,PROJECT
out=ROOT/sys.argv[1]
manifest=json.loads((PROJECT/'revision/baseline_20261211/preservation_sha256.json').read_text())
files={p:hashlib.sha256((PROJECT/p).read_bytes()).hexdigest()==sha for p,sha in manifest.items()}
old=json.loads((ROOT/'evidence/g12_retry_20261211/environment_before.json').read_text(encoding='utf-8-sig'))
now=json.loads(subprocess.check_output(['docker','inspect']+[c['Name'].lstrip('/') for c in old],text=True));by={c['Name']:c for c in now}
containers={}
for c in old:
 n=by[c['Name']];containers[c['Name']]={'same_id':c['Id']==n['Id'],'same_start':c['State']['StartedAt']==n['State']['StartedAt'],'same_restart':c['RestartCount']==n['RestartCount'],'same_image':c['Image']==n['Image'],'same_mounts':sorted(c['Mounts'],key=lambda x:x['Destination'])==sorted(n['Mounts'],key=lambda x:x['Destination'])}
result={'files':files,'containers':containers,'PASS':all(files.values()) and all(all(x.values()) for x in containers.values()),'note':'Mount order canonicalized; test blocks appended only; neither network reset.'}
out.write_text(json.dumps(result,indent=2));assert result['PASS'];print(f'{len(files)} files and {len(containers)} containers preserved')
