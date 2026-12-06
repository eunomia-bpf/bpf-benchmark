from pathlib import Path
import collections,re,gzip,json,bisect
R=Path('/workspaces/kprog-raw/aframe185');M=json.loads((R/'source-map.json').read_text());counts=collections.Counter();instructions={};states=collections.defaultdict(list);term=[];total=0
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');snapshot=re.compile(r'^(?:from \d+ to )?(\d+): (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');wanted={8123,8563,8576,8683,9069,9145,9560,10512,10606,11259,22095}
def consume(line):
 m=pat.match(line)
 if m:
  n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.split(';')[0].strip())
 m=snapshot.match(line)
 if m and (int(m[1]) in wanted or any(lo<=int(m[1])<hi for lo,hi in [(8000,8200),(8500,8750),(9000,9200),(9500,9650),(10480,10650),(11200,11300),(21980,22200)])) and not m[2].lstrip().startswith('(') and ('fp-' in m[2] or 'R' in m[2]):
  text=re.sub(r'(ref_id|ref_obj_id|id|refs)=\d+',r'\1=#',m[2].strip());fields=list(tokens.finditer(text));row={t[1]:text[t.end():fields[i+1].start() if i+1<len(fields) else len(text)].strip() for i,t in enumerate(fields)}
  if row:states[int(m[1])].append(row)
 if any(t in line for t in ['Processed 16777217','processed 16777217','total_states','peak_states','stack depth']):term.append(line[-1500:].strip())
with gzip.open(R/'diagnostic/full-state.log.gz','rb') as f:
 tail=b''
 while chunk:=f.read(1048576):
  total+=len(chunk);parts=(tail+chunk.replace(b'\0',b'\n')).split(b'\n');tail=parts.pop()
  for b in parts:consume(b.decode(errors='replace'))
 if tail:consume(tail.decode(errors='replace'))
entries=[]
for n,rows in sorted(states.items()):
 values=collections.defaultdict(set)
 for row in rows:
  for k,v in row.items():values[k].add(v)
 source=next((r for r in M['allrows'] if r['B']<=n<r['endB']),{})
 entries.append(dict(B=n,source={k:source.get(k) for k in ['line','text','P','native']},records=len(rows),classes=len({tuple(sorted(r.items())) for r in rows}),varying={k:dict(classes=len(v),samples=sorted(v)[:12]) for k,v in values.items() if len(v)>1}))
mapped=[]
for n,c in counts.most_common(20):
 row=next((r for r in M['allrows'] if r['B']<=n<r['endB']),{})
 mapped.append(dict(B=n,visits=c,instruction=instructions[n],source={k:row.get(k) for k in ['line','file','text','P','native','matches']}))
out=dict(diagnostic_only=True,source_commit=M['source_commit'],object_sha256=M['sha256'],allocated_bytes=total,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top=mapped,entries=entries,terminal=term[-15:],mapping_kind='P denotes the preceding generated native region comment; shaped loops are mapped separately')
(R/'diagnostic-summary.json').write_text(json.dumps(out,indent=2)+'\n');(R/'analysis.done').write_text('complete\n')
print('capture bytes',total,'records',sum(counts.values()),'distinct',len(counts));print('top',[(r['B'],r['visits']) for r in mapped[:3]]);print('entry classes',[(r['B'],r['records'],r['classes']) for r in entries if r['B']==8123])
