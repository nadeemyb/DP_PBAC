"""Fail-closed allowlist for aggregate request metadata; no tuple-size heuristic."""
import re

REQUEST_FIELDS = [('requester','address'),('patient','uint256'),('version','uint256'),
                  ('epoch','uint256'),('query','bytes32'),('access','uint8')]
PROHIBITED = re.compile(r'\b(fullCid|partialCid|fullHash|partialHash|rawRecord|rawValue|trueMean|glucose|decryptionKey)\b',re.I)

def audit_request_schema(abi,source):
    getter=[x for x in abi if x.get('type')=='function' and x.get('name')=='requests']
    assert len(getter)==1,'requests getter absent or ambiguous'
    outputs=getter[0]['outputs']
    assert [(x['name'],x['type']) for x in outputs]==REQUEST_FIELDS,'non-allowlisted request output'
    clean=re.sub(r'/\*.*?\*/|//[^\n]*','',source,flags=re.S)
    struct=re.search(r'\bstruct\s+Request\s*\{([^}]*)\}',clean)
    assert struct,'Request struct absent'
    fields=re.findall(r'\b(address|uint\d*|bytes\d*|string)\s+(\w+)\s*;',struct[1])
    assert [(name,typ) for typ,name in fields]==REQUEST_FIELDS,'non-allowlisted source request field'
    assert not PROHIBITED.search(clean),'prohibited raw-record identifier in aggregate contract'
    return outputs
