from pathlib import Path
from collections import Counter
import json,csv
R=Path('/workspaces/kprog-raw/xcensus10')
attempts=(R/'load-attempted.txt').read_text().splitlines()
assert len(attempts)==len(set(attempts)), 'duplicate load attempt'
d=[json.loads(x) for x in (R/'decisions.jsonl').read_text().splitlines()]
assert len(d)==len({x['key'] for x in d}), 'duplicate decision'
assert all(x.get('verify_commit')==x.get('verify_commit_end') for x in d if x['mode']=='new-load'), 'utility changed during load'
print('load attempts',len(attempts),'unique',len(set(attempts)),'decisions',Counter(x['mode'] for x in d))
source=(R/'source-commit.txt').read_text().strip()
for p in (R/'gen').glob('*/gen.json'):
 g=json.loads(p.read_text())
 assert g['source_commit']==source==g['source_commit_end'], g['post']
 assert not g['source_diff'] and not g['source_diff_end'],g['post']
print('completed generation identities match snapshot',source)
