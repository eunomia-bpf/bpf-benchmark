from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/atetframe332')
source=Path('/workspaces/kprog-raw/atetframe331')
e=json.loads((source/'loop-head-evidence.json').read_text())
heads={r['B']:r for r in e['top_loop_heads']}
values={n:collections.defaultdict(collections.Counter) for n in heads}
samples={n:[] for n in heads};origins={n:collections.Counter() for n in heads}
ins=re.compile(r'^(\d+): \(');state=re.compile(r'^(\d+): (?!\()')
tokens=re.compile(r'\b(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(source/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=ins.match(line)
  origin='instruction post-state annotation'
  if m:
   n=int(m[1]);text=line.split(';',1)[1] if ';' in line else ''
  else:
   m=state.match(line)
   if not m:continue
   n=int(m[1]);text=line;origin='following state for the same instruction'
  if n not in heads or not tokens.search(text):continue
  origins[n][origin]+=1
  ms=list(tokens.finditer(text))
  for i,t in enumerate(ms):
   value=text[t.end():ms[i+1].start() if i+1<len(ms) else len(text)].strip()
   values[n][t[1]][value]+=1
  if len(samples[n])<3:samples[n].append({'origin':origin,'state':text.strip()})
report={'request':e['request'],'source_commit':e['source_commit'],
 'scope':'Existing diagnostic buffer only; instruction annotations and following state records at the same B. Printed post-states and branch outcomes are distinguished from entry-state liveness. Unprinted slots are not reconstructed.',
 'captured_instruction_visits':e['captured_instruction_visits'],'top_loop_heads':[]}
for n,h in heads.items():
 row={k:h[k] for k in ['B','P','visits','instruction','backedges']}
 row['state_origins']=dict(origins[n]);row['differing_registers']={k:dict(v) for k,v in values[n].items() if k.startswith('R') and len(v)>1}
 row['differing_stack_slots']={k:dict(v) for k,v in values[n].items() if k.startswith('fp') and len(v)>1}
 row['observed_value_counts']={k:len(v) for k,v in values[n].items()};row['samples']=samples[n]
 report['top_loop_heads'].append(row)
(R/'head-state-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
for h in report['top_loop_heads']:
 print(json.dumps({k:h[k] for k in ['B','P','visits']} | {'varying_registers':{k:len(v) for k,v in h['differing_registers'].items()},'varying_stack_slots':{k:len(v) for k,v in h['differing_stack_slots'].items()}}))
