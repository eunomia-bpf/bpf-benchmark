from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/aframe178');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');pat=re.compile(r'^(?:from \d+ to )?(\d+): (.*)')
for post,ranges in [('post-HZ4h1r',[(7400,7800),(11800,12200)]),('post-zI4Shd',[(39000,39600),(38000,38400)])]:
 states=collections.defaultdict(list);counts=collections.Counter()
 with gzip.open(R/post/'full-state.log.gz','rt',errors='replace') as f:
  for line in f:
   m=pat.match(line)
   if not m:continue
   n=int(m[1])
   if not any(lo<=n<hi for lo,hi in ranges) or m[2].lstrip().startswith('(') or 'fp-' not in m[2]:continue
   s=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[2].strip());fields=list(tokens.finditer(s))
   if not fields:continue
   row={x[1]:s[x.end():fields[i+1].start() if i+1<len(fields) else len(s)].strip() for i,x in enumerate(fields)}
   states[n].append(row);counts[n]+=1
 entries=[]
 for n,rows in states.items():
  values=collections.defaultdict(set)
  for row in rows:
   for k,v in row.items():values[k].add(v)
  entries.append(dict(B=n,full_records=len(rows),full_classes=len({tuple(sorted(r.items())) for r in rows}),varying_fields={k:dict(classes=len(v),samples=sorted(v)[:12],numeric_summary=(dict(count=len([x for x in v if re.fullmatch(r'-?[0-9]+',x)]),minimum=min(int(x) for x in v if re.fullmatch(r'-?[0-9]+',x)),maximum=max(int(x) for x in v if re.fullmatch(r'-?[0-9]+',x))) if any(re.fullmatch(r'-?[0-9]+',x) for x in v) else None)) for k,v in values.items() if len(v)>1}))
 entries.sort(key=lambda v:(v['full_records'],v['full_classes']),reverse=True)
 (R/post/'entry-classes.json').write_text(json.dumps(dict(diagnostic_only=True,normalized_ids=True,entries=entries),indent=2)+'\n')
 print(post,'snapshot boundaries',len(entries))
 for r in entries[:3]:print('B',r['B'],'records',r['full_records'],'classes',r['full_classes'],'varying',[(k,v['classes']) for k,v in r['varying_fields'].items()][:14])
