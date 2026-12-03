from pathlib import Path
import json,sys
sys.path[:0]=['kprog','kprog/x86/micro-prog']
from x86_abi import color_stack_words
p=Path('/workspaces/kprog-raw/xframe6')
def node(reads=(),writes=(),kills=(),successors=()):
 return dict(reads=set(reads),writes=set(writes),kills=set(kills),successors=set(successors))
a={0:node(writes=(-8,),kills=(-8,),successors=(1,)),1:node(reads=(-8,),successors=(2,)),2:node(kills=(-8,),successors=(3,)),3:node(writes=(-16,),kills=(-16,),successors=(4,)),4:node(reads=(-16,))}
checks={}
checks['tag_invalidation_ends_lifetime']=len(set(color_stack_words(a,[-8,-16]).values()))
assert checks['tag_invalidation_ends_lifetime']==1
a={0:node(writes=(-16,),successors=(1,)),1:node(reads=(-8,))}
checks['representative_write_preserves_live_conflict']=len(set(color_stack_words(a,[-8,-16]).values()))
assert checks['representative_write_preserves_live_conflict']==2
a={0:node(writes=(-16,),successors=(1,)),1:node(reads=(None,))}
checks['unknown_read_preserves_all_cells']=len(set(color_stack_words(a,[-8,-16]).values()))
assert checks['unknown_read_preserves_all_cells']==2
rows=json.loads((p/'accesses.json').read_text())
checks['partial_store_example']=next({k:n[k] for k in ('pc','instruction','reads','writes','kills')} for n in rows if n['pc']=='0x1573')
assert checks['partial_store_example']['writes']==[] and checks['partial_store_example']['kills']==[-360]
checks['native_nodes']=len(rows)
checks['unknown_reads']=[n['pc'] for n in rows if None in n['reads']]
checks['unknown_writes']=[n['pc'] for n in rows if None in n['writes']]
(p/'receipt/checks.json').write_text(json.dumps(checks,indent=2)+'\n')
out=json.loads((p/'layout.json').read_text())
for name in ('baseline','unknown_reads_omitted','all_unknown_effects_omitted'): out[name].pop('peaks',None)
(p/'receipt/layout-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(checks,indent=2))
