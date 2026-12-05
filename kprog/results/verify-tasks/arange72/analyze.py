from pathlib import Path
import collections,re,gzip,tarfile,json,hashlib
from map_b import map_indices
R=Path('/workspaces/kprog-raw/arange72');A=R/'arange72-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name,m.name
  with t.extractfile(m) as src,(out/m.name).open('wb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
counts=collections.Counter();branches=collections.Counter();edges=collections.Counter();instructions={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');edge=re.compile(r'^from (\d+) to (\d+)');last=[];processed=None;refusal=None
with gzip.open(out/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);op=int(m[2],16);counts[n]+=1;instructions.setdefault(n,l.split(';',1)[0].strip())
   if op&7 in (5,6) and op&0xf0 not in (0,0x80,0x90):branches[n]+=1
   last=(last+[n])[-4:]
  m=edge.match(l)
  if m:edges[(int(m[1]),int(m[2]))]+=1
  if 'sequence of' in l and 'jumps' in l:refusal={'text':l.strip(),'last_instructions':last[:]}
  m=re.search(r'processed (\d+) insns',l)
  if m:processed=int(m[1])
top=[n for n,c in branches.most_common(16)];mapping={r['B']:r for r in map_indices(top+[178031])};report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'archive_sha256':hashlib.sha256(A.read_bytes()).hexdigest(),'identity':json.loads((out/'identity.json').read_text()),'captured_visits':sum(counts.values()),'distinct_instructions':len(counts),'captured_conditional_visits':sum(branches.values()),'processed':processed,'refusal':refusal,'branches':[{'B':n,'visits':c,'instruction':instructions[n],'source':mapping[n]} for n,c in branches.most_common(16)],'edges':[{'from':a,'to':b,'visits':c} for (a,b),c in edges.most_common(20)],'refusal_source':mapping[178031]}
(R/'branch-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print('capture visits',report['captured_visits'],'conditional visits',report['captured_conditional_visits'],'processed',processed)
for v in report['branches'][:8]:print('B'+str(v['B']),'visits',v['visits'],v['source']['text'][:180])
print('refusal',refusal)
