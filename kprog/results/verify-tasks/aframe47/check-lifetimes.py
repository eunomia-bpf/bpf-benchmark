import json
from pathlib import Path
j=json.loads(Path('/workspaces/kprog-raw/aframe46/layout.json').read_text());a={int(k):v for k,v in j['accesses'].items()};cells={int(k):v for k,v in j['cells'].items()};full=set(cells)
reads=lambda pc:set(a[pc]['reads']) if None not in a[pc]['reads'] else full
before={pc:set() for pc in a};after={pc:set() for pc in a}
changed=True
while changed:
 changed=False
 for pc,d in a.items():
  nxt=set().union(*(before[t] for t in d['successors']));kills=set(d['kills']) if None not in d['kills'] else full
  live=reads(pc)|(nxt-kills)
  if live!=before[pc]:before[pc]=live;changed=True
  after[pc]=nxt
checks=0
for pc,d in a.items():
 live_cells={cells[w] for w in reads(pc)|after[pc] if w in cells};dead=set(cells.values())-live_cells
 assert not dead & {cells[w] for w in before[pc] if w in cells},hex(pc)
 checks+=len(dead)
print('PASS',len(a),'native instructions;',checks,'dead-cell clear sites preserve all live representatives')
