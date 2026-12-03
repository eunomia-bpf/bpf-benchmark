import json,re,gzip
from pathlib import Path
p=Path('/workspaces/kprog-raw/atrlimit22')
a=json.loads((p/'loop-state-summary.json').read_text()); b=json.loads((p/'proof-region-sha256.json').read_text())
assert len(a)==2 and b['post-BYpc61']==b['post-JKA8lH']
for row in a:
 assert row['counts']['header_visits_in_retained_tail']==532
 assert (row['index_min'],row['index_max'],row['distinct_indices'])==(0,531,532)
 assert sorted(x['count'] for x in row['tag_words'])==[1,531]
 tags={}; n=0
 with gzip.open(row['log'],'rt') as f:
  for l in f:
   if l.startswith('121907: (61)'):
    n+=1;v=re.search(r'; R2=(\S+)',l);tags[v[1] if v else '?']=tags.get(v[1] if v else '?',0)+1
 assert tags=={'0':531},tags
 print(Path(row['log']).name, '532 index visits; 531 fixed packed states; load tag R2=0 in all 531 visits')
print('three P regions equal between requests; receipt numbers checked')
