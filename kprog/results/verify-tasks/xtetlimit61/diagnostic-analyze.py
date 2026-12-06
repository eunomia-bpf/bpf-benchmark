from pathlib import Path
import collections,re,json
R=Path('/workspaces/kprog-raw/xtetlimit61/diagnostic')
pat=re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)')
statepat=re.compile(r'^(\d+): (R\d|frame\d)')
regpat=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
targets=set(range(30510,30526));counts=collections.Counter();ops={};samples=collections.defaultdict(list);variants=collections.defaultdict(collections.Counter);last=None
with (R/'full-state.log').open(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;ops.setdefault(n,line.split(';')[0].strip())
   if n in targets and ';' in line:
    state=line.split(';',1)[1].strip()
   else:continue
  else:
   m=statepat.match(line)
   if not m or int(m[1]) not in targets:continue
   n=int(m[1]);state=line.split(': ',1)[1].strip()
  state=re.sub(r'\bid=\d+,?','',state)
  if len(samples[n])<100 and state not in samples[n]:samples[n].append(state)
  matches=list(regpat.finditer(state))
  for i,m in enumerate(matches):
   val=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
   variants[(n,m[1])][val]+=1
report={'request':'post-13aOPX','source_commit':'3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7','diagnostic_only':True,'indexed_verdict_unchanged':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'hotspots':[{'B':n,'visits':c,'instruction':ops[n]} for n,c in counts.most_common(20)],'targets':[]}
for n in sorted(targets):
 report['targets'].append({'B':n,'visits':counts[n],'instruction':ops.get(n),'samples':samples[n],'states':{k:{'distinct':len(v),'values':v.most_common(100)} for (i,k),v in variants.items() if i==n}})
mapping=json.loads((R/'source-map.json').read_text())
for item in report['hotspots']+report['targets']:
 item['source']=next((x for x in reversed(mapping) if x['B']<=item['B']),None)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'])
for h in report['hotspots'][:8]:print('B'+str(h['B']),h['visits'])
for h in report['targets']:
 if h['B'] in range(30516,30520):print('B'+str(h['B']),'visits',h['visits'],'varying',','.join(k for k,v in h['states'].items() if v['distinct']>1))
