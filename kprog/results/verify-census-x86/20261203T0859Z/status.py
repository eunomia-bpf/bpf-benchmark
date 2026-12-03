from pathlib import Path
from collections import Counter
import json,datetime
R=Path('/workspaces/kprog-raw/xcensus10');g=[]
for p in (R/'gen').glob('*/gen.json'):
 try:g.append(json.loads(p.read_text()))
 except json.JSONDecodeError:pass
d=[json.loads(x) for x in (R/'decisions.jsonl').read_text().splitlines()]
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),'generation',len(g),Counter(x['status'] for x in g),'applications',Counter(x['app'] for x in g))
print('decisions',len(d),Counter(x['mode'] for x in d))
for x in g:
 if x['status']=='error':print(x['post'],x['error_head'])
