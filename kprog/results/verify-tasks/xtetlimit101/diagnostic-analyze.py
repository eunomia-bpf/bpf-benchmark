import bisect,collections,gzip,hashlib,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit101/diagnostic')
D=json.loads((R.parent/'full-mapping.json').read_text())
records=D['B_to_P']; pcs=[x for x in records if 'P' in x]; offsets=[x['B'] for x in pcs]
def mapb(n):
 i=bisect.bisect_right(offsets,n)-1
 return pcs[i].get('P') if i>=0 else None
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
counts=collections.Counter();instructions={};target={32652};lines=0
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  lines+=1;m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.split(';')[0].strip())
hot=counts.most_common(20);target.update(n for n,c in hot)
for n in counts:
 if mapb(n) in ('0x21a4','0x21a7','0x1e0d','0x1e10'):target.add(n)
signatures={n:collections.Counter() for n in target}; annotations={n:collections.defaultdict(set) for n in target}; samples={n:[] for n in target}
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in target:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  norm=re.sub(r'(?:id|ref_obj_id|frameno)=\d+',lambda m:m[0].split('=')[0]+'=#',state)
  signatures[n][norm]+=1
  if len(samples[n])<4 and norm not in samples[n]:samples[n].append(norm)
  chunks=list(tokens.finditer(norm))
  for i,t in enumerate(chunks):
   v=norm[t.end():chunks[i+1].start() if i+1<len(chunks) else len(norm)].strip()
   annotations[n][t[1]].add(v)
report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'request':'post-13aOPX','source_commit':D['source_commit'],'B_sha256':D['B_sha256'],'log_bytes':(R/'full-state.log').stat().st_size,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'captured_lines':lines,'hotspots':[],'targets':[]}
for n in sorted(target):
 item={'B':n,'P':mapb(n),'visits':counts[n],'normalized_signatures':len(signatures[n]),'instruction':instructions.get(n),'annotation_counts':{k:len(v) for k,v in annotations[n].items()},'samples':samples[n]}
 report['targets'].append(item)
for n,c in hot:report['hotspots'].append({'B':n,'P':mapb(n),'visits':c,'instruction':instructions[n]})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small={k:v for k,v in report.items() if k!='targets'}
small['targets']=[{k:v for k,v in x.items() if k!='samples'} for x in report['targets']]
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
print(json.dumps({k:v for k,v in small.items() if k not in ('targets','hotspots')}))
for h in report['hotspots'][:8]:print(json.dumps(h))
