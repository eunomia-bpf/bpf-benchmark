from pathlib import Path
import collections,re,gzip,json,hashlib
R=Path('/workspaces/kprog-raw/atetframe221')
c=collections.Counter(); inst={}; pat=re.compile(rb'^(\d+): \(([a-f0-9]{2})\) (.*)'); first=[];last=collections.deque(maxlen=6);total=0
with gzip.open(R/'full-state.log.gz','rb') as f:
 for l in f:
  total+=len(l)
  if len(first)<5:first.append(l[:300].decode(errors='replace'))
  last.append(l[:300].decode(errors='replace'))
  m=pat.match(l)
  if m:
   n=int(m[1]);c[n]+=1;inst.setdefault(n,l.split(b';',1)[0][:150].decode(errors='replace').strip())
report={'source_commit':'372c25c62976baf7f0f410393dcb56bd6dd70219','diagnostic_only':True,'log_bytes':total,'instruction_records':sum(c.values()),'distinct_instructions':len(c),'first_lines':first,'last_lines':list(last),'top':[{'B':n,'visits':v,'instruction':inst[n]} for n,v in c.most_common(40)]}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-visits.tsv').write_text('B\tvisits\tinstruction\n'+''.join(f'{n}\t{c[n]}\t{inst[n]}\n' for n in sorted(c)))
print(json.dumps({k:report[k] for k in ['log_bytes','instruction_records','distinct_instructions','first_lines','last_lines']},indent=2))
print('top',[(n,v) for n,v in c.most_common(10)])
