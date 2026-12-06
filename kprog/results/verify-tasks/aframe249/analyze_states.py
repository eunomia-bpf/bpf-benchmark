import collections,gzip,json,re
from pathlib import Path
root=Path('/workspaces/kprog-raw/aframe249')
source=Path('/workspaces/kprog-raw/aframe246/diagnostic-aframe248/diagnostic/full-state.log.gz')
def normalize(s):
    return re.sub(r'\b(id|ref_obj_id|ref_id)=\d+', r'\1=ID', s)
def fields(s):
    return {m[1]:m[2].strip() for m in re.finditer(r'(R\d+|fp-\d+)=(.*?)(?=\s(?:R\d+|fp-\d+)=| refs=|$)',s)}
returns=[]; destroy=[]; before=collections.deque(maxlen=12); pending=None; mode=None; caller=None
with gzip.open(source,'rt',errors='replace') as f:
    for lineno,line in enumerate(f,1):
        s=line.strip()
        if re.match(r'35996: \(',s):
            destroy.append({'line':lineno,'instruction':s,'previous':list(before)})
        if re.match(r'36012: \(',s): pending={'line':lineno,'preceding':list(before),'exit_path':('iterator_end_or_signed_guard' if any(x.startswith('35996:') for x in before) else 'native_byte_or_bound')}; mode='seek'
        elif pending is not None:
            if s=='returning from callee:':mode='callee'
            elif mode=='callee' and s.startswith('frame1:'):
                pending['callee']=s;mode='caller_index'
            elif mode=='caller_index' and s.startswith('to caller at '):
                pending['caller_B']=int(re.search(r'\d+',s)[0]);mode='caller'
            elif mode=='caller' and s.startswith('R0='):
                pending['caller']=s;returns.append(pending);pending=None;mode=None
        if re.match(r'\d+: \(',s): before.append(s)
by=collections.Counter(x['caller_B'] for x in returns)
def aggregate(rows,key):
    values=collections.defaultdict(collections.Counter)
    for row in rows:
        for k,v in fields(normalize(row[key])).items():values[k][v]+=1
    return {k:{'distinct_shapes':len(v),'most_common':v.most_common(6)} for k,v in values.items()}
def summary(rows):
    return {'returns':len(rows),'exit_paths':dict(collections.Counter(x['exit_path'] for x in rows)), 'caller_shapes':len(set(normalize(x['caller']) for x in rows)), 'callee':aggregate(rows,'callee'),'caller':aggregate(rows,'caller')}
report={'source_commit':'de4b93ea1dbcb2986d3dead2c35a4d319871351e','capture':str(source),'destroy_B35996_visits':len(destroy),'exit_B36012_complete_returns':len(returns),'callers':by.most_common(),'all':summary(returns),'terminal_caller_B22635':summary([x for x in returns if x['caller_B']==22635]),'normalization':'Only scalar id, ref_obj_id and ref_id numbers are replaced; value bounds, tnums, offsets and stack contents remain.'}
(root/'state-differences.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'return-samples.json').write_text(json.dumps(returns,indent=2)+'\n')
(root/'destroy-samples.json').write_text(json.dumps(destroy,indent=2)+'\n')
print(json.dumps({'destroy':len(destroy),'returns':len(returns),'callers':by.most_common(8)}))
for k in ['all','terminal_caller_B22635']:
 print(k,'return shapes',report[k]['callee'].get('R0'),'differing callee fields',[(f,v['distinct_shapes']) for f,v in report[k]['callee'].items() if v['distinct_shapes']>1])
 print(k,'differing caller fields',[(f,v['distinct_shapes']) for f,v in report[k]['caller'].items() if v['distinct_shapes']>1])
