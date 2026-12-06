from pathlib import Path
import re,json,gzip,collections,datetime
r=Path('/workspaces/kprog-raw/aframe122');summary=json.loads((r/'analysis-summary.json').read_text());wanted={x['B'] for x in summary['top']};dims={x:collections.defaultdict(collections.Counter) for x in wanted};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');stop=[];norm=lambda v:re.sub(r'(?:(?:ref_obj_)?id|refs)=\d+[, ]?','',v).strip()
with gzip.open(r/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  if any(s in l for s in ['BPF program is too large','processed 16777','stack depth','verification time']):stop.append(l.strip())
  m=pat.match(l)
  if not m or int(m[1]) not in wanted:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else '';matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):
   v=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip();dims[n][m[1]][norm(v)]+=1
out={'diagnostic_only':True,'normalization':'Remove scalar id, ref_obj_id and refs numbers only; preserve bounds, variable offsets, pointer types and stack offsets','instructions':[],'checker_tail':stop}
for item in summary['top']:
 n=item['B'];d={k:dict(v) for k,v in dims[n].items()};out['instructions'].append({'B':n,'visits':item['visits'],'normalized_dimensions':d})
(r/'normalized-dimensions.json').write_text(json.dumps(out,indent=2)+'\n')
print('normalized instructions',len(out['instructions']))
for a in out['instructions'][:8]:print('B'+str(a['B']),a['visits'],[(k,len(v)) for k,v in a['normalized_dimensions'].items()])
print('checker-tail records',len(stop))
