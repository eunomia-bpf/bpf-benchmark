from pathlib import Path
import bisect,collections,gzip,json,re
R=Path('/workspaces/kprog-raw/xlsframe107/diagnostic')
with gzip.open(R.parent/'btf-native-map.json.gz','rt') as f: mapping=json.load(f)
starts=[r['B'] for r in mapping['rows']]
def site(n):
 at=bisect.bisect_right(starts,n)-1
 return dict(mapping['rows'][at]) if at>=0 else {}
old=json.loads(Path('/workspaces/kprog-raw/xlsframe100/grouped-visits.json').read_text())
owner={int(b,16):i for i,r in enumerate(old['call_regions']) for b in r['blocks']};heads=sorted(owner)
counts=collections.Counter();examples={};samples=collections.defaultdict(list)
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;examples.setdefault(n,line.strip().split(';')[0])
leading={n for n,c in counts.most_common(12)}
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
   if n in leading and state and state not in samples[n] and len(samples[n])<16:samples[n].append(state)
regions=collections.Counter();native=collections.Counter();unmapped=0
for n,c in counts.items():
 s=site(n);p=s.get('P')
 if p:
  native[p]+=c;idx=bisect.bisect_right(heads,int(p,16))-1
  if idx>=0:regions[owner[heads[idx]]]+=c
  else:unmapped+=c
 else:unmapped+=c
report=dict(request='post-LSEu4v',source_commit=mapping['source_commit'],diagnostic_only=True,indexed_verdict_unchanged=True,scope='rotating state log suffix; counts do not cover the whole run',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),unmapped_visits=unmapped,regions=[dict(nearest_dominating_call=old['call_regions'][i]['nearest_dominating_call'],visits=c) for i,c in regions.most_common()],native_visits=native.most_common(20),hotspots=[dict(B=n,visits=c,site=site(n),instruction=examples[n],sample_states=samples[n]) for n,c in counts.most_common(12)])
assert sum(regions.values())+unmapped==report['captured_instruction_visits']
(R/'instruction-counts.json').write_text(json.dumps(dict(counts),separators=(',',':'))+'\n')
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k!='sample_states'} for h in report['hotspots']]
(R/'diagnostic-summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('Captured visits',report['captured_instruction_visits'],'distinct instructions',len(counts),'unmapped',unmapped)
for r in report['regions'][:3]:print('Region',r)
for r in report['hotspots'][:4]:print('B'+str(r['B']),'visits',r['visits'],'P',r['site'].get('P'))
