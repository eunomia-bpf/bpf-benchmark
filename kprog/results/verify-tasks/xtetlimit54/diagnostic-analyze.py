from pathlib import Path
import json,re,collections,importlib.util
R=Path('/workspaces/kprog-raw/xtetlimit54/diagnostic')
spec=importlib.util.spec_from_file_location('map_retained',R.parent/'map_retained.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
p=R/'full-state.log';pattern=re.compile(r'^(\d+): \(([0-9a-f]{2})\)')
counts=collections.Counter();samples=collections.defaultdict(list);seen=collections.defaultdict(set)
targets=set(range(32500,32550));target_states=collections.Counter();token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
values=collections.defaultdict(collections.Counter)
with p.open('rt',errors='replace') as f:
 for line in f:
  match=pattern.match(line)
  if not match:continue
  n=int(match[1]);counts[n]+=1
  if n not in targets:continue
  state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<60:seen[n].add(state);samples[n].append(state)
  if n==32524:
   target_states[state]+=1
   matches=list(token.finditer(state))
   for j,match in enumerate(matches):values[match[1]][state[match.end():matches[j+1].start() if j+1<len(matches) else len(state)].strip()]+=1
result=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-13aOPX',source_commit='92dcc3c834d4920558759e2a31a57567db93ff17',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(m.map_function(n),visits=c) for n,c in counts.most_common(20)],target=dict(m.map_function(32524),visits=counts[32524],distinct_state_lines=len(target_states),values={k:v.most_common(100) for k,v in values.items()}),samples=dict(samples))
hot=set(n for n,c in counts.most_common(12));hotvalues=collections.defaultdict(lambda:collections.defaultdict(set));hotsamples=collections.defaultdict(list)
with p.open('rt',errors='replace') as f:
 for line in f:
  match=pattern.match(line)
  if not match or int(match[1]) not in hot:continue
  n=int(match[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if not state or len(hotsamples[n])>=80 or state in hotsamples[n]:continue
  hotsamples[n].append(state);matches=list(token.finditer(state))
  for j,match in enumerate(matches):hotvalues[n][match[1]].add(state[match.end():matches[j+1].start() if j+1<len(matches) else len(state)].strip())
result['hotspot_samples']=dict(hotsamples);result['hotspot_distinctions']={str(n):{k:sorted(v) for k,v in by.items() if len(v)>1} for n,by in hotvalues.items()}
(R/'histogram.json').write_text(json.dumps(result,indent=2)+'\n')
small={k:v for k,v in result.items() if k not in ('samples','hotspots','target')};small['hotspots']=[{k:v for k,v in x.items() if k in ('B','P','visits')} for x in result['hotspots'][:10]];small['target']={k:v for k,v in result['target'].items() if k not in ('values','file','text')};small['target']['varying_registers_or_slots']={k:len(v) for k,v in values.items() if len(v)>1}
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n');print(json.dumps(small))
