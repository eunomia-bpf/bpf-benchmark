from pathlib import Path
from collections import Counter
import gzip,json,re
R=Path('/workspaces/kprog-raw/agenerr137');records=json.loads((R/'records.json').read_text());rows=[]
for key,x in records.items():
 if not x.get('log'):continue
 visits=Counter()
 with gzip.open(x['log'],'rt',errors='replace') as f:
  for line in f:
   m=re.match(r'(?:from \d+ to )?(\d+):',line)
   if m:visits[int(m[1])]+=1
 rows.append(dict(request=key,source_commit=x['source_commit'],log=x['log'],mode=x['mode'],instruction_records=sum(visits.values()),most_frequent=[dict(B=n,visits=c) for n,c in visits.most_common(8)],method='Count available instruction records from this load log; a bounded log retains only its available records.'))
(R/'visit-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
