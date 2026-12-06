from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/arange128');pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');token=re.compile(r'\b(R\d+(?:_w)?|fp-\d+(?:_w)?)=');targets={15505,15515,15521,19549,19550,19553,19556}
values={n:collections.defaultdict(collections.Counter) for n in targets};snapshots={n:collections.defaultdict(collections.Counter) for n in targets};full={};lastop='';evidence=[];n=None

def parse(state):
 matches=list(token.finditer(state));return {m[1]:state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip() for i,m in enumerate(matches)}
def normalized(value):return re.sub(r'\bid=\d+','id=*',value)
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  if len(line)>800 and token.search(line):full=parse(line)
  m=pat.match(line)
  if m:
   n=int(m[1]);lastop=line
   if n in targets:
    state=parse(line.split(';',1)[1] if ';' in line else '')
    for k,v in state.items():values[n][k][normalized(v)]+=1
    for k,v in full.items():snapshots[n][k][normalized(v)]+=1
  if 'BPF program is too large.' in line:evidence.extend([lastop,line])
  if line.startswith('verification time ') or line.startswith('processed '):evidence.append(line)
(R/'capture-verdict.log').write_text(''.join(evidence))
original=next((R/'diagnostic').glob('*post-3JT6pR.json'));(R/'capture-verdict.json').write_text(original.read_text())
summary={'note':'Local inline annotations are exact captured annotations. Full-snapshot values refer to the closest preceding full snapshot, not a reconstructed state at the instruction. Scalar ids normalized for value comparisons.','instructions':[]}
for n in sorted(targets):
 summary['instructions'].append({'B':n,'inline_value_counts':{k:dict(v) for k,v in values[n].items()},'preceding_full_snapshot_varying_fields':{k:{'distinct_values':len(v),'values':v.most_common(12)} for k,v in snapshots[n].items() if len(v)>1}})
(R/'instruction-state-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
print('state annotations measured for',len(targets),'instructions')
