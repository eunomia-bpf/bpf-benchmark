"""Summarize instruction-local fields from the rotating arm64 state capture."""
from pathlib import Path
import collections,gzip,hashlib,json,re,tarfile
R=Path('/workspaces/kprog-raw/arange97');A=R/'arange97-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  p=out/m.name
  with t.extractfile(m) as src,p.open('wb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
identity=json.loads((out/'identity.json').read_text())
mapping=json.loads((R/'retained-mapping.json').read_text())
assert identity['request_object_sha256']==mapping['sha256']
assert identity['source_commit']==mapping['source_commit']
targets=set(range(152595,152613))|set(range(151620,151651))|{151687}
record=re.compile(r'^(\d+): \([a-f0-9]+\)');token=re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
visits=collections.Counter();allvisits=collections.Counter();forms=collections.defaultdict(collections.Counter);fields=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));relations=collections.defaultdict(collections.Counter);samples=collections.defaultdict(list)
def parse(s):
 ms=list(token.finditer(s));return {m[1].removesuffix('_w'):s[m.end():ms[j+1].start() if j+1<len(ms) else len(s)].strip() for j,m in enumerate(ms)}
def ident(s):
 m=re.search(r'\bid=(\d+)',s);return m[1] if m else None
def norm(s):return re.sub(r'\bid=\d+,?','',s)
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=record.match(line)
  if not m:continue
  pc=int(m[1]);allvisits[pc]+=1
  if pc not in targets:continue
  visits[pc]+=1;s=line.split(';',1)[1].strip() if ';' in line else '';d=parse(s);forms[pc][norm(s)]+=1
  for k,v in d.items():fields[pc][k][norm(v)]+=1
  for a,b in [('R5','fp-304'),('R5','fp-312'),('R3','fp-304'),('R3','fp-312'),('R9','fp-304'),('R9','fp-312'),('R2','fp-216')]:
   if a in d and b in d:
    ia,ib=ident(d[a]),ident(d[b]);r='shared_id' if ia is not None and ia==ib else 'equal_repr' if d[a]==d[b] else 'distinct_repr';relations[pc][a+'='+b+':'+r]+=1
  if s and len(samples[pc])<4:samples[pc].append(s)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,source_commit=identity['source_commit'],request=identity['request'],object_sha256=identity['request_object_sha256'],capture_sha256=hashlib.sha256((out/'full-state.log.gz').read_bytes()).hexdigest(),captured_instruction_visits=sum(allvisits.values()),distinct_instructions=len(allvisits),visits=dict(visits),normalized_state_counts={pc:len(x) for pc,x in forms.items()},fields={pc:{k:dict(v) for k,v in x.items()} for pc,x in fields.items()},relations={pc:dict(x) for pc,x in relations.items()},samples=dict(samples),notes=['Instruction-local fields only; absent fields are not reconstructed across branches.','The rotating log retains a suffix. Counts describe that suffix.','B151632 compares R9 (W21) with R3 (W24), followed by the equal comparison at B151637.','B152595 reads saved-base tags from fp-216; B152596 takes the low nibble; B152597 compares that nibble with tag 11.','B152606 copies live R5 to R4; B152607 reloads fp-304 into R3 before subtraction at B152608.'])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured_instruction_visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for pc in sorted(visits):
 if pc in range(152595,152613):print('B'+str(pc),'visits',visits[pc],'forms',len(forms[pc]),'fields',','.join(fields[pc]))
