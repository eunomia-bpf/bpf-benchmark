from pathlib import Path
import collections,re,json,bisect,sys
R=Path('/workspaces/kprog-raw/xlsframe102/diagnostic')
O=R
sys.path.insert(0,str(R))
from btf_lines import records
native=json.loads((R.parent/"native-lines.json").read_text())
rows=records["kprobe/trusted"]; indices=[r[0] for r in rows]
def mapb(n):
 at,line,source=rows[bisect.bisect_right(indices,n)-1]
 entry=native.get(str(line),{})
 match=entry.get("source")==source.strip()
 return dict(B=n,BTF_B=at,line=line,source=source,P=entry.get("P") if match else None,source_line_matches=match)
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
p=R/'full-state.log'
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
(R/'instruction-counts.json').write_text(json.dumps(dict(counts),separators=(',',':'))+'\n')
groups=collections.Counter()
for n,c in counts.items():
 entry=mapb(n);groups[entry.get('P') or 'unmapped']+=c
(R/'native-visits.json').write_text(json.dumps(groups.most_common(),indent=2)+'\n')
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request='post-LSEu4v',source_commit='86633ed65f288a98bda0aaf0977b61cc07244315',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n],differing=differing))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k not in ['sample_states','differing']}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
(O/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:6]:print('B'+str(h['B']),'visits',h['visits'],'native',h.get('P'),'varying',','.join(h['differing_registers_or_slots']))
