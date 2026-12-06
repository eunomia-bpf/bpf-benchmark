"""Partition captured native visits by the retained native CFG call regions."""
import bisect,collections,json
from pathlib import Path
R=Path('/workspaces/kprog-raw/xlsframe103')
key='x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
identities=[json.loads((Path('/workspaces/kprog-raw')/task/'gen'/key/'artifacts.json').read_text())['native_sha256'] for task in ('xlsframe97','xlsframe101')]
assert identities[0]==identities[1]
old=json.loads(Path('/workspaces/kprog-raw/xlsframe100/grouped-visits.json').read_text())
visits=json.loads(Path('/workspaces/kprog-raw/xlsframe102/diagnostic/native-visits.json').read_text())
owner={int(b,16):n for n,r in enumerate(old['call_regions']) for b in r['blocks']};heads=sorted(owner);counts=collections.Counter();missing=0
for source,count in visits:
    if source=='unmapped':missing+=count;continue
    p=int(source.split(':')[0][3:],16);n=bisect.bisect_right(heads,p)-1
    if n<0:missing+=count;continue
    counts[owner[heads[n]]]+=count
regions=[dict(nearest_dominating_call=old['call_regions'][n]['nearest_dominating_call'],visits=count,blocks=old['call_regions'][n]['blocks']) for n,count in counts.most_common()]
report=dict(source_commit='86633ed65f288a98bda0aaf0977b61cc07244315',diagnostic='xlsframe102',scope='rotating state log suffix only',captured_visits=sum(c for s,c in visits),unmapped_visits=missing,native_sha256=identities[0],regions=regions,native_CFG_source='xlsframe100/grouped-visits.json; identical native P; B remapped from xlsframe102 BTF')
assert sum(counts.values())+missing==report['captured_visits']==570423
(R/'region-totals.json').write_text(json.dumps(report,indent=2)+'\n')
for r in regions[:3]:print((r['nearest_dominating_call'] or {}).get('P','entry'),r['visits'])
