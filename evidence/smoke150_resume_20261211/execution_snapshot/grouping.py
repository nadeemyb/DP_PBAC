"""Public-policy-only purpose/requester grouping; excluded members explicit."""
def policy_records(project,filename):
    """Same integer/reference-time policy inputs, without SciPy/DP dependencies."""
    import csv,datetime,sys
    sys.path.insert(0,str(project/'benchmark'))
    import test_epsilon_model as model
    rows=list(csv.DictReader((project/'data'/filename).open()))
    ref=datetime.datetime(2026,9,14)
    result=[]
    for i,row in enumerate(rows):
        remaining=(datetime.datetime.strptime(row['valid_until'],'%d/%m/%Y')-ref).total_seconds()-3600
        t=100000 if remaining<180*86400 else 500000 if remaining<365*86400 else 1000000
        e=model.derive_epsilon_scaled(model.PURPOSE[row['purpose'].strip().title()],model.ACCESS[row['access_level'].strip().title()],t,model.SENSITIVITY[row['sensitivity'].strip().title()])[2]
        result.append({'id':i+1,'purpose':row['purpose'],'requester':'role-'+row['purpose'],'epsilon':e,'Glucose':i})
    return result

def groups(records,target=25,cuts=(300000,700000)):
    strata={}
    for row in records:
        strata.setdefault((row['purpose'],row['requester']),[]).append(row)
    result=[];excluded=[]
    for key,rows in sorted(strata.items()):
        if len(rows)<target:excluded.extend(x['id'] for x in rows);continue
        bands=[[],[],[]]
        for row in rows:
            e=row['epsilon'];bands[0 if e<=cuts[0] else 1 if e<=cuts[1] else 2].append(row)
        bands=[b for b in bands if b];i=0
        while i<len(bands):
            if len(bands[i])<target and len(bands)>1:
                j=i-1 if i else 1;bands[j].extend(bands[i]);bands.pop(i);i=0
            else:i+=1
        for band in bands:
            band.sort(key=lambda x:(x['epsilon'],x['id']))
            n=len(band)//target
            chunks=[band[i*target:(i+1)*target] for i in range(n)]
            chunks[-1].extend(band[n*target:])
            result.extend([sorted(x['id'] for x in c) for c in chunks])
    return result,sorted(excluded)
