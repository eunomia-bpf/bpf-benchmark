from pathlib import Path
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/aframe122');A=R/'aframe122-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(20)+[(n,counts[n]) for n in [9823,10280,10298,10299] if n in counts]+collections.Counter({n:c for n,c in counts.items() if 10260<=n<=10320}).most_common(8);top=list(dict(top).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[]}
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['top'].append({'B':n,'visits':c,'instruction':inst[n],'sample_states':samples[n],'differing':differing})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'])
for v in report['top'][:3]+[v for v in report['top'] if v['B']<30856][:3]:print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))

import bisect,subprocess,datetime
maps=json.loads((R/'source-map.json').read_text());keys=[x['B'] for x in maps]
native={}
for l in (R/'native-region.txt').read_text().splitlines():
 m=re.match(r'\s*([0-9a-f]+):\s*(.*)',l)
 if m:native[int(m[1],16)]=m[2]
for item in report['top']:
 k=bisect.bisect_right(keys,item['B'])-1
 if k>=0:
  item['nearest_preceding_BTF_line']=maps[k]
  pcs=re.findall(r'0x([0-9a-f]+)',maps[k]['text'])
  item['native_mappings']=[{'P':'0x'+p,'instruction':native.get(int(p,16))} for p in pcs]
summary={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'diagnostic_only':True,'indexed_verdict_unchanged':True,'request':'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY','source_commit':'2364676b6792f999bc7d43f838792f26c1bf3b52','captured_instruction_visits':report['captured_instruction_visits'],'distinct_instructions':report['distinct_instructions'],'capture_scope':'Rotating allocated buffer; all bytes scanned, not the complete chronological checker trace','top':report['top']}
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'analysis.done').write_text(summary['utc']+'\n')
