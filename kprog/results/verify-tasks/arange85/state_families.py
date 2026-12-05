import collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/arange85')
source=Path('/workspaces/kprog-raw/arange84/diagnostic/full-state.log.gz')
pattern=re.compile(r'^(194009|194010): \([0-9a-f]{2}\).*?;(.*)')
counts=collections.Counter();states=collections.defaultdict(collections.Counter);exact=collections.defaultdict(set)
with gzip.open(source,'rt',errors='replace') as f:
 for line in f:
  m=pattern.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;exact[n].add(m[2].strip())
  state=re.sub(r'id=\d+,?','',m[2].strip());states[n][state]+=1
report={'capture':str(source),'normalization':'remove scalar IDs only; count opcode instruction records only','instructions':[]}
for n,c in counts.items():
 report['instructions'].append({'B':n,'visits':c,'normalized_states':len(states[n]),'distinct_states_with_scalar_ids':len(exact[n]),'top_states':[{'count':v,'state':k} for k,v in states[n].most_common(3)]})
(R/'comparison-state-families.json').write_text(json.dumps(report,indent=2)+'\n')
for row in report['instructions']:print('B',row['B'],'visits',row['visits'],'states ignoring scalar IDs',row['normalized_states'])
