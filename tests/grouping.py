"""Public-policy-only purpose/requester grouping; excluded members explicit."""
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
